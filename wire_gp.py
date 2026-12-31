#!/usr/bin/env python3
"""
WIRE GP v2.0.0-rc10 - Retro Formula-style Racing Simulator
New in v1.9.1:
  - Circuit preview, liveries, widescreen/fullscreen, compact HUD, screenshot and replay export
New in v1.9.0:
  - Adriatic GP, TV camera, spectator, rolling replay, lap telemetry and ghost
New in v1.8.0:
  - Optional strategy/weather, separate pit lane and low-poly car details
New in v1.7.0:
  - Shared tire force budget, signed banking, power-based ERS and predictive AI traffic
New in v1.6.0:
  - Circuit-specific procedural low-poly scenery, night palette, road markings and car shadows
  - Shared scenery meshes, distance LOD, camera-depth sorting and F9 scenery detail toggle
New in v1.5.0:
  - Closed, resampled circuit layouts, geometry-aware aero zones, sector timing and classification
  - Atomic profile saves, legacy record archive, fixed 120 Hz simulation and SAT contacts
New in v1.4:
  - Switchable Render Mode ([V] key or Setup Menu): WIREFRAME vs. GP1 SOLID (DOS Grand Prix 1
    style back-to-front filled polygons for tarmac, kerbs, and F1 car bodies while keeping high FPS)
  - Extra 3D F1 Car Details: suspension wishbones, wing endplates, sidepod strakes, and wheel hubs
  - Upgraded F1 Cockpit View: front nose tip visible ahead of cockpit + paddle shifters & ERS/DMG
    readouts on the rotating F1 steering wheel
New in v1.3:
  - 6th GP Circuit: 6. LAS VEGAS NIGHT STRIP (Flat High-Speed Neon Street Circuit with 90-deg
    city corners, massive X-Mode Strip straight, and continuous Left & Right 3D Street Fences)
  - 3D Trackside Street Fences / Catch-Fence Barriers (left & right rails + vertical posts)
    on street circuits (Monte Harbor & Las Vegas Night Strip) with physical wall deflection
  - Expanded 6-Round F1 Championship (6 GP Circuits)
New in v1.2:
  - Separated Brake Assist [F3] and Active Aero X-Mode Assist [F4] into independent toggles
    (so players can drive with manual corner braking while keeping automatic Active Aero, or vice versa)
  - Expanded F2-F8 Driving Aids & Damage Controls persisted in ~/.wire_gp_profile.json
New in v1.1:
  - 3D Track Elevation (uphill climbs, downhill plunges, blind crests) & Lateral Banking (camber)
    with classic 90s horizon-occlusion culling and grade/camber physics
  - 3-Mode Camera System [C]: Chase Cam, Clean Halo Cam, and Full 2026 F1 Driver Cockpit
    (rotating F1 steering wheel with OLED telemetry, RPM LEDs, X-MODE & glowing OVERRIDE badge,
    left/right rear-view mirrors with live opponent wireframes, and eye-level corner HUD)
  - Persistent Profile & 6-Round F1 Championship Save System (~/.wire_gp_profile.json) with
    per-circuit Best Lap Records, Career Stats, and Main Menu Reset Scores confirmation
New in v0.8:
  - Spatial + Doppler Opponent V6 Engine Audio (approaching pitch rise, pass-by drop, stereo pan)
  - Configurable CRASH / DAMAGE Mode (ON / OFF) in the Race Weekend Setup Menu (and live on F8):
      * 3D Wireframe Sparks & Flying Carbon Debris Particles on Impact
      * Synthesized Metallic Crunch & Impact Audio
      * Progressive Front/Rear Wing Damage (reduces downforce & top speed)
      * High-Speed Terminal Crash (DNF / Pit Repair on R)
  - Full GP Weekend Loop (Practice, Qualifying, Race), 3 Circuits, 0-19 AI Opponents, 2026 Active Aero
Author and maintainer: Tomo Popovic
AI-assisted development: Google Gemini and OpenAI ChatGPT
"""

import math
import time
from functools import lru_cache
from wgpcore.performance import PROFILES, QUALITY, trig, ring, lod, visible_sphere, camera_sources, AdaptiveQuality
from wgpcore.environment import build_index, resolve_velocity, StaticIndex
from wgpcore import pitlane as pl
from wgpcore import circuit_design as cd
import logging
from datetime import datetime
from wgpcore.replay import Recorder, LapLog, replay_view
from wgpcore.identity import TEAMS, SHAPES, team_for, shape_point, brand_faces, emblem_edges, vector_color
from wgpcore.director import interesting_target, camera_anchor
from wgpcore.tunnel import tunnel_faces, inside as in_tunnel
from wgpcore.archive import load_archive, archive_paths
from copy import copy, deepcopy
from wgpcore.input_devices import ControllerManager, sanitize as sanitize_input, binding as input_binding, capture_axis, mapping_conflict, AXES as INPUT_AXES, BUTTONS as INPUT_BUTTONS
from wgpcore.presentation import LIVERIES, RESOLUTIONS, focal_length, map_points, rear_number_edges
from wgpcore.geometry import LAYOUTS, rounded_loop, aero_zones, project_polyline
from wgpcore.racing import LapTracker, classify, FixedClock
from wgpcore.collision import obb_contact
from wgpcore.persistence import read_json, atomic_write
from wgpcore.scenery import PALETTES, build_scenery, mesh, mix
from wgpcore import physics as phys
from wgpcore import weekend as wk
from wgpcore.driving_control import (keyboard_controls, power_turn_allowed, power_turn_step,
                                    digital_pedals, digital_steering)
from wgpcore.car_detail import detail_faces, damaged_point
from wgpcore.driver import STYLES, traffic_plan
from pathlib import Path
import random
import sys
import numpy as np
try:
    import pygame
except ModuleNotFoundError as exc:
    if exc.name != "pygame": raise
    pygame = None  # numerical/headless tests do not require SDL

# --- Configuration & Resolutions (matching Sol Vectors) ---
from wgpcore.garage import SETTINGS, HELP_PAGES, sponsor_for, aero_flap, close_detail_faces

_cached_focal=lru_cache(maxsize=128)(focal_length)
VERSION = "2.0.0-rc10"

# Retro Vector / Telemetric Color Palette
BG_COLOR = (6, 10, 16)
GRID_COLOR = (16, 36, 48)
TRACK_EDGE_COLOR = (0, 230, 180)
TRACK_CENTER_COLOR = (25, 75, 85)

# Speed-graded Ideal Racing Line palette
LINE_FAST_GREEN = (55, 235, 115)
LINE_MED_ORANGE = (255, 165, 45)
LINE_SLOW_RED = (255, 60, 70)

KERB_RED = (255, 65, 65)
KERB_WHITE = (230, 240, 255)
CAR_MAIN_COLOR = (0, 255, 255)
CAR_ACCENT_COLOR = (255, 70, 90)
CAR_WHEEL_COLOR = (180, 220, 235)
HELMET_COLOR = (255, 215, 60)
VISOR_COLOR = (80, 245, 255)
X_MODE_COLOR = (80, 255, 110)
MOUNTAIN_COLOR = (25, 65, 95)
HUD_CYAN = (0, 240, 255)
HUD_GREEN = (70, 255, 120)
HUD_AMBER = (255, 195, 40)
HUD_RED = (255, 65, 75)
HUD_DIM = (110, 145, 165)

# 2026 Grid Team Liveries (Primary, Accent, Short Tag)
TEAM_LIVERIES = [(primary,accent,tag) for tag,name,primary,accent,shape in TEAMS]

AI_LEVELS = [("NOVICE",.70),("ROOKIE",.78),("SPORT",.85),("CLUB",.88),
             ("EXPERT",.92),("PRO",.96),("ELITE",1.),("ACE",1.03),("MASTER",1.06),("LEGEND",1.10)]
LEGACY_AI_INDICES=(1,3,5,7)
AI_DEFAULT=3

CIRCUIT_CATALOG = [
    {
        "id": "VELOCE",
        "name": "1. AUTODROMO VELOCE (Banked High-Speed Temple)",
        "desc": "Long X-Mode straights, banked sweeping bends & heavy braking chicanes",
        # Gentle stadium roll + steep banked final Parabolica curve
        "elev_waves": [(1, 4.5, 0.0), (2, 2.5, 0.4)],
        "max_bank_deg": 14.0,
    },
    {
        "id": "ARDENNES",
        "name": "2. ARDENNES GP (Hills & Forest)",
        "desc": "Steep valley climb, blind hilltop crests & sweeping forest bends",
        # Dramatic Eau Rouge climb after Turn 1 & Kemmel ridge
        "elev_waves": [(1, 14.5, -0.55), (2, 7.0, -1.1), (3, 3.2, 0.3)],
        "max_bank_deg": 8.5,
    },
    {
        "id": "PACIFICA",
        "name": "3. PACIFICA TECHNICAL (Hills & Sweepers)",
        "desc": "Climbing S-curves, banked sweeping bends, blind crest & fast sweeping kink",
        "elev_waves": [(1, 10.5, -0.35), (2, 6.2, 0.25), (4, 2.5, 0.0)],
        "max_bank_deg": 11.0,
    },
    {
        "id": "HARBOR",
        "name": "4. MONTE HARBOR (Climb & Seafront)",
        "street_fences": True,
        "desc": "Uphill climb, steep descent, harbor chicane & tight hairpin",
        "elev_waves": [(1, 12.0, -0.20), (2, 6.5, -0.75)],
        "max_bank_deg": 5.0,
    },
    {
        "id": "HIGHLANDS",
        "name": "5. HIGHLANDS GP (Rollercoaster)",
        "desc": "Plunging S-bends, banked final corner & long uphill main straight",
        "elev_waves": [(1, 13.0, 0.65), (2, 5.5, -0.30)],
        "max_bank_deg": 12.5,
    },
    {
        "id": "VEGAS",
        "name": "6. NEON STRIP GP (Neon Street Circuit)",
        "desc": "Flat high-speed boulevard, 90-deg city turns & continuous left/right street fences",
        "elev_waves": [],
        "max_bank_deg": 0.0,
        "street_fences": True,
    },
    {
        "id": "ADRIATIC", "name": "7. ADRIATIC GP (Coastal Highlands)",
        "desc": "Fictional Adriatic coastal circuit: waterfront, hills, tunnel and protected runoff",
        "elev_waves": [(1, 15., -.35),(2, 7., .2),(3, 3., -.4)], "max_bank_deg": 8.,
    },
]



F1_POINTS_TABLE = [25, 18, 15, 12, 10, 8, 6, 4, 2, 1]


class ProfileSaveManager:
    """Persistent JSON profile storing Track Records, Career Stats, Settings & 6-Round Championship."""

    def __init__(self, save_path=None):
        if save_path is None:
            self.save_path = Path.home() / ".wire_gp_profile.json"
        else:
            self.save_path = Path(save_path)
        self.data = self._default_data()
        self.load()

    def _default_data(self):
        return {
            "version": VERSION,
            "physics_revision": phys.REVISION,
            "ai_scale_revision": 1,
            "physics_records": {},
            "track_revision": 2,
            "legacy_records": {},
            "records": {},  # circuit_id -> {"qual": float|None, "race": float|None}
            "stats": {
                "races_completed": 0,
                "wins": 0,
                "podiums": 0,
                "poles": 0,
                "total_laps": 0,
                "total_km": 0.0,
            },
            "settings": {
                "ai_count": 9,
                "ai_level_idx": AI_DEFAULT,
                "race_laps_idx": 1,
                "crash_mode_enabled": True,
                "camera_mode": 0,
                "render_mode": "WIREFRAME",
                "res_idx": 1,
                "livery_idx": 0, "compact_hud": True, "keyboard_wasd": False, "pit_assist": True, "dynamic_fov": False, "archive_session": False,
                "assist_auto_gear": True,
                "assist_brake": True,
                "assist_auto_aero": True,
                "assist_tc_abs": True,
                "assist_pace_notes": True,
                "assist_racing_line": True,
                "scenery_detail": True, "show_fps": True, "muted": False, "quality_idx": 1, "adaptive_quality": False, "perf_overlay": False, "render_scale_idx": 0,
                "weekend_mode": "CLASSIC", "compound": "MEDIUM", "controller": sanitize_input(None),
            },
            "championship": None,
        }

    def load(self):
        self.last_error = None
        for path in (self.save_path, self.save_path.with_name(self.save_path.name + ".bak")):
            if not path.exists():
                continue
            try:
                loaded = read_json(path)
                data = self._default_data()
                for k in ("records", "stats", "settings", "legacy_records", "physics_records"):
                    if isinstance(loaded.get(k), dict):
                        data[k].update(loaded[k])
                settings = data["settings"]
                if loaded.get("ai_scale_revision") != 1 and type(settings.get("ai_level_idx")) is int and "ai_level_idx" in loaded.get("settings",{}):
                    settings["ai_level_idx"]=LEGACY_AI_INDICES[max(0,min(3,settings["ai_level_idx"]))]
                settings["controller"] = sanitize_input(settings.get("controller"))
                if "assist_aero_brake" in settings:
                    legacy = bool(settings.pop("assist_aero_brake"))
                    for key in ("assist_brake", "assist_auto_aero"):
                        if key not in loaded.get("settings", {}): settings[key] = legacy
                defaults = self._default_data()["settings"]
                for key, maximum in (("quality_idx",3),("render_scale_idx",3),("ai_count",19),("ai_level_idx",len(AI_LEVELS)-1),("race_laps_idx",3),("camera_mode",3),("res_idx",len(RESOLUTIONS)-1),("livery_idx",len(LIVERIES)-1)):
                    value = settings.get(key)
                    settings[key] = min(maximum,max(0,value)) if type(value) is int else defaults[key]
                for key, value in defaults.items():
                    if type(value) is bool and type(settings.get(key)) is not bool: settings[key] = value
                if settings["weekend_mode"] not in wk.MODES: settings["weekend_mode"]="CLASSIC"
                if settings["compound"] not in wk.COMPOUNDS: settings["compound"]="MEDIUM"
                if settings["render_mode"] not in ("WIREFRAME","GP1 SOLID"): settings["render_mode"] = "WIREFRAME"
                for key, value in self._default_data()["stats"].items():
                    v=data["stats"].get(key)
                    if type(v) not in (int,float) or not math.isfinite(v) or v<0: data["stats"][key]=value
                for cid, rec in list(data["records"].items()):
                    if not isinstance(rec,dict): del data["records"][cid]; continue
                    for key in ("qual","race"):
                        v=rec.get(key)
                        if type(v) not in (int,float) or not math.isfinite(v) or v<=0: rec[key]=None
                if loaded.get("track_revision") != 2:
                    data["legacy_records"].update(data["records"])
                    data["records"] = {}
                elif loaded.get("physics_revision") != phys.REVISION:
                    if data["records"]:
                        key = "revision-1" if loaded.get("physics_revision") == 1 else "v1.5-v1.6" if loaded.get("physics_revision") is None else f"revision-{loaded.get('physics_revision')}"
                        if not isinstance(data["physics_records"].get(key),dict): data["physics_records"][key]={}
                        data["physics_records"][key].update(data["records"])
                    data["records"] = {}
                if isinstance(loaded.get("legacy_championship"),dict):
                    data["legacy_championship"]=loaded["legacy_championship"]
                champ = loaded.get("championship")
                if isinstance(champ,dict):
                    if loaded.get("ai_scale_revision") != 1 and type(champ.get("ai_level_idx")) is int:
                        champ["ai_level_idx"]=LEGACY_AI_INDICES[max(0,min(3,champ["ai_level_idx"]))]
                    idx=champ.get("round_idx")
                    if (type(idx) is int and 0<=idx<=len(CIRCUIT_CATALOG) and
                        isinstance(champ.get("standings"),dict) and isinstance(champ.get("round_results"),list) and
                        all(type(champ.get(k)) is int and 0<=champ[k]<=m for k,m in (("ai_count",19),("ai_level_idx",len(AI_LEVELS)-1),("race_laps_idx",3))) and
                        all(type(v) is int and v>=0 for v in champ["standings"].values())):
                        rounds=champ.get("total_rounds",6)
                        if type(rounds) is not int or rounds not in (6,7): rounds=len(CIRCUIT_CATALOG)
                        if idx>rounds: rounds=len(CIRCUIT_CATALOG)
                        champ["total_rounds"]=rounds
                        champ["active"]=bool(champ.get("active")) and idx<rounds
                        champ["completed"]=idx==rounds
                        data["championship"]=champ
                    else:
                        data["legacy_championship"]=champ
                self.data=data
                return
            except (OSError, ValueError, TypeError, OverflowError, RecursionError) as exc:
                self.last_error = str(exc)
                logging.warning("Cannot load profile %s: %s",path,exc)

    def save(self):
        try:
            atomic_write(self.save_path,self.data)
            self.last_error = None
            return True
        except (OSError, ValueError, TypeError) as exc:
            self.last_error = str(exc)
            logging.error("Cannot save profile %s: %s",self.save_path,exc)
            return False

    def get_record(self, circuit_id):
        rec = self.data["records"].get(circuit_id, {})
        return rec.get("qual"), rec.get("race")

    def update_lap_record(self, circuit_id, lap_time, is_race):
        if lap_time is None or lap_time <= 10.0:
            return False
        rec = self.data["records"].setdefault(circuit_id, {"qual": None, "race": None})
        key = "race" if is_race else "qual"
        prev = rec.get(key)
        if prev is None or lap_time < prev:
            rec[key] = round(float(lap_time), 3)
            self.save()
            return True
        return False

    def record_lap_distance(self, track_len_m):
        self.data["stats"]["total_laps"] += 1
        self.data["stats"]["total_km"] = round(self.data["stats"]["total_km"] + (track_len_m / 1000.0), 2)
        self.save()

    def record_qualifying_result(self, pos):
        if pos == 1:
            self.data["stats"]["poles"] += 1
            self.save()

    def record_race_result(self, pos):
        self.data["stats"]["races_completed"] += 1
        if pos == 1:
            self.data["stats"]["wins"] += 1
        if pos <= 3:
            self.data["stats"]["podiums"] += 1
        self.save()

    def start_new_championship(self, ai_count, ai_level_idx, race_laps_idx):
        standings = {"YOU": 0}
        for k in range(ai_count):
            _, _, tag = TEAM_LIVERIES[k % len(TEAM_LIVERIES)]
            standings[f"{tag}{k+1:02d}"] = 0
        self.data["championship"] = {
            "active": True,
            "completed": False,
            "round_idx": 0,  # across CIRCUIT_CATALOG
            "total_rounds": len(CIRCUIT_CATALOG),
            "ai_count": ai_count,
            "ai_level_idx": ai_level_idx,
            "race_laps_idx": race_laps_idx,
            "standings": standings,
            "round_results": [],
        }
        self.save()
        return self.data["championship"]

    def record_championship_round(self, standings_list):
        champ = self.data.get("championship")
        if not champ or not champ.get("active") or champ["round_idx"] >= len(CIRCUIT_CATALOG):
            return None
        pts_map = champ["standings"]
        player_pos = 1
        for pos_idx, entry in enumerate(standings_list):
            tag = "YOU" if entry["is_player"] else entry["tag"]
            if entry["is_player"]:
                player_pos = pos_idx + 1
            pts = F1_POINTS_TABLE[pos_idx] if pos_idx < len(F1_POINTS_TABLE) else 0
            if entry.get("dnf") or entry.get("finish_time") is None:
                pts = 0
            pts_map[tag] = pts_map.get(tag, 0) + pts

        circ_name = CIRCUIT_CATALOG[champ["round_idx"]]["id"]
        champ["round_results"].append({"round": champ["round_idx"] + 1, "circuit": circ_name, "player_pos": player_pos})
        champ["round_idx"] += 1
        if champ["round_idx"] >= champ["total_rounds"]:
            champ["active"] = False
            champ["completed"] = True
        self.save()
        return champ

    def reset_all_scores(self):
        saved_settings = dict(self.data.get("settings", {}))
        self.data = self._default_data()
        self.data["settings"].update(saved_settings)
        self.save()


class DebrisParticle:
    """3D Wireframe Spark or Flying Carbon Wing Fragment spawned during collisions."""

    def __init__(self, x, y, z, vx, vy, vz, color, is_shard=False):
        self.x = x
        self.y = y
        self.z = z
        self.vx = vx
        self.vy = vy
        self.vz = vz
        self.color = color
        self.is_shard = is_shard
        self.life = random.uniform(0.55, 1.35) if is_shard else random.uniform(0.25, 0.65)
        self.angle = random.uniform(0.0, 2.0 * math.pi)
        self.spin = random.uniform(-12.0, 12.0)
        self.size = random.uniform(0.22, 0.42) if is_shard else 0.12

    def update(self, dt):
        self.life -= dt
        self.vy -= 14.5 * dt  # gravity
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.z += self.vz * dt
        self.angle += self.spin * dt

        if self.y < 0.03:
            self.y = 0.03
            self.vy = abs(self.vy) * 0.45
            self.vx *= 0.72
            self.vz *= 0.72


class WheelInputManager(ControllerManager):
    """SDL adapter; retained public name for compatibility."""
    def __init__(self, config=None):
        super().__init__(pygame.joystick, config)


class EngineAudio:
    """
    Real-Time Procedural 2026 V6 Turbo Hybrid Synthesizer with:
      - 44.1kHz Multi-Harmonic 1.6L V6 ICE (cylinder firing pulse, sub-octave growl, exhaust resonance)
      - Turbocharger Spool + Lift-Off Wastegate Flutter & Exhaust Overrun Crackle
      - Pneumatic Gear-Shift Cut/Blip Transients + 350kW MGU-K Electric Whine
      - Nearest AI Opponent Spatial + Doppler-Shifted V6 Engine Audio (Stereo Panned)
    """

    def __init__(self, sample_rate=44100):
        self.sample_rate = sample_rate
        self.channels = 1
        self.enabled = False
        self.phase_engine = 0.0
        self.phase_turbo = 0.0
        self.phase_override = 0.0
        self.phase_scrub = 0.0
        self.phase_rival = 0.0
        self.rival_phases = {}
        self.turbo_spool = 0.0
        self.prev_throttle = 0.0
        self.prev_gear = 1
        self.shift_blip_timer = 0.0
        self.overrun_timer = 0.0
        self.channel = None
        self.sfx_channel = None

        try:
            if pygame.mixer.get_init():
                pygame.mixer.quit()
            pygame.mixer.pre_init(frequency=sample_rate, size=-16, channels=2, buffer=1024)
            pygame.mixer.init()
            init_info = pygame.mixer.get_init()
            if init_info:
                self.sample_rate, _, self.channels = init_info
            self.channel = pygame.mixer.Channel(0)
            self.sfx_channel = pygame.mixer.Channel(1)
            self.enabled = True
        except Exception:
            self.enabled = False

    def play_start_beep(self, go_signal=False, muted=False):
        if not self.enabled or muted or not self.sfx_channel:
            return
        dur = 0.28 if go_signal else 0.14
        freq = 880.0 if go_signal else 440.0
        n = int(self.sample_rate * dur)
        t = np.arange(n, dtype=np.float32) / self.sample_rate
        env = np.exp(-t * (6.0 if go_signal else 10.0))
        sig = 0.30 * env * np.sin(2.0 * np.pi * freq * t)
        pcm = np.clip(sig * 32767.0, -32767, 32767).astype(np.int16)
        if self.channels == 2:
            pcm = np.column_stack((pcm, pcm))
        self.sfx_channel.play(pygame.sndarray.make_sound(pcm))

    def play_crash_sfx(self, intensity=1.0, muted=False):
        """Synthesize metallic impact thud + carbon-fiber shatter noise."""
        if not self.enabled or muted or not self.sfx_channel:
            return
        intensity = max(0.25, min(1.5, intensity))
        dur = 0.24 + 0.18 * min(1.0, intensity)
        n = int(self.sample_rate * dur)
        t = np.arange(n, dtype=np.float32) / self.sample_rate

        # Low-end chassis impact thud (110Hz -> 38Hz pitch drop)
        thud_freq = 110.0 * np.exp(-t * 9.0) + 35.0
        thud = np.sin(2.0 * np.pi * thud_freq * t) * np.exp(-t * 11.0)

        # Band-passed metallic/carbon crunch
        noise = np.random.uniform(-1.0, 1.0, n).astype(np.float32)
        kernel = np.ones(6, dtype=np.float32) / 6.0
        crunch = np.convolve(noise, kernel, mode="same") * np.exp(-t * (14.0 / intensity))

        sig = np.tanh((0.65 * thud + 0.55 * crunch) * (1.2 + intensity)) * 0.45
        pcm = np.clip(sig * 32767.0, -32767, 32767).astype(np.int16)
        if self.channels == 2:
            pcm = np.column_stack((pcm, pcm))
        self.sfx_channel.play(pygame.sndarray.make_sound(pcm))

    def play_pit_sfx(self,muted=False):
        if not self.enabled or muted or not self.sfx_channel: return
        if not hasattr(self,'_pit_sound'):
            pcm=pl.service_pcm(self.sample_rate,self.channels)
            self._pit_sound=pygame.sndarray.make_sound(pcm)
        self.sfx_channel.play(self._pit_sound)

    def update(self, rpm, throttle, override_active, tire_slip, kerb_hit,
               rival_info=None, muted=False, gear=1, speed=0., wetness=0., external=False):
        """
        rival_info: legacy tuple or list of (id, distance_m, closing_speed_mps, pan, rpm)
        """
        if not self.enabled or muted:
            if self.channel and self.channel.get_busy():
                self.channel.stop()
            return

        if self.channel.get_queue() is not None:
            return

        chunk_sec = 0.090
        n_samples = int(self.sample_rate * chunk_sec)
        t = np.arange(n_samples, dtype=np.float32) / self.sample_rate

        # Detect gear shift & throttle lift-off for realistic exhaust pops / wastegate flutter
        if gear != self.prev_gear:
            self.shift_blip_timer = 0.075
            self.prev_gear = gear
        if self.prev_throttle - throttle > 0.35 and rpm > 8500.0:
            self.overrun_timer = 0.24
        self.prev_throttle = throttle


        # Smooth turbocharger spool inertia
        target_spool = min(1.0, (rpm / 14500.0) * (0.35 + 0.65 * throttle))
        self.turbo_spool += (target_spool - self.turbo_spool) * 0.25

        # 1. Realistic 1.6L 90-degree V6 Turbo Hybrid Engine Harmonics
        # Firing frequency = (RPM / 60) * 3 cylinders per rev; crank freq = RPM / 60
        rpm_eff = rpm * (0.93 if self.shift_blip_timer > 0.0 else 1.0)
        base_freq = (rpm_eff / 60.0) * 3.0
        omega_e = 2.0 * np.pi * base_freq
        phases_e = self.phase_engine + omega_e * t
        self.phase_engine = float((phases_e[-1] + omega_e / self.sample_rate) % (4.0 * np.pi))

        # Cylinder-bank pulse envelope (gives unmistakable F1 V6 metallic rasp & bark)
        pulse_mod = 0.78 + 0.22 * np.cos(phases_e)
        v6_raw = (
            0.46 * np.sin(phases_e)                       # Primary 3rd-order firing fundamental
            + 0.24 * np.sin(0.5 * phases_e + 0.35)        # 1.5-order crank growl
            + 0.22 * np.sin(2.0 * phases_e + 0.15)        # 6th-order exhaust header scream
            + 0.14 * np.sin(3.0 * phases_e)               # 9th-order high-RPM metallic rasp
            + 0.08 * np.sin(4.0 * phases_e)               # Upper exhaust harmonic
        ) * pulse_mod

        drive = 1.25 + 1.15 * throttle + (0.45 if override_active else 0.0)
        v6 = np.tanh(v6_raw * drive)
        if self.shift_blip_timer > 0.0:
            # Brief ignition cut during upshift / throttle blip on downshift
            v6 *= (0.42 + 0.58 * np.sin(np.pi * t / chunk_sec))

        # Exhaust manifold airflow noise & lift-off overrun crackle / wastegate flutter
        raw_noise = np.random.uniform(-1.0, 1.0, n_samples).astype(np.float32)
        exh_kernel = np.ones(10, dtype=np.float32) / 10.0
        exh_noise = np.convolve(raw_noise, exh_kernel, mode="same")
        exhaust_hiss = exh_noise * (0.025 + 0.065 * throttle * (rpm / 15000.0))

        if self.overrun_timer > 0.0:
            flutter = 0.5 + 0.5 * np.sin(2.0 * np.pi * 42.0 * t)
            pops = (np.abs(raw_noise) > 0.965).astype(np.float32) * 0.35
            exhaust_hiss += (exh_noise * 0.11 * flutter + pops) * min(1.0, self.overrun_timer * 4.0)

        # Turbocharger compressor whistle + MGU-K electric whine
        turbo_freq = 1100.0 + self.turbo_spool * 2900.0
        omega_t = 2.0 * np.pi * turbo_freq
        phases_t = self.phase_turbo + omega_t * t
        self.phase_turbo = float((phases_t[-1] + omega_t / self.sample_rate) % (2.0 * np.pi))
        turbo = (0.015 + 0.045 * self.turbo_spool) * np.sin(phases_t)

        # MGU-K electric motor / straight-cut gearbox whine (scales with speed/RPM)
        mguk_freq = 920.0 + (rpm / 15000.0) * 1850.0
        omega_ov = 2.0 * np.pi * mguk_freq
        phases_ov = self.phase_override + omega_ov * t
        self.phase_override = float((phases_ov[-1] + omega_ov / self.sample_rate) % (4.0 * np.pi))
        mguk_gain = 0.085 if override_active else (0.018 + 0.022 * throttle)
        ov_sig = mguk_gain * (0.75 * np.sin(phases_ov) + 0.25 * np.sin(1.5 * phases_ov))

        # Tire scrub & kerb rumble strips
        scrub = np.zeros(n_samples, dtype=np.float32)
        if tire_slip > 0.32:
            slip_amt = min(1.0, (tire_slip - 0.32) / 0.68)
            squeal_freq = 460.0 + slip_amt * 145.0
            omega_s = 2.0 * np.pi * squeal_freq
            phases_s = self.phase_scrub + omega_s * t
            self.phase_scrub = float((phases_s[-1] + omega_s / self.sample_rate) % (2.0 * np.pi))
            scrub += (0.065 * slip_amt) * np.sin(phases_s)
            scrub += (0.045 * slip_amt) * exh_noise

        if kerb_hit:
            # Realistic sawtooth-like kerb rumble strip thump (56Hz + 112Hz)
            rumble = 0.7 * np.sin(2.0 * np.pi * 56.0 * t) + 0.3 * np.sin(2.0 * np.pi * 112.0 * t)
            scrub += 0.16 * rumble

        player_mono = (0.34 * v6 + exhaust_hiss + turbo + ov_sig + scrub) * 0.62

        # 2. Three independently phased nearby rivals with stereo Doppler panning.
        rival_left=np.zeros(n_samples,dtype=np.float32); rival_right=rival_left.copy()
        if isinstance(rival_info,tuple): rival_info=[(0,*rival_info)]
        for ident,r_dist,closing_mps,pan,r_rpm in (rival_info or [])[:3]:
            if r_dist>=85.: continue
            att=max(0.,1.-r_dist/85.)**1.7
            doppler=343./(343.-max(-90.,min(90.,closing_mps)))
            omega=2.*np.pi*(r_rpm/60.)*3.*doppler
            phase=self.rival_phases.get(ident,0.)+omega*t
            self.rival_phases[ident]=float((phase[-1]+omega/self.sample_rate)%(4.*np.pi))
            if external:
                # Richer firing pulse, subharmonic growl and exhaust rasp; bounded three voices.
                wave=(.46*np.sin(phase)+.23*np.sin(.5*phase+.35)+.22*np.sin(2.*phase+.15)+.14*np.sin(3.*phase)+.08*np.sin(4.*phase))*(.78+.22*np.cos(phase))
                sig=.29*att*(np.tanh(wave*2.1)+.07*exh_noise)
            else:
                wave=.55*np.sin(phase)+.30*np.sin(2.*phase)+.15*np.sin(3.*phase)
                sig=.18*att*np.tanh(wave*1.4)
            rival_left+=sig*math.sqrt(max(0.,min(1.,.5*(1.-pan))))
            rival_right+=sig*math.sqrt(max(0.,min(1.,.5*(1.+pan))))
        player_mono+=exh_noise*(.065*min(1.,abs(speed)/90.)**1.5+.035*max(0.,min(1.,wetness))*min(1.,abs(speed)/60.))
        if external: player_mono*=0.
        if self.channels==2:
            pcm=np.column_stack((np.clip((player_mono+rival_left)*32767.,-32767,32767),np.clip((player_mono+rival_right)*32767.,-32767,32767))).astype(np.int16)
        else:
            pcm=np.clip((player_mono+.707*(rival_left+rival_right))*32767.,-32767,32767).astype(np.int16)

        self.shift_blip_timer=max(0.,self.shift_blip_timer-chunk_sec)
        self.overrun_timer=max(0.,self.overrun_timer-chunk_sec)
        sound = pygame.sndarray.make_sound(pcm)

        if not self.channel.get_busy():
            self.channel.play(sound)
        else:
            self.channel.queue(sound)


class Track:
    """Closed 3D GP circuit with 3D Elevation (hills/drops), Lateral Banking (camber) & Sub-Node Spline."""

    def __init__(self, circuit_def, circuit_revision=cd.REVISION):
        self.circuit_revision=circuit_revision
        self.circuit_def = circuit_def
        self.name = circuit_def["name"]
        self.width = 16.5
        self.has_street_fences = bool(circuit_def.get("street_fences", False))
        self.points = []
        self.tangents = []
        self.normals = []
        self.headings = []
        self.cum_dist = []
        self.curvatures = []
        self.elevations = []
        self.slopes = []
        self.bank_angles = []
        self.ideal_line = []
        self.ideal_lat_offsets = []
        self.ideal_rec_mps = []
        self.ideal_rec_kmh = []
        self.ideal_colors = []
        self.active_aero_zones = []
        self.grandstands = []
        self.turn_signs = []
        self._build_circuit()
        self._visual_scene = None  # meshes lazy; physical footprints shared across quality levels
        self.safety=cd.build(self) if self.circuit_revision else None
        self.scenery_props = build_scenery(self)
        self.environment = StaticIndex([*build_index(self.scenery_props,self).obstacles,*(self.safety.obstacles if self.safety else ())])
        self.pit = None
        self.pit_revision = 0

    def configure_pit(self, mode, revision=pl.REVISION):
        self.weekend_mode=mode
        if mode=="CLASSIC" or revision!=pl.REVISION: return
        self.pit=pl.PitLane(self.total_length); self.pit_revision=revision
        self.scenery_props=self.pit.scenery(self,self.scenery_props)
        self.environment=StaticIndex([*build_index(self.scenery_props,self).obstacles,*self.pit.obstacles(self),*(self.safety.obstacles if self.safety else ())])
        self.pit_mesh=self.pit.mesh(self); self._visual_scene=None
        self.pit_center=self.pit.point(self,0,pl.CENTER); self.pit_map=tuple(self.pit.point(self,d,self.pit.center(d)) for d in range(int(pl.ENTRY),int(pl.EXIT)+1,15))
        self.pit_timing=tuple(self.pit.point(self,0,pl.CENTER+side*pl.HALF,.1) for side in (-1,1))
        self.pit_signs=tuple(self.pit.point(self,d,self.pit.center(d)-3.8,.1) for d in (pl.ENTRY+24,pl.EXIT-24))
        self.pit_box_labels=tuple(self.pit.point(self,d,-21.2,2.2) for d in pl.BOXES)
        self.pit_reservations={}

    def pit_contains(self,d,lat):
        return self.pit.contains(d,lat) if self.pit else wk.in_strip(d,lat)

    def clamp_ai_lat(self,car,lat):
        return self.pit.clamp_ai(car.dist_along,lat,getattr(car,"pit_route",False),self.width) if self.pit else phys.clamp(lat,-self.width*.44,self.width*.44)

    def reserve_pit(self,car,others):
        # The owner remains reserved until physically clear of the service box.
        box=car.strategy.box; owner=self.pit_reservations.get(box)
        if owner is not None and owner is not car:
            st=getattr(owner,"strategy",None)
            if st is None or getattr(owner,"finished",False) or getattr(owner,"crashed_out",False) or getattr(owner,"race_inactive",False) or (st.serviced and self.pit.remaining(owner.dist_along if hasattr(owner,"dist_along") else getattr(owner,"pit_dist",0.),box)<-8) or not getattr(owner,"pit_route",False):
                self.pit_reservations.pop(box,None); owner=None
        if owner is None: self.pit_reservations[box]=car; owner=car
        return owner is car

    def _build_circuit(self):
        pts = rounded_loop(LAYOUTS[self.circuit_def["id"]])
        n = len(pts)
        self.points = pts
        next_pts = np.roll(pts, -1, axis=0)

        vecs = next_pts - pts
        seg_lengths = np.linalg.norm(vecs, axis=1)
        self.segment_vectors = vecs
        self.segment_lengths = seg_lengths
        self.tangents = vecs / seg_lengths[:, None]
        self.normals = np.column_stack([self.tangents[:, 1], -self.tangents[:, 0]])
        self.headings = np.arctan2(self.tangents[:, 0], self.tangents[:, 1])

        self.cum_dist = np.zeros(n, dtype=np.float64)
        self.cum_dist[1:] = np.cumsum(seg_lengths[:-1])
        self.total_length = float(np.sum(seg_lengths))
        self.avg_step = self.total_length / float(n)

        t_prev = np.roll(self.tangents, 1, axis=0)
        cross = t_prev[:, 0] * self.tangents[:, 1] - t_prev[:, 1] * self.tangents[:, 0]
        dot = np.clip(np.sum(t_prev * self.tangents, axis=1), -1.0, 1.0)
        angles = np.arctan2(cross, dot)
        self.curvatures = angles / seg_lengths

        # Compute closed-loop 3D elevation profile Y(s) + longitudinal grade slope + lateral banking
        fracs = self.cum_dist / max(1.0, self.total_length)
        elev = np.zeros(n, dtype=np.float64)
        for harm, amp, phase in self.circuit_def.get("elev_waves", []):
            elev += amp * (np.sin(2.0 * math.pi * harm * fracs + phase) - math.sin(phase))
        # Taper smoothly near start/finish straight so grid box is level
        taper = np.sin(math.pi * fracs) ** 1.35
        elev *= taper
        for _ in range(4):
            elev = 0.25 * np.roll(elev, 1) + 0.50 * elev + 0.25 * np.roll(elev, -1)
        self.elevations = elev

        next_elev = np.roll(elev, -1)
        self.slopes = np.arctan2(next_elev - elev, seg_lengths)

        max_bank_rad = math.radians(self.circuit_def.get("max_bank_deg", 8.0))
        # Positive curvature = left turn -> right edge higher (positive bank angle)
        raw_bank = np.clip(self.curvatures / 0.012, -1.0, 1.0) * max_bank_rad
        for _ in range(6):
            raw_bank = 0.25 * np.roll(raw_bank, 1) + 0.50 * raw_bank + 0.25 * np.roll(raw_bank, -1)
        self.bank_angles = raw_bank

        self.active_aero_zones = aero_zones(self.curvatures, self.cum_dist, self.total_length)

        self._compute_ideal_racing_line()

        self._place_scenery_and_signs()

    def surface_height_at(self, idx, lat_offset):
        """World Y elevation at track node idx and lateral offset (accounts for banking camber)."""
        base_y = float(self.elevations[idx])
        bank = float(self.bank_angles[idx])
        return base_y + lat_offset * math.sin(bank)

    def sample_at_distance(self, dist):
        n = len(self.points)
        d = dist % self.total_length
        idx = int(np.searchsorted(self.cum_dist, d, side="right")) - 1
        idx = max(0, min(n - 1, idx))
        nxt = (idx + 1) % n

        d0 = self.cum_dist[idx]
        d1 = self.cum_dist[nxt] if nxt > 0 else self.total_length
        span = max(1e-5, d1 - d0)
        alpha = max(0.0, min(1.0, (d - d0) / span))

        p0, p1 = self.points[idx], self.points[nxt]
        pos = p0 * (1.0 - alpha) + p1 * alpha

        n0, n1 = self.normals[idx], self.normals[nxt]
        nrm = n0 * (1.0 - alpha) + n1 * alpha
        nrm_len = math.hypot(nrm[0], nrm[1])
        if nrm_len > 1e-6:
            nrm /= nrm_len

        h0 = float(self.headings[idx])
        h1 = float(self.headings[nxt])
        dh = (h1 - h0 + math.pi) % (2.0 * math.pi) - math.pi
        heading = h0 + dh * alpha

        y0, y1 = float(self.elevations[idx]), float(self.elevations[nxt])
        elev_y = y0 * (1.0 - alpha) + y1 * alpha

        s0, s1 = float(self.slopes[idx]), float(self.slopes[nxt])
        slope = s0 * (1.0 - alpha) + s1 * alpha

        b0, b1 = float(self.bank_angles[idx]), float(self.bank_angles[nxt])
        bank = b0 * (1.0 - alpha) + b1 * alpha

        return idx, pos, nrm, heading, elev_y, slope, bank

    def _compute_ideal_racing_line(self):
        n = len(self.points)
        max_lat = self.width * 0.34
        lat_offsets = np.zeros(n, dtype=np.float64)

        for i in range(n):
            k_now = self.curvatures[i]
            k_ahead = 0.0
            for s in range(4, 16):
                cand = self.curvatures[(i + s) % n]
                if abs(cand) > abs(k_ahead):
                    k_ahead = cand

            k_behind = 0.0
            for s in range(3, 12):
                cand = self.curvatures[(i - s) % n]
                if abs(cand) > abs(k_behind):
                    k_behind = cand

            if abs(k_now) > 0.0055:
                inside_sign = -1.0 if k_now > 0 else 1.0
                strength = min(1.0, abs(k_now) / 0.012)
                lat_offsets[i] = inside_sign * max_lat * strength
            elif abs(k_ahead) > 0.0065:
                outside_sign = 1.0 if k_ahead > 0 else -1.0
                strength = min(1.0, abs(k_ahead) / 0.012)
                lat_offsets[i] = outside_sign * max_lat * 0.85 * strength
            elif abs(k_behind) > 0.0065:
                outside_sign = 1.0 if k_behind > 0 else -1.0
                strength = min(1.0, abs(k_behind) / 0.012)
                lat_offsets[i] = outside_sign * max_lat * 0.80 * strength

        for _ in range(8):
            prev_l = np.roll(lat_offsets, 1)
            next_l = np.roll(lat_offsets, -1)
            lat_offsets = 0.25 * prev_l + 0.50 * lat_offsets + 0.25 * next_l

        self.ideal_lat_offsets = lat_offsets
        self.ideal_line = self.points + self.normals * lat_offsets[:, None]

        v_limit = np.full(n, 88.0, dtype=np.float64)
        for i in range(n):
            v_limit[i] = phys.corner_speed(-float(self.curvatures[i]), float(self.bank_angles[i]))

        max_brake_decel = 11.5
        for _ in range(2):
            for i in range(n - 1, -1, -1):
                nxt = (i + 1) % n
                v_allowed = math.sqrt(v_limit[nxt] ** 2 + 2.0 * max_brake_decel * self.segment_lengths[i])
                if v_allowed < v_limit[i]:
                    v_limit[i] = v_allowed

        # Separate a safety/braking ceiling from nominal unboosted reachable pace.
        self.brake_rec_mps = v_limit.copy()
        # A separate upper envelope for AI using active aero/ERS. The nominal
        # reference and player Brake Assist are unchanged.
        ai_limit=np.array([97.2 if abs(k)<.0025 else phys.corner_speed(-float(k),float(b))*1.08 for k,b in zip(self.curvatures,self.bank_angles)])
        for _ in range(2):
            for i in range(n-1,-1,-1):
                ai_limit[i]=min(ai_limit[i],math.sqrt(ai_limit[(i+1)%n]**2+2*11.5*self.segment_lengths[i]))
        self.ai_brake_mps=ai_limit
        self.ai_straight_weight=np.clip((np.minimum(ai_limit,97.2)-55.)/30.,0.,1.)*np.clip(1.-np.abs(self.curvatures)/.0045,0.,1.)
        aero = [self.is_in_aero_zone(d) for d in self.cum_dist]
        # Start at the tightest corner and propagate around the closed loop.
        start = int(np.argmin(v_limit))
        for _ in range(2):
            for j in range(n):
                i=(start+j)%n; nxt=(i+1)%n; v=float(v_limit[i])
                acc=phys.pace_acceleration(v,aero[i],float(self.slopes[i]),float(self.curvatures[i]),float(self.bank_angles[i]))
                v_limit[nxt]=min(v_limit[nxt],math.sqrt(max(1.,v*v+2*acc*self.segment_lengths[i])))
            for j in range(n-1,-1,-1):
                i=(start+j)%n; nxt=(i+1)%n
                v_limit[i]=min(v_limit[i],math.sqrt(v_limit[nxt]**2+2*11.5*self.segment_lengths[i]))
        self.ideal_rec_mps = v_limit
        self.ideal_rec_kmh = v_limit * 3.6
        self.ideal_colors = []
        for kmh in self.ideal_rec_kmh:
            if kmh >= 245.0:
                self.ideal_colors.append(LINE_FAST_GREEN)
            elif kmh >= 175.0:
                self.ideal_colors.append(LINE_MED_ORANGE)
            else:
                self.ideal_colors.append(LINE_SLOW_RED)

    def _place_scenery_and_signs(self):
        n = len(self.points)
        in_corner = False

        for i in range(n):
            k = self.curvatures[i]
            abs_k = abs(k)
            if abs_k > 0.0072 and not in_corner:
                in_corner = True
                turn_dir = -1 if k > 0 else 1
                outside_side = 1.0 if k > 0 else -1.0

                board_specs = [(185.0, "300", HUD_AMBER), (125.0, "200", HUD_AMBER), (65.0, "100", HUD_RED)]
                if abs_k < 0.010:
                    board_specs = [(115.0, "200", HUD_CYAN), (60.0, "100", HUD_AMBER)]

                if self.circuit_revision:
                    board_specs=[(200.,"200",HUD_CYAN),(150.,"150",HUD_CYAN),(100.,"100",HUD_AMBER),(50.,"50",HUD_RED)]
                for offset_m, label, col in board_specs:
                    if self.circuit_revision:
                        idx,p,nrm,_,_,_,_=self.sample_at_distance(float(self.cum_dist[i])-offset_m)
                    else:
                        idx=(i-int(offset_m/self.avg_step))%n; p=self.points[idx]; nrm=self.normals[idx]
                    lat_s = outside_side * (self.width * 0.5 + 2.4)
                    if self.circuit_revision and outside_side<0 and cd.excluded(self,float(self.cum_dist[idx]),-1): lat_s=abs(lat_s)
                    pos = p + nrm * lat_s
                    y_s = self.surface_height_at(idx, lat_s)
                    self.turn_signs.append((pos, y_s, self.tangents[idx], nrm, label, turn_dir, col))

                chevron_col = HUD_RED if abs_k > 0.0105 else HUD_AMBER
                for step_into_turn in (2, 7, 12):
                    c_idx = (i + step_into_turn) % n
                    if abs(self.curvatures[c_idx]) > 0.0055:
                        cp = self.points[c_idx]
                        cnrm = self.normals[c_idx]
                        lat_c = outside_side * (self.width * 0.5 + 2.2)
                        cpos = cp + cnrm * lat_c
                        y_c = self.surface_height_at(c_idx, lat_c)
                        self.turn_signs.append((cpos, y_c, self.tangents[c_idx], cnrm, "CHEVRON", turn_dir, chevron_col))

            elif abs_k < 0.0048:
                in_corner = False

        for d in range(30, 340, 45):
            idx = int(d / self.avg_step) % n
            p = self.points[idx]
            nrm = self.normals[idx]
            tang = self.tangents[idx]
            lat_g = self.width * 0.5 + 8.5
            y_g = self.surface_height_at(idx, lat_g)
            self.grandstands.append((p + nrm * lat_g, y_g, tang, nrm))

    def is_in_aero_zone(self, dist):
        d = dist % self.total_length
        for s, e in self.active_aero_zones:
            if s <= d <= e:
                return True
        return False

    def project_point(self, x, z, hint_idx=0):
        return project_polyline(self.points,self.segment_vectors,self.segment_lengths,
                                self.cum_dist,self.total_length,x,z,hint_idx)

    def get_corner_profile(self, idx, meters_ahead=140.0):
        n = len(self.points)
        steps = max(1, int(meters_ahead / self.avg_step))
        max_k = 0.0
        dist_to_peak = meters_ahead
        for s in range(1, steps + 1):
            k = abs(self.curvatures[(idx + s) % n])
            if k > max_k:
                max_k = k
                dist_to_peak = s * self.avg_step
        return max_k, dist_to_peak

    def get_pace_note(self, idx, meters_ahead=155.0):
        n = len(self.points)
        steps = max(1, int(meters_ahead / self.avg_step))
        max_abs_k = 0.0
        signed_k = 0.0
        dist_to_peak = 0.0
        peak_idx = idx

        for s in range(1, steps + 1):
            k = self.curvatures[(idx + s) % n]
            if self.circuit_revision and max_abs_k>=.0045 and abs(k)<.0035: break
            if abs(k) > max_abs_k:
                max_abs_k = abs(k)
                signed_k = k
                peak_idx = (idx+s)%n
                dist_to_peak = s * self.avg_step

        direction = "LEFT" if signed_k > 0 else "RIGHT"
        rec_kmh = int(self.brake_rec_mps[peak_idx]*3.6)

        if max_abs_k < 0.0045:
            return ("FLAT OUT — STRAIGHT", int(self.ideal_rec_kmh[(idx+steps)%n]), 0, 0)
        elif max_abs_k < 0.0085:
            return (f"FAST {direction}", rec_kmh, 1, int(dist_to_peak))
        elif max_abs_k < 0.0115:
            return (f"MEDIUM {direction}", rec_kmh, 2, int(dist_to_peak))
        else:
            return (f"SHARP {direction}!", rec_kmh, 3, int(dist_to_peak))


def build_f1_wireframe_geometry():
    chassis = [
        ((0.0, 0.22, 2.65), (-0.15, 0.32, 1.80)),
        ((0.0, 0.22, 2.65), (0.15, 0.32, 1.80)),
        ((-0.15, 0.32, 1.80), (0.15, 0.32, 1.80)),
        ((-0.15, 0.32, 1.80), (-0.25, 0.52, 0.72)),
        ((0.15, 0.32, 1.80), (0.25, 0.52, 0.72)),
        ((-0.25, 0.52, 0.72), (0.25, 0.52, 0.72)),
        ((-0.25, 0.52, 0.72), (-0.24, 0.54, -0.15)),
        ((0.25, 0.52, 0.72), (0.24, 0.54, -0.15)),
        ((-0.24, 0.54, -0.15), (0.24, 0.54, -0.15)),
        ((-0.80, 0.06, 0.42), (-0.80, 0.06, -1.70)),
        ((0.80, 0.06, 0.42), (0.80, 0.06, -1.70)),
        ((-0.80, 0.06, 0.42), (-0.25, 0.14, 0.72)),
        ((0.80, 0.06, 0.42), (0.25, 0.14, 0.72)),
        ((-0.80, 0.06, -1.70), (-0.30, 0.12, -2.08)),
        ((0.80, 0.06, -1.70), (0.30, 0.12, -2.08)),
        ((-0.25, 0.52, 0.72), (-0.72, 0.48, 0.22)),
        ((0.25, 0.52, 0.72), (0.72, 0.48, 0.22)),
        ((-0.72, 0.48, 0.22), (-0.58, 0.36, -1.40)),
        ((0.72, 0.48, 0.22), (0.58, 0.36, -1.40)),
        ((-0.58, 0.36, -1.40), (-0.21, 0.30, -2.08)),
        ((0.58, 0.36, -1.40), (0.21, 0.30, -2.08)),
        ((0.0, 0.95, -0.15), (0.0, 0.87, -1.10)),
        ((0.0, 0.87, -1.10), (0.0, 0.54, -2.02)),
        ((-0.15, 0.87, -0.15), (0.15, 0.87, -0.15)),
        ((-0.15, 0.87, -0.15), (0.0, 0.95, -0.15)),
        ((0.15, 0.87, -0.15), (0.0, 0.95, -0.15)),
        ((-0.15, 0.87, -0.15), (-0.21, 0.30, -2.08)),
        ((0.15, 0.87, -0.15), (0.21, 0.30, -2.08)),
        ((-0.21, 0.30, -2.08), (0.21, 0.30, -2.08)),
        ((0.0, 0.30, -2.08), (0.0, 0.76, -2.28)),
        ((-0.50, 0.76, -2.28), (0.50, 0.76, -2.28)),
        ((-0.50, 0.56, -2.14), (-0.50, 0.94, -2.38)),
        ((0.50, 0.56, -2.14), (0.50, 0.94, -2.38)),
        ((-0.50, 0.56, -2.14), (-0.50, 0.56, -2.38)),
        ((0.50, 0.56, -2.14), (0.50, 0.56, -2.38)),
        ((-0.50, 0.94, -2.38), (-0.50, 0.56, -2.38)),
        ((0.50, 0.94, -2.38), (0.50, 0.56, -2.38)),
        ((-0.19, 0.28, 1.50), (-0.78, 0.32, 1.50)),
        ((0.19, 0.28, 1.50), (0.78, 0.32, 1.50)),
        ((-0.21, 0.28, -1.60), (-0.78, 0.32, -1.60)),
        ((0.21, 0.28, -1.60), (0.78, 0.32, -1.60)),
    ]

    accent = [
        ((-0.88, 0.12, 2.48), (0.88, 0.12, 2.48)),
        ((-0.88, 0.12, 2.48), (-0.88, 0.27, 2.22)),
        ((0.88, 0.12, 2.48), (0.88, 0.27, 2.22)),
        ((-0.88, 0.27, 2.22), (-0.88, 0.12, 2.22)),
        ((0.88, 0.27, 2.22), (0.88, 0.12, 2.22)),
        ((0.0, 0.54, 0.70), (0.0, 0.72, 0.40)),
        ((0.0, 0.72, 0.40), (-0.23, 0.70, 0.04)),
        ((0.0, 0.72, 0.40), (0.23, 0.70, 0.04)),
        ((-0.23, 0.70, 0.04), (-0.23, 0.54, -0.05)),
        ((0.23, 0.70, 0.04), (0.23, 0.54, -0.05)),
    ]

    lod_edges = [
        ((0.0, 0.25, 2.60), (-0.85, 0.20, 0.20)),
        ((0.0, 0.25, 2.60), (0.85, 0.20, 0.20)),
        ((-0.85, 0.20, 0.20), (-0.55, 0.85, -2.30)),
        ((0.85, 0.20, 0.20), (0.55, 0.85, -2.30)),
        ((-0.55, 0.85, -2.30), (0.55, 0.85, -2.30)),
        ((-0.85, 0.20, 0.20), (0.85, 0.20, 0.20)),
    ]
    # Extra F1 detail edges: suspension wishbones, wing endplates & sidepod strakes
    extra_detail = [
        # Front upper & lower wishbone arms (left & right)
        ((-0.18, 0.24, 1.62), (-0.78, 0.30, 1.50)),
        ((-0.18, 0.16, 1.38), (-0.78, 0.24, 1.50)),
        ((0.18, 0.24, 1.62), (0.78, 0.30, 1.50)),
        ((0.18, 0.16, 1.38), (0.78, 0.24, 1.50)),
        # Rear wishbone arms (left & right)
        ((-0.20, 0.24, -1.48), (-0.78, 0.30, -1.60)),
        ((-0.20, 0.16, -1.72), (-0.78, 0.24, -1.60)),
        ((0.20, 0.24, -1.48), (0.78, 0.30, -1.60)),
        ((0.20, 0.16, -1.72), (0.78, 0.24, -1.60)),
        # Front wing vertical endplates
        ((-0.88, 0.12, 2.48), (-0.88, 0.32, 2.18)),
        ((0.88, 0.12, 2.48), (0.88, 0.32, 2.18)),
        # Sidepod intake & floor strakes
        ((-0.72, 0.48, 0.22), (-0.80, 0.26, 0.22)),
        ((0.72, 0.48, 0.22), (0.80, 0.26, 0.22)),
        ((-0.80, 0.16, -0.55), (-0.92, 0.14, -0.55)),
        ((0.80, 0.16, -0.55), (0.92, 0.14, -0.55)),
    ]
    return chassis, accent, lod_edges, extra_detail


SHARED_CHASSIS, SHARED_ACCENT, SHARED_LOD, SHARED_DETAIL = build_f1_wireframe_geometry()


class AICar:
    """Smooth spline-interpolated AI 2026 F1 opponent with RPM telemetry for Doppler audio."""

    def __init__(self, car_id, tag, primary_col, accent_col, skill_mult, track, start_dist, start_lat):
        self.car_id = car_id
        self.tag = tag
        self.primary_col = primary_col
        self.accent_col = accent_col
        self.skill_mult = skill_mult * random.uniform(0.975, 1.025)
        self._pace_skill=self.skill_mult; self._pace_profile=cd.ai_profile(track,self.skill_mult)

        self.track = track
        self.dist_along = start_dist % track.total_length
        self.prev_dist = self.dist_along
        self.lat_offset = start_lat
        self.target_lat = start_lat
        self.prev_lat = start_lat

        self.speed = 0.0
        self.rpm = 4800.0
        self.gear = 1
        self.shift_cooldown = 0.
        self.x_mode_active = False
        self.lap_count = 1
        self.finished = False
        self.lap_tracker = LapTracker(track.total_length, self.dist_along)
        self.best_lap_time = None
        self.current_lap_time = 0.0
        self.stun_timer = 0.0
        self.driver_style = STYLES[(car_id-1) % len(STYLES)]
        self.tactical_state = "LINE"
        self.pass_lane = None
        self.pass_timer = 0.0
        self.ers_energy = phys.ERS_CAPACITY
        self.strategy = None
        self.pit_route = False

        self.x = 0.0
        self.y = 0.0
        self.z = 0.0
        self.pitch = 0.0
        self.roll = 0.0
        self.heading = 0.0
        self.track_idx = 0
        self._sync_world_pose(dt=0.016)

    def _sync_world_pose(self, dt):
        idx, pos, nrm, spline_heading, elev_y, slope, bank = self.track.sample_at_distance(self.dist_along)
        self.track_idx = idx
        self.x = float(pos[0] + nrm[0] * self.lat_offset)
        self.y = float(elev_y + self.lat_offset * math.sin(bank))
        self.z = float(pos[1] + nrm[1] * self.lat_offset)
        self.pitch = float(slope)
        self.roll = float(bank)

        lat_rate = (self.lat_offset - self.prev_lat) / max(1e-4, dt)
        self.prev_lat = self.lat_offset
        slip_yaw = math.atan2(lat_rate, max(12.0, self.speed)) * 0.75
        self.heading = spline_heading + slip_yaw

    def update(self, dt, all_cars, player_car, player_dist, player_lat, race_started, race_laps, is_race_mode):
        if self.finished:
            return
        if not race_started:
            self.rpm = 5200.0 + (self.car_id % 4) * 450.0
            return

        if self.stun_timer > 0.0:
            self.stun_timer = max(0.0, self.stun_timer - dt)

        n = len(self.track.points)
        idx = self.track_idx

        st=self.strategy
        wet=getattr(self.track,"wetness",0.)
        factor=st.factor(wet) if st else 1.
        mass=phys.MASS+(st.fuel if st else 0.)
        rec_mps = float(self.track.ideal_rec_mps[idx])*math.sqrt(factor)
        in_corner_zone = abs(self.track.curvatures[idx]) > .0055 or abs(self.track.curvatures[(idx+4)%n]) > .0065
        if self._pace_skill!=self.skill_mult:
            self._pace_skill=self.skill_mult; self._pace_profile=cd.ai_profile(self.track,self.skill_mult)
        # Interpolate the target and anticipate its braking slope; the spline
        # does not grant extra lateral grip to a high-difficulty opponent.
        nxt=(idx+1)%n; span=float(self.track.segment_lengths[idx]); frac=phys.clamp(((self.dist_along-float(self.track.cum_dist[idx]))%self.track.total_length)/span,0.,1.)
        pace0=float(self._pace_profile[idx]); pace1=float(self._pace_profile[nxt]); scale=math.sqrt(factor)*(.65 if self.stun_timer>0 else 1.)
        target_speed=(pace0+(pace1-pace0)*frac)*scale
        unimpeded_target=target_speed
        feedforward=min(0.,(pace1-pace0)/span*self.speed*scale)
        self.x_mode_active = bool(self.track.is_in_aero_zone(self.dist_along) and not in_corner_zone and target_speed>55 and self.speed>45)
        traffic=[(a.dist_along,a.lat_offset,a.speed) for a in all_cars if a is not self and not a.finished]
        if not getattr(player_car,'race_inactive',False):
            traffic.append((player_dist,player_lat,max(0.,player_car.speed)))
        self.pass_timer=max(0.,self.pass_timer-dt)
        lane,target_speed,state=traffic_plan(self.dist_along,self.lat_offset,self.speed,
            float(self.track.ideal_lat_offsets[idx]),target_speed,self.track.width,self.track.total_length,
            traffic,in_corner_zone,self.driver_style,self.pass_lane if self.pass_timer>0 else None)
        if state=='PASS' and self.pass_timer<=0:
            self.pass_lane=lane; self.pass_timer=1.5
        if state!='PASS' and (in_corner_zone or state=='HOLD'):
            self.pass_timer=0.; self.pass_lane=None
        if st:
            d=self.dist_along; desired=wk.recommended(wet)
            if is_race_mode and self.lap_tracker.completed < race_laps-1 and not st.serviced:
                if st.wear>.68 or (desired!=st.compound and wk.speed_factor(desired,wet,0.)>factor+.13):
                    st.requested=True; st.next_compound=desired
            pit=self.track.pit
            if pit:
                pos=pit.signed(d)
                if not self.pit_route and st.requested and -500<=pos<=pl.ENTRY:
                    self.pit_route=True
                if self.pit_route and pos>pl.EXIT:
                    self.pit_route=False
                    if not st.serviced: st.requested=False
                    if self.track.pit_reservations.get(st.box) is self: self.track.pit_reservations.pop(st.box,None)
                if self.pit_route:
                    self.x_mode_active=False; state='PIT'
                    if pos<pl.ENTRY:
                        lane=-5.5
                        target_speed=min(target_speed,math.sqrt(pl.LIMIT**2+2*5.*(pl.ENTRY-pos)))
                    else:
                        lane=pit.fast_lat(d+4.)
                        target_speed=min(target_speed,pl.LIMIT-.3)
                        remaining=pit.remaining(d,st.box)
                        if st.requested and remaining>=-4 and remaining<=35:
                            reserved=self.track.reserve_pit(self,all_cars)
                            lane=pl.SERVICE if remaining<24 else pl.FAST
                            stop_remaining=remaining if reserved else remaining-11.
                            target_speed=min(target_speed,pl.target_speed(stop_remaining,4.5))
                            if reserved and st.tick_pit(dt,d,self.lat_offset,self.speed,0.,pit):
                                self.speed=0.; self.rpm=4200.; return
                        elif st.serviced and remaining>-8:
                            lane=pl.SERVICE if remaining> -3 else pl.FAST
                            if remaining<=-3 and any(abs(pit.signed(od)-pos)<8 and abs(ol-pl.FAST)<1.8 for od,ol,ov in traffic):
                                lane=pl.SERVICE; target_speed=0.
                        if 145<=pos<=181:
                            # Yield at the mouth of the merge if a main-route car is approaching.
                            # A 181 m hold point is still fully outside the racing surface.
                            busy=any(-35 < pit.signed(od)-200 < 28 and ol>-8.5 for od,ol,ov in traffic)
                            if busy: target_speed=min(target_speed,math.sqrt(2*4.5*max(0.,179-pos)))
                        # Do not cross another vehicle in the same lane; permit passing occupied boxes.
                        for other_d,other_lat,other_v in traffic:
                            gap=(other_d-d)%self.track.total_length
                            if 0<gap<30. and abs(other_lat-lane)<2.15 and abs(other_lat-self.lat_offset)<3.8:
                                target_speed=min(target_speed,max(0.,other_v+(gap-6.5)*.9))
                elif st.serviced or st.service_remaining>0:
                    st.tick_pit(dt,d,self.lat_offset,self.speed,0.,pit)
            else:
                if st.tick_pit(dt,d,self.lat_offset,self.speed,0.):
                    self.speed=0.; self.rpm=4200.; self.x_mode_active=False; return
                # Approach service lane from the start straight, and stop in the assigned box.
                if st.requested and (d<=wk.PIT_END or d>self.track.total_length-140):
                    lane=wk.PIT_LANE
                    remaining=(st.box-d) if d<=wk.PIT_END else self.track.total_length-d+st.box
                    if remaining>=-4:
                        target_speed=min(target_speed,wk.PIT_LIMIT,math.sqrt(max(0.,2*7.*(remaining-1.))))
                        if remaining<2.: target_speed=0.
                    else: st.requested=False
                    # Bound approach speed by actual same-lane traffic, including stationary pit cars.
                    for other_d,other_lat,other_v in traffic:
                        gap=(other_d-d)%self.track.total_length
                        if 0<gap<30. and abs(other_lat-wk.PIT_LANE)<2.5:
                            target_speed=min(target_speed,max(0.,other_v+(gap-6.)*.85))
                    state='PIT'
                elif wk.PIT_START-20 <= d <= wk.PIT_END+10:
                    lane=min(lane,3.2)
                if st.serviced and wk.in_strip(d,self.lat_offset): target_speed=min(target_speed,wk.PIT_LIMIT)
        self.tactical_state=state
        self.target_lat=lane
        self.lat_offset += phys.clamp((lane-self.lat_offset)*2.5,-3.6,3.6)*dt
        self.lat_offset=self.track.clamp_ai_lat(self,self.lat_offset)
        error=target_speed-self.speed
        self.shift_cooldown=max(0.,self.shift_cooldown-dt)
        if self.shift_cooldown<=0.:
            gear=phys.shift_gear(self.speed,self.gear,1. if error>0.5 else 0.)
            if gear!=self.gear: self.gear=gear; self.shift_cooldown=.18
        gear=self.gear
        self.rpm=phys.rpm_at(self.speed,gear)
        demand=phys.clamp(error*3.2+(feedforward if state=="LINE" and target_speed>=unimpeded_target-.1 else 0.),-19.,18.) if state!="PIT" else phys.clamp(error*2.0,-19.,18.)
        drag=phys.drag(self.speed,self.x_mode_active)
        grade=-phys.G*math.sin(self.pitch)
        base=phys.drive_force(gear,self.rpm)
        # Use stored energy on a straight when the target is attainable, not just when passing.
        reserve=phys.ERS_CAPACITY*(.10 if self.skill_mult>=.96 else .24)
        boost=phys.ers_request(self.ers_energy,self.speed,dt) if self.x_mode_active and error>2. and state in ('LINE','PASS') and self.ers_energy>reserve and not self.pit_route else 0.
        boost=min(boost*phys.rev_factor(self.rpm),max(0.,phys.launch_limit(self.speed)-base))
        base=min(base,phys.launch_limit(self.speed))
        requested=phys.clamp((demand-grade)*mass+drag,-16500.,base+boost)
        if st and st.fuel<=0.: requested=min(0.,requested); boost=0.
        lateral=-float(self.track.curvatures[idx])*self.speed**2+phys.G*math.sin(self.roll)
        ax,_,_=phys.combined_forces(requested/mass,lateral,phys.grip(self.speed,self.roll,self.x_mode_active)*factor)
        actual=ax*mass
        used_boost=max(0.,actual-base) if boost else 0.
        self.ers_power_kw=used_boost*self.speed/1000.
        self.ers_energy=phys.ers_step(self.ers_energy,self.speed,used_boost,max(0.,-actual),dt)
        self.speed=max(0.,self.speed+(ax+grade-drag/mass)*dt)
        if st:
            st.consume(dt,self.speed,max(0.,actual)/max(1.,base),abs(ax)/max(1.,phys.grip(self.speed)),wet)
            if st.fuel<=0. and self.speed<.5:
                self.lap_tracker.dnf=True; self.finished=True; self.speed=0.; return

        self.prev_dist = self.dist_along
        self.dist_along = (self.dist_along + self.speed * dt) % self.track.total_length
        if self.track.pit and self.pit_route and self.track.pit.active(self.dist_along):
            self.lat_offset=self.track.clamp_ai_lat(self,self.lat_offset)

        # Timing is performed after collision corrections by the session director.
        self._sync_world_pose(dt)

    @property
    def total_race_progress(self):
        return self.lap_tracker.progress


class FormulaCar:
    """Player 2026 F1 car physics with Toggleable Crash/Damage Model & Soft DOS Controls."""

    GEAR_RATIOS = phys.RATIOS
    REVERSE_RATIO = 3.20
    FINAL_DRIVE = phys.FINAL_DRIVE
    WHEEL_RADIUS = phys.WHEEL_RADIUS

    def __init__(self, start_pos, start_heading, start_y=0.0, start_pitch=0.0, start_roll=0.0):
        self.x = float(start_pos[0])
        self.y = float(start_y)
        self.z = float(start_pos[1])
        self.pitch = float(start_pitch)
        self.roll = float(start_roll)
        self.heading = float(start_heading)
        self.speed = 0.0
        self.lat_vel = 0.0
        self.spin_vel = 0.0       # Angular spin rate from impacts
        self.steer_angle = 0.0
        self.gear = 1
        self.rpm = 4200.0
        self.shift_cooldown = 0.0

        self.pedal_throttle = 0.0
        self.pedal_brake = 0.0
        self.steer_pos = 0.0

        self.x_mode_active = False
        self.ers_battery = 100.0
        self.ers_energy = phys.ERS_CAPACITY
        self.ers_power_kw = 0.0
        self.strategy = None
        self.grip_load = 0.0
        self.yaw_rate = 0.0
        self.override_active = False
        self.tire_slip = 0.0
        self.power_turn = False
        self.drive_limit = ""
        self.engine_power_kw = 0.
        self.effective_throttle = 0.
        self.effective_brake = 0.
        self.on_kerb = False
        self.off_track = False

        # Crash & Mechanical Damage State
        self.damage_pct = 0.0     # 0.0 = Pristine, 100.0 = Terminal Crash (DNF)
        self.crashed_out = False
        self.impact_flash = 0.0

        # Driving aids (F2..F7)
        self.assist_auto_gear = True
        self.assist_brake = True
        self.assist_auto_aero = True
        self.assist_tc_abs = True
        self.assist_pace_notes = True
        self.assist_racing_line = True
        self.crash_mode_enabled = True  # Toggleable in Setup Menu & via F7

        self.chassis_edges = SHARED_CHASSIS
        self.accent_edges = SHARED_ACCENT
        self.helmet_edges = []
        self.visor_edges = []
        self._build_driver_helmet()

    def _build_driver_helmet(self):
        cx, cy, cz = 0.0, 0.63, 0.14
        rx, ry, rz = 0.125, 0.135, 0.145
        n_seg = 8

        rings = []
        for lat_deg in (-35.0, 5.0, 45.0):
            phi = math.radians(lat_deg)
            ring_pts = []
            for i in range(n_seg):
                theta = (2.0 * math.pi * i) / n_seg
                px = cx + rx * math.cos(phi) * math.sin(theta)
                py = cy + ry * math.sin(phi)
                pz = cz + rz * math.cos(phi) * math.cos(theta)
                ring_pts.append((px, py, pz))
            rings.append(ring_pts)

        for r_idx, ring in enumerate(rings):
            for i in range(n_seg):
                nxt = (i + 1) % n_seg
                self.helmet_edges.append((ring[i], ring[nxt]))
                if r_idx < len(rings) - 1:
                    self.helmet_edges.append((ring[i], rings[r_idx + 1][i]))

        apex = (cx, cy + ry * 1.05, cz - 0.01)
        for i in range(0, n_seg, 2):
            self.helmet_edges.append((rings[-1][i], apex))

        self.helmet_edges.extend([
            ((-0.17, 0.48, 0.18), (-0.11, 0.55, 0.08)),
            ((0.17, 0.48, 0.18), (0.11, 0.55, 0.08)),
            ((-0.11, 0.55, 0.08), (0.11, 0.55, 0.08)),
        ])

        v_top_l = (-0.095, cy + 0.045, cz + 0.115)
        v_top_c = (0.0, cy + 0.048, cz + 0.142)
        v_top_r = (0.095, cy + 0.045, cz + 0.115)
        v_bot_l = (-0.095, cy - 0.005, cz + 0.115)
        v_bot_c = (0.0, cy - 0.008, cz + 0.142)
        v_bot_r = (0.095, cy - 0.005, cz + 0.115)

        self.visor_edges = [
            (v_top_l, v_top_c),
            (v_top_c, v_top_r),
            (v_bot_l, v_bot_c),
            (v_bot_c, v_bot_r),
            (v_top_l, v_bot_l),
            (v_top_r, v_bot_r),
        ]

    @lru_cache(maxsize=128)
    def get_wheel_edges(self, x_off, z_off, steer=0.0, n_seg=10):
        r = 0.335
        w = 0.175
        edges = []
        cos_s = math.cos(steer)
        sin_s = math.sin(steer)

        def rot_pt(lx, ly, lz):
            rx = lx * cos_s + lz * sin_s
            rz = -lx * sin_s + lz * cos_s
            return (x_off + rx, r + ly, z_off + rz)

        inner_ring = []
        outer_ring = []
        for sn,cs in ring(n_seg):
            ly = r * sn
            lz = r * cs
            inner_ring.append(rot_pt(-w, ly, lz))
            outer_ring.append(rot_pt(w, ly, lz))

        for i in range(n_seg):
            nxt = (i + 1) % n_seg
            edges.append((inner_ring[i], inner_ring[nxt]))
            edges.append((outer_ring[i], outer_ring[nxt]))
            if i % 2 == 0:
                edges.append((inner_ring[i], outer_ring[i]))
        # Wheel rim / hub cross-spokes for extra close-up detail
        hub_l = rot_pt(-w * 0.75, 0.0, 0.0)
        hub_r = rot_pt(w * 0.75, 0.0, 0.0)
        for k in range(0, n_seg, 2):
            edges.append((hub_l, outer_ring[k]))
            edges.append((hub_r, outer_ring[k]))
        return edges

    def get_active_aero_edges(self):
        ry = 0.83 if self.x_mode_active else 0.91
        rz = -2.36 if self.x_mode_active else -2.33
        fy = 0.16 if self.x_mode_active else 0.22
        fz = 2.34 if self.x_mode_active else 2.28
        return [
            ((-0.49, ry, rz), (0.49, ry, rz)),
            ((-0.49, ry + 0.02, rz - 0.04), (0.49, ry + 0.02, rz - 0.04)),
            ((-0.86, fy, fz), (-0.17, fy, fz)),
            ((0.17, fy, fz), (0.86, fy, fz)),
        ]

    def update(self, dt, throttle_in, brake_in, steer_in, using_analog,
               aero_toggle, override_in, shift_up, shift_down,
               track, track_idx, lat_offset, dist_along, race_started=True):
        self.power_turn = False
        self.drive_limit = ""
        self.engine_power_kw = 0.
        if self.shift_cooldown > 0.0:
            self.shift_cooldown -= dt
        if self.impact_flash > 0.0:
            self.impact_flash = max(0.0, self.impact_flash - dt)

        # If terminally crashed in Crash Mode, coast to a halt
        if self.crashed_out:
            self.speed *= max(0.0, 1.0 - 2.2 * dt)
            self.lat_vel *= max(0.0, 1.0 - 3.5 * dt)
            self.spin_vel *= max(0.0, 1.0 - 3.0 * dt)
            self.heading += self.spin_vel * dt
            self.rpm = max(0.0, self.rpm - 4500.0 * dt)
            self.x_mode_active = False
            self.override_active = False
            self.ers_power_kw = 0.
            self.grip_load = 0.
            self.x += (math.sin(self.heading) * self.speed + math.cos(self.heading) * self.lat_vel) * dt
            self.z += (math.cos(self.heading) * self.speed - math.sin(self.heading) * self.lat_vel) * dt
            return

        if using_analog:
            self.pedal_throttle += (throttle_in - self.pedal_throttle) * min(1.0, 22.0 * dt)
            self.pedal_brake += (brake_in - self.pedal_brake) * min(1.0, 22.0 * dt)
            self.steer_pos += (steer_in - self.steer_pos) * min(1.0, 26.0 * dt)
            curved_steer = self.steer_pos
        else:
            self.pedal_throttle, self.pedal_brake = digital_pedals(
                self.pedal_throttle, self.pedal_brake, throttle_in, brake_in, dt)
            self.steer_pos, curved_steer = digital_steering(
                self.speed, self.steer_pos, steer_in, dt)

        if not race_started:
            self.speed = 0.0
            self.lat_vel = 0.0
            self.spin_vel = 0.0
            self.gear = 1
            target_rpm = 4500.0 + self.pedal_throttle * 7500.0
            self.rpm += (target_rpm - self.rpm) * min(1.0, 12.0 * dt)
            self.x_mode_active = False
            self.override_active = False
            self.ers_power_kw = 0.
            self.grip_load = 0.
            self.yaw_rate = 0.
            return

        # Low-speed recovery is a deliberate approximation, not normal driving physics.
        st=self.strategy
        if power_turn_allowed(self.speed,throttle_in,brake_in,steer_in,self.lat_vel) and not (st and (st.fuel<=0 or ((track.pit or st.requested or st.serviced) and track.pit_contains(dist_along,lat_offset)))):
            self.power_turn=True; self.drive_limit="POWER TURN"; self.gear=1
            self.speed,self.yaw_rate,self.heading,dx,dz=power_turn_step(self.speed,self.yaw_rate,self.heading,steer_in,dt)
            self.lat_vel*=max(0.,1.-9.*dt); self.spin_vel=0.
            self.x+=dx; self.z+=dz; self.steer_angle=steer_in*.36
            self.rpm+=(11800.-self.rpm)*min(1.,10.*dt)
            self.tire_slip+=(1.-self.tire_slip)*min(1.,12.*dt)
            self.x_mode_active=self.override_active=False; self.ers_power_kw=0.
            self.grip_load=1.; self.effective_throttle=throttle_in; self.effective_brake=brake_in
            if st: st.consume(dt,self.speed,throttle_in,1.5,getattr(track,'wetness',0.))
            return

        in_aero_zone = track.is_in_aero_zone(dist_along)

        if self.speed > 12.0:
            if self.assist_auto_aero:
                self.x_mode_active = bool(in_aero_zone and self.pedal_throttle > 0.65 and self.pedal_brake < 0.08)
            else:
                if aero_toggle and in_aero_zone:
                    self.x_mode_active = not self.x_mode_active
                if not in_aero_zone or self.pedal_brake > 0.15:
                    self.x_mode_active = False
        else:
            self.x_mode_active = False

        self.override_active = False
        self.ers_power_kw = 0.0

        # Smooth Progressive DOS F1GP Corner Brake Assist [F3]
        effective_brake = self.pedal_brake
        effective_throttle = self.pedal_throttle
        st=self.strategy; wet=getattr(track,'wetness',0.)
        factor=st.factor(wet) if st else 1.
        mass=phys.MASS+(st.fuel if st else 0.)
        if st and track.pit_contains(dist_along,lat_offset) and (track.pit or st.requested or st.serviced):
            self.x_mode_active=False; override_in=False
            if self.speed>wk.PIT_LIMIT-.5: effective_throttle=0.; self.drive_limit="PIT LIMITER"
            if self.speed>wk.PIT_LIMIT: effective_brake=max(effective_brake,min(1.,(self.speed-wk.PIT_LIMIT)/5.))
        if self.assist_brake and self.speed > 16.0:
            target_speed = float(getattr(track,"brake_rec_mps",track.ideal_rec_mps)[track_idx])*math.sqrt(factor)
            excess_v = self.speed-target_speed
            if excess_v > 0.5:
                self.drive_limit="BRAKE ASSIST"
                effective_throttle=min(effective_throttle,max(0.,1.-excess_v/7.))
                effective_brake=max(effective_brake,min(.86,excess_v/10.))
                self.x_mode_active=False

        self.effective_throttle=effective_throttle; self.effective_brake=effective_brake
        # Reverse Gear (gear == -1)
        reversing = False
        if self.gear == -1:
            if throttle_in > 0.1 and abs(self.speed)<0.35:
                self.speed=0.
                self.gear = 1
                self.shift_cooldown = 0.15
            elif brake_in > 0.05:
                reversing = True
        else:
            if self.speed <= 0.35 and brake_in > 0.1 and throttle_in < 0.05:
                self.gear = -1
                reversing = True

        if not self.assist_auto_gear and self.gear >= 1:
            if shift_up and self.gear < 8 and self.shift_cooldown <= 0.0:
                self.gear += 1
                self.shift_cooldown = 0.15
            elif shift_down and self.shift_cooldown <= 0.0:
                if self.gear > 1:
                    self.gear -= 1
                    self.shift_cooldown = 0.15
                elif self.gear == 1 and abs(self.speed) < 1.0:
                    self.gear = -1
                    self.shift_cooldown = 0.15

        if self.assist_auto_gear and self.gear>=1 and self.shift_cooldown<=0.:
            gear=phys.shift_gear(self.speed,self.gear,effective_throttle)
            if gear!=self.gear:
                self.gear=gear; self.shift_cooldown=.18
        # Compute RPM AFTER selecting the gear. Display and force agree this step.
        if self.gear==-1:
            self.rpm=phys.clamp(abs(self.speed)/self.WHEEL_RADIUS*self.REVERSE_RATIO*self.FINAL_DRIVE*60/(2*math.pi),phys.IDLE_RPM,phys.REDLINE)
        else:
            self.rpm=phys.rpm_at(self.speed,self.gear)

        half_w = track.width*.5
        self.on_kerb = half_w-.4 <= abs(lat_offset) <= half_w+1.1
        self.off_track = abs(lat_offset)>half_w+1.1
        if track.pit and track.pit.contains(dist_along,lat_offset): self.on_kerb=self.off_track=False
        surface=(track.safety.surface(track_idx,lat_offset) if getattr(track,'safety',None) else 'runoff') if self.off_track else 'kerb' if self.on_kerb else 'asphalt'
        dmg=phys.clamp(self.damage_pct/100.,0.,1.) if self.crash_mode_enabled else 0.
        v=abs(self.speed)
        speed_factor=1./(1.+(v/38.)**1.45)
        self.steer_angle=curved_steer*(.048+.31*speed_factor)
        if effective_brake>.1: self.x_mode_active=False
        limit=phys.grip(v,self.roll,self.x_mode_active,dmg,surface)*factor
        gravity_lat=-phys.G*math.sin(self.roll)
        desired_yaw=self.speed/phys.WHEELBASE*math.tan(self.steer_angle)
        desired_lat=self.speed*desired_yaw
        tire_lat=desired_lat-gravity_lat
        if v<1.: tire_lat*=v
        boost=0.
        if self.gear==-1:
            force=-effective_brake*6200. if effective_throttle<.1 and self.speed>-22. else 0.
            force+=effective_throttle*13000. if self.speed<-.05 else 0.
        else:
            base=effective_throttle*(1.-effective_brake)*phys.drive_force(self.gear,self.rpm)
            if override_in and effective_throttle>.2 and effective_brake<.08 and self.rpm<phys.REDLINE:
                boost=phys.ers_request(self.ers_energy,self.speed,dt)
            if not self.drive_limit and effective_throttle>.5 and self.rpm>=phys.REDLINE-500.: self.drive_limit="REV LIMIT"
            if not self.drive_limit and effective_throttle>.5 and base+boost>phys.launch_limit(v): self.drive_limit="LAUNCH LIMIT"
            boost=min(boost*phys.rev_factor(self.rpm),max(0.,phys.launch_limit(v)-base))
            base=min(base,phys.launch_limit(v))
            force=base+boost-effective_brake*16500.
        if st and st.fuel<=0.: force=min(0.,force) if self.gear>0 else max(0.,force); boost=0.
        # A held digital brake should not be starved by full-lock steering.
        # Analog controls, automatic-only braking and reverse retain the old law.
        if not using_analog and brake_in>.05 and self.gear>0 and self.speed>0.:
            ax,ay,load=phys.keyboard_braking_forces(force/mass,tire_lat,limit,self.pedal_brake)
        else:
            ax,ay,load=phys.combined_forces(force/mass,tire_lat,limit)
        if not self.assist_tc_abs and load>1.:
            penalty=max(.73,1.-.18*(load-1.)); ax*=penalty; ay*=penalty
        self.grip_load=load
        if not self.drive_limit and load>1.: self.drive_limit="GRIP LIMIT"
        if st and st.fuel<=0.: self.drive_limit="NO FUEL"
        self.effective_throttle=effective_throttle; self.effective_brake=effective_brake
        slip_target=phys.clamp((load-.85)*1.5,0.,1.)
        self.tire_slip+=(slip_target-self.tire_slip)*min(1.,10.*dt)
        applied_boost=boost*min(1.,abs(ax*mass)/max(1.,abs(force))) if boost else 0.
        if self.gear>0 and force>0:
            self.engine_power_kw=max(0.,ax*mass-applied_boost)*max(0.,self.speed)/1000.
        self.ers_energy=phys.ers_step(self.ers_energy,self.speed,applied_boost,
            max(0.,-ax*mass) if self.gear>0 and effective_brake>.1 else 0.,dt)
        self.ers_battery=100.*self.ers_energy/phys.ERS_CAPACITY
        self.ers_power_kw=applied_boost*max(0.,self.speed)/1000.
        self.override_active=self.ers_power_kw>0.1
        drag=phys.drag(v,self.x_mode_active,dmg,surface)/mass
        grade=-phys.G*math.sin(self.pitch)
        accel=ax+grade-(math.copysign(drag,self.speed) if v>.01 else 0.)
        old_speed=self.speed
        self.speed+=accel*dt
        self.speed=phys.clamp(self.speed,-22.,0.) if self.gear==-1 else max(0.,self.speed)
        target_yaw=(ay+gravity_lat)/old_speed if abs(old_speed)>2. else desired_yaw
        target_yaw=phys.clamp(target_yaw,-2.5,2.5)
        self.yaw_rate+=(target_yaw-self.yaw_rate)*min(1.,(14. if self.assist_tc_abs else 9.)*dt)
        drift=-(desired_lat-(ay+gravity_lat))*.20 if v>3. else 0.
        self.lat_vel+=(phys.clamp(drift,-5.,5.)-self.lat_vel)*min(1.,5.*dt)
        self.spin_vel*=max(0.,1.-6.5*dt)
        self.heading+=(self.yaw_rate+self.spin_vel)*dt

        fwd_x = math.sin(self.heading)
        fwd_z = math.cos(self.heading)
        right_x = math.cos(self.heading)
        right_z = -math.sin(self.heading)

        self.x += (fwd_x * self.speed + right_x * self.lat_vel) * dt
        self.z += (fwd_z * self.speed + right_z * self.lat_vel) * dt
        if st: st.consume(dt,self.speed,effective_throttle,load,wet)


class WireGPGame:
    SESSION_MODES = ["PRACTICE", "QUALIFYING", "GRAND PRIX RACE", "CHAMPIONSHIP (7 GP)", "SPECTATOR GP"]
    CAMERA_NAMES = ["CHASE CAM", "HALO CAM", "FORMULA COCKPIT", "TRACKSIDE TV"]
    LAP_OPTIONS = [3, 5, 10, 20]

    def __init__(self):
        if pygame is None:
            raise RuntimeError("Pygame is required to play: pip install -r requirements.txt")
        pygame.init()
        self.profile = ProfileSaveManager()
        saved_cfg = self.profile.data["settings"]

        self.res_idx = int(saved_cfg.get("res_idx", 1)) % len(RESOLUTIONS)
        self.width, self.height = RESOLUTIONS[self.res_idx]
        self.fullscreen = False
        self.livery_idx = saved_cfg["livery_idx"]
        self.compact_hud = saved_cfg["compact_hud"]
        self.keyboard_wasd = saved_cfg["keyboard_wasd"]
        self.pit_assist = saved_cfg["pit_assist"]
        self.dynamic_fov = saved_cfg["dynamic_fov"]
        self.archive_session = saved_cfg["archive_session"]
        self.about_open = False
        self.home_open = True; self.home_cursor = 0; self.archive_open = False; self.archive_view = None
        self.archive_index = 0; self.archive_files = []
        self.screen = pygame.display.set_mode((self.width, self.height))
        pygame.display.set_caption(f"WIRE GP v{VERSION} — Retro Formula-style Racing")
        try: pygame.display.set_icon(pygame.image.load(str(Path(__file__).resolve().parent/'assets'/'wire_gp.png')))
        except (OSError,pygame.error): pass

        self.clock = pygame.time.Clock()
        self.font_xs = pygame.font.SysFont("monospace", 13, bold=True)
        self.font_sm = pygame.font.SysFont("monospace", 15, bold=True)
        self.font_md = pygame.font.SysFont("monospace", 20, bold=True)
        self.font_lg = pygame.font.SysFont("monospace", 32, bold=True)

        self.wheel_mgr = WheelInputManager(saved_cfg.get("controller"))
        self.audio = EngineAudio()

        # Weekend Setup Menu Configuration
        self.in_setup_menu = True
        self.menu_cursor = 0
        self.weekend_mode=saved_cfg.get("weekend_mode","CLASSIC")
        self.compound=saved_cfg.get("compound","MEDIUM")
        self.session_mode_idx = 2
        self.circuit_idx = 0
        self.ai_count = int(saved_cfg.get("ai_count", 9))
        self.ai_level_idx = int(saved_cfg.get("ai_level_idx", AI_DEFAULT)) % len(AI_LEVELS)
        self.race_laps_idx = int(saved_cfg.get("race_laps_idx", 1)) % len(self.LAP_OPTIONS)
        self.crash_mode_enabled = bool(saved_cfg.get("crash_mode_enabled", True))
        self.earned_grid_pos = None
        self.qualified_key = None
        self.reset_confirm_timer = 0.0
        self.status_flash_msg = ""
        self.status_flash_timer = 0.0
        self.new_record_banner_timer = 0.0

        self.track = Track(CIRCUIT_CATALOG[self.circuit_idx])
        self.car = FormulaCar(self.track.points[2], math.atan2(self.track.tangents[2, 0], self.track.tangents[2, 1]))
        self.car.assist_auto_gear = bool(saved_cfg.get("assist_auto_gear", True))
        self.car.assist_brake = bool(saved_cfg.get("assist_brake", True))
        self.car.assist_auto_aero = bool(saved_cfg.get("assist_auto_aero", True))
        self.car.assist_tc_abs = bool(saved_cfg.get("assist_tc_abs", True))
        self.car.assist_pace_notes = bool(saved_cfg.get("assist_pace_notes", True))
        self.car.assist_racing_line = bool(saved_cfg.get("assist_racing_line", True))
        self.car.crash_mode_enabled = self.crash_mode_enabled
        self.ai_cars = []
        self.particles = []

        self.cam_yaw_smooth = self.car.heading
        self.cam_x_smooth = self.car.x - math.sin(self.car.heading) * 8.5
        self.cam_y_smooth = self.car.y + 2.45
        self.cam_z_smooth = self.car.z - math.cos(self.car.heading) * 8.5
        self.cam_pitch_smooth = 0.10

        self.RENDER_MODES = ["WIREFRAME", "GP1 SOLID"]
        saved_rm = saved_cfg.get("render_mode", "WIREFRAME")
        self.render_mode_idx = self.RENDER_MODES.index(saved_rm) if saved_rm in self.RENDER_MODES else 0
        self.camera_mode = int(saved_cfg.get("camera_mode", 0)) % 4
        self.pause_mode = 0
        self.scenery_detail = bool(saved_cfg.get("scenery_detail", True))
        self.muted = saved_cfg.get("muted",False)
        self.show_fps = saved_cfg.get("show_fps",True)
        self.quality_idx=saved_cfg.get("quality_idx",1); self.perf_overlay=saved_cfg.get("perf_overlay",False)
        self.render_scale_idx=saved_cfg.get("render_scale_idx",0)
        self.adaptive_quality=saved_cfg.get("adaptive_quality",False); self._adaptive=AdaptiveQuality()
        self.home_panel = None; self.settings_cursor = 0; self.help_page = 0
        self.garage_angle = .55; self.garage_spin = True; self.garage_aero = False; self.garage_saved = self.livery_idx

        self.start_timer = 0.0
        self.red_lights_lit = 0
        self.race_started = False
        self.go_banner_timer = 0.0
        self.session_finished = False
        self.final_standings = []
        self.result_page = 0

        self.track_idx = 2
        self.lat_offset = 0.0
        self.dist_along = self.track.cum_dist[2]
        self.prev_dist = self.dist_along
        self.lap_count = 1
        self.current_lap_time = 0.0
        self.last_lap_time = None
        self.best_lap_time = None
        self.total_session_time = 0.0
        self.lap_tracker = LapTracker(self.track.total_length, self.dist_along)
        self.fixed_clock = FixedClock()
        self.player_terminal_since = None
        self.checkered_at = None
        self._reset_presentation()

    def _audio_rivals(self,listener):
        fx,fz=math.sin(listener.heading),math.cos(listener.heading); result=[]
        for a in self.ai_cars:
            if a is listener or a.finished: continue
            dx,dz=a.x-listener.x,a.z-listener.z; d=math.hypot(dx,dz)
            if not .01<d<85.: continue
            rvx=fx*listener.speed-math.sin(a.heading)*a.speed
            rvz=fz*listener.speed-math.cos(a.heading)*a.speed
            closing=(rvx*dx+rvz*dz)/d; pan=max(-1.,min(1.,(dx*fz-dz*fx)/max(4.,d)))
            result.append((a.car_id,d,closing,pan,a.rpm))
        return sorted(result,key=lambda v:v[1])[:3]

    def _scene_audio(self,paused=False):
        if not hasattr(self.audio,'update'): return # headless adapter
        external=self.camera_mode==3 or self.session_mode_idx==4
        c=self.car
        if external and hasattr(self,'_last_render_camera'):
            cars=self.ai_cars if self.session_mode_idx==4 else [c,*self.ai_cars]
            rivals=camera_sources(cars,self._last_render_camera)
        else: rivals=self._audio_rivals(c)
        self.audio.update(max(1000.,min(15000.,getattr(c,'rpm',4200.))),max(0.,min(1.,getattr(c,'pedal_throttle',0.))),
            bool(getattr(c,'override_active',False)) if not self.replay_active else getattr(c,'ers_power_kw',0.)>0,
            0. if self.replay_active else c.tire_slip,False if self.replay_active else c.on_kerb,
            rivals,self.muted or paused,getattr(c,'gear',1),speed=c.speed,wetness=self.track.wetness,external=external)
        focus=self._tv_target() if external else c
        st=getattr(focus,'strategy',None)
        phase=(id(focus),st.stops,int(max(0.,2.5-st.service_remaining)*1.6)) if self.track.pit and st and 0<st.service_remaining<=2.5 else None
        if not paused and not self.muted and phase is not None and phase!=getattr(self,'_pit_audio_phase',None) and hasattr(self.audio,'play_pit_sfx'):
            self.audio.play_pit_sfx(False)
        if (paused or self.muted) and getattr(self,"_pit_audio_phase",None) is not None and getattr(self.audio,"sfx_channel",None): self.audio.sfx_channel.stop()
        self._pit_audio_phase=phase if not paused and not self.muted else None

    def _reset_presentation(self):
        if hasattr(self,"recorder"): self.recorder.close_archive()
        self.recorder=Recorder(); self.lap_log=LapLog(); self._adaptive=AdaptiveQuality()
        self.replay_active=False; self.replay_paused=False; self.replay_time=0.
        self.telemetry_open=False; self.ghost_enabled=True; self.tv_focus=0
        self.tv_director=False; self.tv_style=0; self.director_focus=None; self.director_next=-1.
        self.presentation_msg=''; self.presentation_timer=0.

    def _tv_target(self):
        if not self.ai_cars: return self.car
        if getattr(self,'tv_director',False):
            cars=self.ai_cars if self.session_mode_idx==4 else [self.car,*self.ai_cars]
            now=self.total_session_time
            if now>=getattr(self,'director_next',-1.) or now<getattr(self,'director_next',0.)-5. or getattr(self,'director_focus',None) not in cars:
                self.director_focus=interesting_target(cars,getattr(self,'director_focus',None)); self.director_next=now+4.
                self.tv_style=(int(now//4)%3)
            return self.director_focus or self.car
        focus=getattr(self,'tv_focus',0)
        if focus: return self.ai_cars[(focus-1)%len(self.ai_cars)]
        if self.session_mode_idx!=4: return self.car
        if getattr(self,'replay_active',False):
            return next((a for a in self.ai_cars if not a.finished),self.ai_cars[0])
        return max(self.ai_cars,key=lambda a:(not a.finished,a.lap_tracker.progress))

    def _draw_tv_label(self):
        a=self._tv_target(); tag='YOU' if a is self.car else a.tag
        shot=('TRACKSIDE','HIGH','KERBSIDE')[getattr(self,'tv_style',0)%3]; auto=' AUTO' if getattr(self,'tv_director',False) else ''
        st=getattr(a,'strategy',None)
        service=self.track.pit and st and st.service_remaining>0
        text=self.font_xs.render(f'TV PIT{auto} | {tag} | {st.next_compound} {st.service_remaining:.1f}s' if service else f'TV {shot}{auto} | {tag} | {int(abs(a.speed)*3.6)} km/h',True,HUD_AMBER)
        self.screen.blit(text,(self.width//2-text.get_width()//2,10))

    def _render_spectator_hud(self):
        a=self._tv_target(); standings=self.compute_live_standings()
        count=3 if getattr(self,'compact_hud',True) else 5
        pygame.draw.rect(self.screen,(9,18,27),(8,8,150,24+16*min(count,len(standings))))
        self.screen.blit(self.font_xs.render('SPECTATOR GP',True,HUD_CYAN),(15,13))
        for i,e in enumerate(standings[:count]):
            self.screen.blit(self.font_xs.render(f'P{i+1:02d} {e["tag"]} L{e["laps_completed"]}',True,e['color']),(15,31+16*i))
        self._draw_tv_label()
        pos=next((i+1 for i,e in enumerate(standings) if e['tag']==a.tag),0)
        t=self.font_sm.render(f'{a.tag}  P{pos}/{len(standings)}  {int(a.speed*3.6)} km/h | LAP {a.lap_count}',True,HUD_GREEN)
        pygame.draw.rect(self.screen,(9,18,27),(8,self.height-32,t.get_width()+14,26)); self.screen.blit(t,(15,self.height-28))

    def _toggle_replay(self):
        if self.replay_active:
            self._scene_audio(True); self.replay_active=False; self.fixed_clock.reset(); return
        if len(self.recorder.frames)<2:
            self.presentation_msg='REPLAY: not enough recorded driving yet'; self.presentation_timer=3.; return
        lo,hi=self.recorder.bounds(); self.replay_time=max(lo,hi-15.)
        self._scene_audio(True); self.replay_active=True; self.replay_paused=False; self.telemetry_open=False; self.fixed_clock.reset()

    def _render_replay(self,dt):
        lo,hi=self.recorder.bounds()
        self.replay_time=max(lo,min(hi,self.replay_time+(0. if self.replay_paused else dt)))
        if self.replay_time>=hi: self.replay_paused=True
        frame=self.recorder.sample(self.replay_time)
        if frame is None: return
        with replay_view(self,frame):
            self.render_world()
            if self.camera_mode==3 or self.session_mode_idx==4: self._draw_tv_label()
            self._scene_audio(self.replay_paused)
        self._perf_sim=0.; self._perf_frame=dt*1000
        self._render_performance()
        y=self.height-58; pygame.draw.rect(self.screen,(8,15,24),(12,y,self.width-24,50))
        title=self.font_sm.render(f'REPLAY  {self.replay_time:.1f}s / {hi:.1f}s  '+('PAUSED' if self.replay_paused else 'PLAY'),True,HUD_AMBER)
        self.screen.blit(title,(24,y+5)); pygame.draw.rect(self.screen,(39,58,70),(24,y+23,self.width-48,4))
        pygame.draw.rect(self.screen,HUD_CYAN,(24,y+23,int((self.width-48)*(self.replay_time-lo)/max(.001,hi-lo)),4))
        text=self.font_xs.render('[LEFT/RIGHT] +/-5s  [SPACE] PLAY/PAUSE  [C] CAMERA  [TAB] FOCUS  '+('[ESC] LIBRARY' if getattr(self,'archived_playback',False) else '[L/ESC] LIVE'),True,HUD_DIM)
        self.screen.blit(text,(24,y+31))

    def _render_telemetry(self):
        self.screen.fill(BG_COLOR)
        def label(s,x,y,col=HUD_CYAN,font=None): self.screen.blit((font or self.font_sm).render(s,True,col),(x,y))
        label('LAP TELEMETRY / '+self.track.circuit_def['id'],20,20,HUD_CYAN,self.font_md)
        log=self.lap_log; last,best=log.last,log.best
        if not last:
            label('Complete a valid flying lap to record telemetry.',20,85,HUD_AMBER)
        else:
            label(f'LAST {log.last_time:.3f}s  |  BEST {log.best_time:.3f}s  |  DELTA {log.last_time-log.best_time:+.3f}s',20,60,HUD_GREEN)
            label('Last: cyan   Best: amber   Brake: red  |  distance along circuit',20,83,HUD_DIM,self.font_xs)
            x0,x1=65,self.width-26; panel=(self.height-170)//3
            for j,(name,field,maxv) in enumerate((('SPEED km/h','speed',360),('THROTTLE / BRAKE %','throttle',1),('ERS kW','ers_kw',350))):
                y0=113+j*panel; h=panel-32; label(name,20,y0,HUD_DIM,self.font_xs); top=y0+18
                pygame.draw.rect(self.screen,(10,23,33),(x0,top,x1-x0,h)); pygame.draw.rect(self.screen,(52,75,89),(x0,top,x1-x0,h),1)
                for f in (.25,.5,.75): pygame.draw.line(self.screen,(31,50,62),(x0,top+int(h*f)),(x1,top+int(h*f)),1)
                series=[(best,field,HUD_AMBER),(last,field,HUD_CYAN)]
                if field=='throttle': series.append((last,'brake',HUD_RED))
                for samples,attr,col in series:
                    points=[(x0+int((x1-x0)*max(0.,min(1.,s.distance/self.track.total_length))),top+h-int(h*max(0.,min(1.,getattr(s,attr)/maxv)))) for s in samples]
                    for a,b in zip(points,points[1:]):
                        if abs(b[0]-a[0])<(x1-x0)*.2: pygame.draw.line(self.screen,col,a,b,1)
                label(str(maxv if maxv!=1 else 100),20,top,HUD_DIM,self.font_xs)
                label('0',40,top+h-12,HUD_DIM,self.font_xs)
        label('[K] Export last valid lap CSV  |  [Y/ESC] Return  |  [G] Ghost in driving view',20,self.height-28,HUD_DIM,self.font_xs)

    def _export_telemetry(self):
        try:
            stamp=datetime.now().strftime('%Y%m%d-%H%M%S-%f')
            path=self.lap_log.export(Path.home()/'.wire_gp_exports'/f'{self.track.circuit_def["id"]}-{stamp}.csv')
            self.presentation_msg=f'CSV SAVED: {path.name}'
        except (OSError,ValueError) as exc: self.presentation_msg=f'CSV: {exc}'
        self.presentation_timer=4.

    def _presentation_notice(self,dt):
        if self.recorder.archive_error:
            self.presentation_msg="ARCHIVE ERROR: "+self.recorder.archive_error; self.presentation_timer=4.; self.recorder.archive_error=None
        if self.presentation_timer>0:
            self.presentation_timer=max(0.,self.presentation_timer-dt)
            txt=self.font_xs.render(self.presentation_msg,True,HUD_AMBER)
            x=max(8,self.width//2-txt.get_width()//2)
            y=self.height-18 if self.in_setup_menu or self.telemetry_open or self.replay_active else 82
            pygame.draw.rect(self.screen,(9,18,27),(x-4,y-2,min(self.width-x,txt.get_width()+8),txt.get_height()+4))
            self.screen.blit(txt,(x,y))

    def _render_speed_effects(self,cam_params,wet):
        tick=int(self.total_session_time*24)
        for c in [*self.ai_cars,*([] if self.session_mode_idx==4 else [self.car])]:
            if getattr(c,'finished',False) or (abs(c.speed)<20 and not (c is self.car and getattr(c,'power_turn',False) and not self.replay_active)): continue
            if math.hypot(c.x-cam_params[0],c.z-cam_params[2])>90: continue
            if wet>.22:
                for i in range(5):
                    z=-2.-((tick+i*7)%17)*.35; x=(-1 if i%2 else 1)*(.8+.06*i); y=.12+((tick+i*3)%7)*.09
                    a=self._transform_local_3d(c.x,c.y,c.z,c.heading,c.pitch,c.roll,(x,y,z))
                    b=self._transform_local_3d(c.x,c.y,c.z,c.heading,c.pitch,c.roll,(x*1.25,y+.13,z-1.2))
                    self.draw_3d_line(a,b,(125,157,173),cam_params,1)
            # Short procedural dry-slip streaks, not persistent skid marks or particles.
            if c is self.car and wet<.22 and not self.replay_active and c.tire_slip>.35:
                for i in range(4):
                    x=(-1 if i%2 else 1)*(.78+.08*i); z=-2.-((tick+i*5)%9)*.28
                    a=self._transform_local_3d(c.x,c.y,c.z,c.heading,c.pitch,c.roll,(x,.13,z))
                    b=self._transform_local_3d(c.x,c.y,c.z,c.heading,c.pitch,c.roll,(x*1.12,.38,z-.7))
                    self.draw_3d_line(a,b,(156,164,169),cam_params,1)
            if c is self.car and c.on_kerb and abs(c.speed)>45 and tick%3==0 and not self.replay_active:
                for i in range(3):
                    a=self._transform_local_3d(c.x,c.y,c.z,c.heading,c.pitch,c.roll,((i-1)*.35,.08,-1.9))
                    b=self._transform_local_3d(c.x,c.y,c.z,c.heading,c.pitch,c.roll,((i-1)*.5,.15,-3.3-i*.3))
                    self.draw_3d_line(a,b,(255,176,75),cam_params,1)

    def _apply_display(self):
        # SDL SCALED presents the logical surface at desktop size without stretching its aspect.
        flags = (pygame.FULLSCREEN | pygame.SCALED) if getattr(self,'fullscreen',False) else 0
        size = RESOLUTIONS[self.res_idx]
        old_size = (self.width, self.height)
        try:
            screen = pygame.display.set_mode(size, flags)
        except pygame.error:
            self.fullscreen = False
            try:
                screen = pygame.display.set_mode(size)
            except pygame.error:
                # Restore the previous working logical resolution instead of persisting a bad mode.
                screen = pygame.display.set_mode(old_size)
                if old_size in RESOLUTIONS: self.res_idx = RESOLUTIONS.index(old_size)
            self.presentation_msg = 'DISPLAY: restored windowed mode'
            self.presentation_timer = 4.
        self.screen = screen
        self.width, self.height = screen.get_size()

    def cycle_resolution(self):
        self.res_idx = (self.res_idx + 1) % len(RESOLUTIONS)
        self._apply_display()

    def _quality(self):
        # Studio always preserves the full car, irrespective of racing quality.
        if getattr(self,"_studio_offset",(0,0))!=(0,0): return 3
        ceiling=getattr(self,"quality_idx",1)
        governor=getattr(self,'_adaptive',None)
        if getattr(self,'adaptive_quality',False) and governor is not None and governor.level is not None:
            return min(ceiling,governor.level)
        return ceiling

    def _focal(self):
        return _cached_focal(self.height,self.car.speed,getattr(self,'dynamic_fov',False) and self.camera_mode==0)

    def _livery(self):
        return LIVERIES[getattr(self,'livery_idx',0)%len(LIVERIES)]

    def _player_shape(self):
        name=self._livery()[0]
        return next((t[4] for t in TEAMS if t[1]==name),"CLASSIC")

    def _save_screenshot(self):
        try:
            path=Path.home()/'.wire_gp_exports'/('screen-'+datetime.now().strftime('%Y%m%d-%H%M%S-%f')+'.png')
            path.parent.mkdir(parents=True,exist_ok=True)
            pygame.image.save(self.screen,str(path))
            self.presentation_msg='SCREEN SAVED: '+path.name
        except (OSError,pygame.error) as exc: self.presentation_msg='SCREEN: '+str(exc)
        self.presentation_timer=4.

    def _export_replay(self):
        try:
            path=Path.home()/'.wire_gp_exports'/('replay-'+datetime.now().strftime('%Y%m%d-%H%M%S-%f')+'.json.gz')
            self.recorder.export(path,self.track.circuit_def['id'],self.SESSION_MODES[self.session_mode_idx],self.weekend_mode,['YOU',*[a.tag for a in self.ai_cars]],livery=self._livery()[0],release=VERSION,physics_revision=phys.REVISION,circuit_revision=self.track.circuit_revision,pit_revision=self.track.pit_revision,spectator_proxy=self.session_mode_idx==4)
            self.presentation_msg='REPLAY SAVED: '+path.name
        except (OSError,ValueError,TypeError) as exc: self.presentation_msg='REPLAY: '+str(exc)
        self.presentation_timer=4.

    def _presentation_key(self,key):
        if key==getattr(pygame,"K_COMMA",-999):
            self.quality_idx=(getattr(self,"quality_idx",1)+1)%len(PROFILES); self._adaptive=AdaptiveQuality(); self._save_user_settings()
            self.presentation_msg="QUALITY: "+PROFILES[self.quality_idx]; self.presentation_timer=3.
        elif key==getattr(pygame,"K_PERIOD",-998):
            self.perf_overlay=not getattr(self,"perf_overlay",False); self._save_user_settings()
        elif key==pygame.K_f:
            self.fullscreen=not getattr(self,'fullscreen',False); self._apply_display()
        elif key==pygame.K_F11: self.cycle_resolution(); self._save_user_settings()
        elif key==pygame.K_F12: self._save_screenshot()
        elif key==pygame.K_h: self.compact_hud=not getattr(self,'compact_hud',False); self._save_user_settings()
        elif key==pygame.K_i and self.in_setup_menu:
            self.livery_idx=(getattr(self,'livery_idx',0)+1)%len(LIVERIES); self._save_user_settings()
        elif key==pygame.K_o and self.in_setup_menu: self.about_open=not getattr(self,'about_open',False)
        elif key==pygame.K_u and not self.in_setup_menu: self._export_replay()
        elif key==pygame.K_F9 and self.in_setup_menu:
            self.scenery_detail=not self.scenery_detail; self._save_user_settings()
        elif key==pygame.K_F5 and self.in_setup_menu:
            self.archive_session=not getattr(self,"archive_session",False); self._save_user_settings()
        elif key==pygame.K_F4 and self.in_setup_menu:
            self.dynamic_fov=not getattr(self,'dynamic_fov',False); self._save_user_settings()
        else: return False
        return True

    def _save_user_settings(self):
        self.profile.data["settings"].update({
            "ai_count": self.ai_count,
            "ai_level_idx": self.ai_level_idx,
            "race_laps_idx": self.race_laps_idx,
            "crash_mode_enabled": self.crash_mode_enabled,
            "camera_mode": self.camera_mode,
            "render_mode": self.RENDER_MODES[self.render_mode_idx],
            "res_idx": self.res_idx,
            "livery_idx":getattr(self,"garage_saved",0) if getattr(self,"home_panel",None)=="garage" else getattr(self,"livery_idx",0), "compact_hud":getattr(self,"compact_hud",False), "dynamic_fov":getattr(self,"dynamic_fov",False), "archive_session":getattr(self,"archive_session",False),
            "assist_auto_gear": self.car.assist_auto_gear,
            "assist_brake": self.car.assist_brake,
            "assist_auto_aero": self.car.assist_auto_aero,
            "assist_tc_abs": self.car.assist_tc_abs,
            "assist_pace_notes": self.car.assist_pace_notes,
            "assist_racing_line": self.car.assist_racing_line,
            "scenery_detail": getattr(self,"scenery_detail",True),
            "quality_idx":getattr(self,"quality_idx",1), "adaptive_quality":getattr(self,"adaptive_quality",False), "render_scale_idx":getattr(self,"render_scale_idx",0), "perf_overlay":getattr(self,"perf_overlay",False), "show_fps":getattr(self,"show_fps",True), "muted":getattr(self,"muted",False),
            "keyboard_wasd":getattr(self,"keyboard_wasd",False), "pit_assist":getattr(self,"pit_assist",True),
            "weekend_mode":getattr(self,"weekend_mode","CLASSIC"), "compound":getattr(self,"compound","MEDIUM"),
        })
        if not self.profile.save():
            self.presentation_msg = 'PROFILE: save failed; check write permissions'
            self.presentation_timer = 4.

    def _snap_camera_to_car(self):
        self.cam_yaw_smooth = self.car.heading
        self.cam_x_smooth = self.car.x - math.sin(self.car.heading) * 8.5
        self.cam_y_smooth = self.car.y + 2.45 - math.sin(self.car.pitch) * 8.5
        self.cam_z_smooth = self.car.z - math.cos(self.car.heading) * 8.5
        self.cam_pitch_smooth = -self.car.pitch + 0.10

    def _spawn_crash_particles(self, wx, wz, base_vx, base_vz, color_a, color_b, count=18, include_shards=True, wy=0.45):
        for i in range(count):
            ang = random.uniform(0.0, 2.0 * math.pi)
            spd = random.uniform(3.0, 14.0)
            vx = base_vx * 0.4 + math.cos(ang) * spd
            vz = base_vz * 0.4 + math.sin(ang) * spd
            vy = random.uniform(2.5, 8.5)
            is_shard = include_shards and (i % 3 == 0)
            col = color_a if (i % 2 == 0) else (color_b if is_shard else HUD_AMBER)
            self.particles.append(DebrisParticle(wx, wy, wz, vx, vy, vz, col, is_shard=is_shard))

    def start_session(self):
        mode_name = self.SESSION_MODES[self.session_mode_idx]
        self.weekend_mode=getattr(self,"weekend_mode","CLASSIC")
        self.compound=getattr(self,"compound","MEDIUM")
        if mode_name == "CHAMPIONSHIP (7 GP)":
            champ = self.profile.data.get("championship")
            if not champ or not champ.get("active"):
                champ = self.profile.start_new_championship(max(1,self.ai_count), self.ai_level_idx, self.race_laps_idx)
            self.circuit_idx = champ["round_idx"] % len(CIRCUIT_CATALOG)
            self.ai_count = champ["ai_count"]
            self.ai_level_idx = champ["ai_level_idx"]
            self.race_laps_idx = champ["race_laps_idx"]
            self.weekend_mode=champ.setdefault("weekend_mode", "CLASSIC" if champ["round_idx"]>0 else self.weekend_mode)
            if self.weekend_mode not in wk.MODES: self.weekend_mode="CLASSIC"
            self.profile.save()

        self._save_user_settings()
        self.track = Track(CIRCUIT_CATALOG[self.circuit_idx])
        self.track.configure_pit(self.weekend_mode,0 if getattr(self,"legacy_pit",False) else pl.REVISION)
        _, skill_mult = AI_LEVELS[self.ai_level_idx]
        is_race = mode_name in ("GRAND PRIX RACE", "CHAMPIONSHIP (7 GP)", "SPECTATOR GP")
        spectator=mode_name=="SPECTATOR GP"

        old_aids = (
            self.car.assist_auto_gear,
            self.car.assist_brake,
            self.car.assist_auto_aero,
            self.car.assist_tc_abs,
            self.car.assist_pace_notes,
            self.car.assist_racing_line,
        )

        total_cars = 20 if spectator else 1 + self.ai_count
        if is_race:
            if mode_name == "GRAND PRIX RACE" and self.qualified_key == self._grid_key() and self.earned_grid_pos is not None:
                player_grid_idx = min(total_cars - 1, max(0, self.earned_grid_pos - 1))
            else:
                player_grid_idx = min(total_cars - 1, max(0, total_cars // 2))
        else:
            player_grid_idx = 0

        # Qualification is single-use and scoped to circuit and opponent configuration.
        self.earned_grid_pos = None
        self.qualified_key = None
        grid_slots = []
        for slot in range(total_cars):
            if is_race:
                dist_back = 18.0 + slot * 11.0
                d_pos = (self.track.total_length - dist_back) % self.track.total_length
                lat_pos = -3.4 if (slot % 2 == 0) else 3.4
            else:
                d_pos = (15.0 + slot * (self.track.total_length / max(1, total_cars))) % self.track.total_length
                lat_pos = float(self.track.ideal_lat_offsets[int(d_pos / self.track.avg_step) % len(self.track.points)])
            grid_slots.append((d_pos, lat_pos))

        p_dist, p_lat = grid_slots[player_grid_idx]
        p_idx, p_pos, p_nrm, p_head, p_elev, p_slope, p_bank = self.track.sample_at_distance(p_dist)
        p_pt = p_pos + p_nrm * p_lat
        p_y = p_elev + p_lat * math.sin(p_bank)

        self.car = FormulaCar(p_pt, p_head, start_y=p_y, start_pitch=p_slope, start_roll=p_bank)
        (
            self.car.assist_auto_gear,
            self.car.assist_brake,
            self.car.assist_auto_aero,
            self.car.assist_tc_abs,
            self.car.assist_pace_notes,
            self.car.assist_racing_line,
        ) = old_aids
        self.car.crash_mode_enabled = self.crash_mode_enabled
        self.track.weekend_mode=self.weekend_mode
        self.track.wetness=wk.wetness(self.weekend_mode,0.)
        if self.weekend_mode!='CLASSIC':
            laps=self.LAP_OPTIONS[self.race_laps_idx] if is_race else 6
            self.car.strategy=wk.Strategy.start(self.compound,self.track.total_length/1000,laps)
            if self.track.pit: self.car.strategy.box=pl.BOXES[-1]%self.track.total_length
        self._snap_camera_to_car()

        self.track_idx = p_idx
        self.lat_offset = p_lat
        self.dist_along = p_dist
        self.prev_dist = p_dist

        self.ai_cars = []
        self.particles = []
        ai_slot_list = [s for s in range(total_cars) if spectator or s != player_grid_idx]
        for k, slot_i in enumerate(ai_slot_list):
            p_col, a_col, tag = TEAM_LIVERIES[k % len(TEAM_LIVERIES)]
            s_dist, s_lat = grid_slots[slot_i]
            ai = AICar(k + 1, f"{tag}{k+1:02d}", p_col, a_col, skill_mult, self.track, s_dist, s_lat)
            if not is_race:
                ai.speed = self.track.ideal_rec_mps[ai.track_idx] * ai.skill_mult * 0.85
                ai.gear = phys.automatic_gear(ai.speed)
            ai.lap_tracker = LapTracker(self.track.total_length,s_dist,grid=is_race)
            if self.car.strategy:
                ai.strategy=wk.Strategy.start(wk.recommended(self.track.wetness),self.track.total_length/1000,laps)
                ai.strategy.box=(pl.BOXES[k//2 % 10]%self.track.total_length if self.track.pit else 75.+(k%5)*22.)
            self.ai_cars.append(ai)

        self.lap_count = 1
        self.current_lap_time = 0.0
        self.last_lap_time = None
        self.best_lap_time = None
        self.total_session_time = 0.0
        self.session_finished = False
        self.final_standings = []
        self.result_page = 0
        self.pause_mode = 0
        self.new_record_banner_timer = 0.0

        if is_race:
            self.start_timer = 0.0
            self.red_lights_lit = 0
            self.race_started = False
            self.go_banner_timer = 0.0
        else:
            self.start_timer = 5.0
            self.red_lights_lit = 0
            self.race_started = True
            self.go_banner_timer = 1.2

        self.lap_tracker = LapTracker(self.track.total_length,p_dist,grid=is_race)
        self.player_terminal_since = None
        self.checkered_at = None
        self.fixed_clock.reset(); self.fixed_clock.dropped=0.
        self._reset_presentation()
        if spectator:
            self.car.race_inactive=True; self.car.strategy=None
            self.camera_mode=3
        self.in_setup_menu = False; self.home_open=False
        if getattr(self,'archive_session',False):
            try:
                path=Path.home()/'.wire_gp_exports'/('session-'+datetime.now().strftime('%Y%m%d-%H%M%S-%f')+'.jsonl.gz')
                self.recorder.start_archive(path,{'circuit':self.track.circuit_def['id'],'mode':mode_name,'weather':self.weekend_mode,'tags':['YOU',*[a.tag for a in self.ai_cars]],'interval':self.recorder.interval,'livery':self._livery()[0],'spectator_proxy':spectator,'release':VERSION,'physics_revision':phys.REVISION,'circuit_revision':self.track.circuit_revision,'pit_revision':self.track.pit_revision})
                self.recorder.record(self)
                self.presentation_msg='SESSION ARCHIVE: '+path.name
            except (OSError,ValueError,TypeError) as exc: self.presentation_msg='ARCHIVE: '+str(exc)
            self.presentation_timer=4.

    def _grid_key(self):
        return (self.circuit_idx,self.ai_count,self.ai_level_idx,getattr(self,"weekend_mode","CLASSIC"))

    def reset_car(self):
        """Recover car onto track centerline & perform quick pit-crew structural reset."""
        if self.lap_tracker.dnf or self.lap_tracker.finish_time is not None:
            return
        if self.car.strategy and self.session_mode_idx!=0: return
        if self.car.strategy and self.session_mode_idx==0:
            self.car.strategy=wk.Strategy.start(self.car.strategy.compound,self.track.total_length/1000,6)
            if self.track.pit:
                self.car.strategy.box=pl.BOXES[-1]%self.track.total_length
                self.track.pit_reservations={k:v for k,v in self.track.pit_reservations.items() if v is not self.car}
                self.car.pit_route=False
                self.car.pit_dist=self.dist_along
        self.lap_tracker.invalidate()
        _,pos,_,head,elev,slope,bank=self.track.sample_at_distance(self.dist_along)
        self.car.x = float(pos[0])
        self.car.y = float(elev)
        self.car.z = float(pos[1])
        self.car.pitch = float(slope)
        self.car.roll = float(bank)
        self.car.heading = head
        self.lat_offset=0.
        self.car.speed = 0.0
        self.car.lat_vel = 0.0
        self.car.spin_vel = 0.0
        self.car.yaw_rate = 0.0
        self.car.grip_load = 0.0
        self.car.tire_slip = 0.0
        self.car.power_turn=False; self.car.drive_limit=""
        self.car.steer_pos = 0.0
        self.car.gear = 1
        self.car.damage_pct = 0.0
        self.car.crashed_out = False
        self._snap_camera_to_car()

    def compute_live_standings(self):
        tracker = self.lap_tracker
        entries = [{"is_player": True, "tag": "YOU (DNF)" if tracker.dnf else "YOU",
                    "color": HUD_RED if tracker.dnf else HUD_CYAN, "progress": tracker.progress,
                    "best_lap": self.best_lap_time, "lap": self.lap_count,
                    "finish_time": tracker.finish_time, "dnf": tracker.dnf, "laps_completed":tracker.completed}]
        for ai in self.ai_cars:
            t = ai.lap_tracker
            entries.append({"is_player":False,"tag":ai.tag,"color":ai.primary_col,
                            "progress":t.progress,"best_lap":ai.best_lap_time,"lap":ai.lap_count,
                            "finish_time":t.finish_time,"dnf":t.dnf,"laps_completed":t.completed})
        return classify(entries[1:] if self.session_mode_idx==4 else entries,self.session_mode_idx in (2,3,4))

    def _update_race_timing(self,dt,mode_name,race_laps):
        """Update all timing lines before deciding the checkered flag/classification."""
        if not self.race_started or self.session_finished:
            return
        self.total_session_time += dt
        race = mode_name in ("GRAND PRIX RACE", "CHAMPIONSHIP (7 GP)", "SPECTATOR GP")
        limit = race_laps if race else 2 if mode_name == "QUALIFYING" else None
        crossings=[]
        for ai in self.ai_cars:
            t=ai.lap_tracker
            if ai.finished: continue
            event=t.advance(ai.dist_along,dt,not (self.track.pit and self.track.pit.contains(ai.dist_along,ai.lat_offset)))
            ai.lap_count=t.completed+1
            ai.current_lap_time=t.elapsed
            if event:
                if event.valid and (ai.best_lap_time is None or event.time<ai.best_lap_time):
                    ai.best_lap_time=event.time
                crossings.append((self.total_session_time-dt+event.crossing_offset,t,ai))
        t=self.lap_tracker
        spectator=mode_name=="SPECTATOR GP"
        if self.car.crashed_out and not spectator:
            t.invalidate()
            if limit is not None: t.dnf=True
        if not spectator and not self.car.crashed_out and t.finish_time is None and not t.dnf:
            previous_elapsed=t.elapsed
            event=t.advance(self.dist_along,dt,abs(self.lat_offset)<=self.track.width/2+.75 and not getattr(self.car,"power_turn",False) and not (self.track.pit and self.track.pit.contains(self.dist_along,self.lat_offset)),
                            route_ok=abs(self.lat_offset)<=self.track.width or bool(self.track.pit and self.track.pit.contains(self.dist_along,self.lat_offset)))
            self.lap_count=t.completed+1
            self.current_lap_time=t.elapsed
            if event:
                self.last_lap_time=event.time if event.valid else None
                self.profile.record_lap_distance(self.track.total_length)
                self.lap_log.complete(event.time,event.valid)
                if event.valid:
                    if self.best_lap_time is None or event.time<self.best_lap_time: self.best_lap_time=event.time
                    if self.car.strategy is None and self.profile.update_lap_record(self.track.circuit_def["id"],event.time,race):
                        self.new_record_banner_timer=3.
                crossings.append((self.total_session_time-dt+event.crossing_offset,t,None))
            if not event and t.elapsed<previous_elapsed: self.lap_log.reset_lap()
            if t.started: self.lap_log.sample(self)
        # First car to the scheduled distance sets the flag. Lapped cars are
        # classified on their next completed lap, by completed laps then time.
        for timestamp,tracker,ai in sorted(crossings,key=lambda e:e[0]):
            if race and self.checkered_at is None and tracker.completed>=race_laps:
                self.checkered_at=timestamp
            done=(race and self.checkered_at is not None and timestamp>=self.checkered_at) or (
                mode_name=="QUALIFYING" and tracker.completed>=2)
            if done:
                tracker.finish_time=timestamp
                if ai is not None:
                    ai.finished=True
                    ai.speed=ai.rpm=0.
        if spectator:
            deadline=(self.checkered_at+max(90.,self.track.total_length/20.) if self.checkered_at is not None
                      else (race_laps+2)*self.track.total_length/12.)
            if all(ai.finished for ai in self.ai_cars) or self.total_session_time>=deadline:
                for ai in self.ai_cars:
                    if not ai.finished: ai.lap_tracker.dnf=True; ai.finished=True
                self.final_standings=self.compute_live_standings(); self.session_finished=True
            return
        if t.dnf or t.finish_time is not None:
            self.car.race_inactive=True
            self.car.speed=0.
            self.car.rpm=0.
            self.car.x_mode_active=False
            self.car.override_active=False
            self.car.ers_power_kw=0.
            self.car.grip_load=0.
            self.car.pedal_throttle=0.
            if self.player_terminal_since is None: self.player_terminal_since=self.total_session_time
            # Before the flag, an early DNF must not truncate a long race.
            # A generous watchdog handles stalled AI; after the flag allow at
            # least a full slow lap. Qualifying includes the remaining outlaps.
            if race and self.checkered_at is not None:
                deadline=max(self.checkered_at,self.player_terminal_since)+max(90.,self.track.total_length/20.)
            elif race:
                deadline=self.player_terminal_since+(race_laps+2)*self.track.total_length/12.
            else:
                deadline=self.player_terminal_since+max(90.,3*self.track.total_length/20.)
            timed_out=self.total_session_time>=deadline
            if all(ai.finished for ai in self.ai_cars) or timed_out:
                if timed_out:
                    for ai in self.ai_cars:
                        if not ai.finished: ai.lap_tracker.dnf=True; ai.finished=True
                self.final_standings=self.compute_live_standings()
                pos=next(i+1 for i,e in enumerate(self.final_standings) if e["is_player"])
                if mode_name=="QUALIFYING":
                    if not t.dnf and self.best_lap_time is not None:
                        self.earned_grid_pos=pos
                        self.qualified_key=self._grid_key()
                        self.profile.record_qualifying_result(pos)
                elif race:
                    if not t.dnf: self.profile.record_race_result(pos)
                    if mode_name=="CHAMPIONSHIP (7 GP)": self.profile.record_championship_round(self.final_standings)
                self.session_finished=True

    def draw_3d_line(self, p1, p2, color, cam_params, line_w=1, aa=True):
        rx1, ry1, z1 = self._cam_space_pt(p1, cam_params)
        rx2, ry2, z2 = self._cam_space_pt(p2, cam_params)

        near = 0.4
        if z1 < near and z2 < near:
            return
        if z1 < near:
            t = (near - z1) / (z2 - z1)
            rx1 = rx1 + t * (rx2 - rx1)
            ry1 = ry1 + t * (ry2 - ry1)
            z1 = near
        elif z2 < near:
            t = (near - z2) / (z1 - z2)
            rx2 = rx2 + t * (rx1 - rx2)
            ry2 = ry2 + t * (ry1 - ry2)
            z2 = near

        fov = self._focal()
        ox,oy=getattr(self,"_studio_offset",(0,0))
        sx1 = (self.width * 0.5) + (rx1 * fov) / z1 + ox
        sy1 = (self.height * 0.48) - (ry1 * fov) / z1 + oy
        sx2 = (self.width * 0.5) + (rx2 * fov) / z2 + ox
        sy2 = (self.height * 0.48) - (ry2 * fov) / z2 + oy

        if (sx1 < -200 and sx2 < -200) or (sx1 > self.width + 200 and sx2 > self.width + 200):
            return
        if (sy1 < -200 and sy2 < -200) or (sy1 > self.height + 200 and sy2 > self.height + 200):
            return

        if aa and self._quality()>=2:
            pygame.draw.aaline(self.screen, color, (sx1, sy1), (sx2, sy2))
            if line_w >= 2:
                pygame.draw.aaline(self.screen, color, (sx1 + 0.6, sy1 + 0.4), (sx2 + 0.6, sy2 + 0.4))
        else:
            pygame.draw.line(self.screen, color, (sx1, sy1), (sx2, sy2), line_w)

    def _draw_3d_turn_sign(self, pos, base_y, tang, nrm, sign_type, turn_dir, col, cam_params):
        bx, by, bz = pos[0], base_y, pos[1]
        rx, rz = nrm[0] * 0.75, nrm[1] * 0.75

        self.draw_3d_line((bx - rx * 0.7, by, bz - rz * 0.7), (bx - rx * 0.7, by + 1.0, bz - rz * 0.7), HUD_DIM, cam_params, 1)
        self.draw_3d_line((bx + rx * 0.7, by, bz + rz * 0.7), (bx + rx * 0.7, by + 1.0, bz + rz * 0.7), HUD_DIM, cam_params, 1)

        bl = (bx - rx, by + 1.0, bz - rz)
        br = (bx + rx, by + 1.0, bz + rz)
        tl = (bx - rx, by + 2.15, bz - rz)
        tr = (bx + rx, by + 2.15, bz + rz)
        self.draw_3d_line(bl, br, col, cam_params, 2)
        self.draw_3d_line(tl, tr, col, cam_params, 2)
        self.draw_3d_line(bl, tl, col, cam_params, 2)
        self.draw_3d_line(br, tr, col, cam_params, 2)

        if sign_type == "CHEVRON":
            dir_s = float(turn_dir)
            for off in (-0.28, 0.22):
                tip = (bx + rx * (off + 0.35 * dir_s), by + 1.58, bz + rz * (off + 0.35 * dir_s))
                top_tail = (bx + rx * (off - 0.25 * dir_s), by + 1.98, bz + rz * (off - 0.25 * dir_s))
                bot_tail = (bx + rx * (off - 0.25 * dir_s), by + 1.18, bz + rz * (off - 0.25 * dir_s))
                self.draw_3d_line(top_tail, tip, col, cam_params, 2)
                self.draw_3d_line(bot_tail, tip, col, cam_params, 2)
        elif self.track.circuit_revision and sign_type.isdigit():
            # Numeric distance, drawn as small 3D seven-segment glyphs. At far
            # distances retain only the coloured board outline.
            if (bx-cam_params[0])**2+(bz-cam_params[2])**2 < 135**2:
                segments=((0,1,1,1),(1,1,1,.5),(1,.5,1,0),(0,0,1,0),(0,.5,0,0),(0,1,0,.5),(0,.5,1,.5))
                glyphs={'0':(0,1,2,3,4,5),'1':(1,2),'2':(0,1,6,4,3),'5':(0,5,6,2,3)}
                for j,digit in enumerate(sign_type):
                    start=-.82+j*1.64/len(sign_type); width=1.30/len(sign_type)
                    def pt(x,y):return (bx+rx*(start+x*width),by+1.18+y*.78,bz+rz*(start+x*width))
                    for k in glyphs[digit]:
                        x,y,u,v=segments[k];self.draw_3d_line(pt(x,y),pt(u,v),col,cam_params,1,aa=False)
        else:
            bars = 3 if sign_type == "300" else (2 if sign_type == "200" else 1)
            for b in range(bars):
                frac = -0.45 + b * 0.45 if bars == 3 else (-0.25 + b * 0.50 if bars == 2 else 0.0)
                p_bot = (bx + rx * frac, by + 1.18, bz + rz * frac)
                p_top = (bx + rx * frac, by + 1.96, bz + rz * frac)
                self.draw_3d_line(p_bot, p_top, col, cam_params, 2)

    @staticmethod
    def _transform_local_3d(wx, wy, wz, heading, pitch, roll, pt):
        """Rotate local car-space point (lx, ly, lz) by roll, pitch, and yaw into 3D world space."""
        lx, ly, lz = pt
        # 1. Roll around longitudinal Z axis
        cr, sr = trig(roll)
        rx = lx * cr - ly * sr
        ry = lx * sr + ly * cr
        rz = lz
        # 2. Pitch around lateral X axis (+pitch = nose up)
        cp, sp = trig(pitch)
        py = ry * cp + rz * sp
        pz = -ry * sp + rz * cp
        # 3. Yaw around vertical Y axis
        ch, sh = trig(heading)
        fx = rx * ch + pz * sh
        fz = -rx * sh + pz * ch
        return (wx + fx, wy + py, wz + fz)

    def _project_point_3d(self, pt, cam_params):
        rx, ry, z1 = self._cam_space_pt(pt, cam_params)
        if z1 <= 0.4:
            return None
        fov = self._focal()
        sx = (self.width * 0.5) + (rx * fov) / z1
        sy = (self.height * 0.48) - (ry * fov) / z1
        return (sx, sy, z1)

    def _project_screen_y(self, pt, cam_params):
        pr = self._project_point_3d(pt, cam_params)
        return pr[1] if pr is not None else None

    @staticmethod
    def _shade_color(col, factor):
        f = max(0.22, min(1.35, factor))
        return (
            max(0, min(255, int(col[0] * f))),
            max(0, min(255, int(col[1] * f))),
            max(0, min(255, int(col[2] * f))),
        )

    def _cam_space_pt(self, pt, cam_params):
        # Cache only for the current world render and the exact camera tuple.
        # Garage/studio and direct helper calls retain the uncached path.
        cache = getattr(self, '_frame_vertices', None)
        if cache is not None and isinstance(pt, tuple):
            if self._frame_camera is not cam_params:
                cache.clear()
                self._frame_camera = cam_params
            hit = cache.get(pt)
            if hit is not None:
                return hit
        else:
            cache = None
        cx, cy, cz, yaw, pitch = cam_params
        dx, dy, dz = pt[0] - cx, pt[1] - cy, pt[2] - cz
        cos_y, sin_y = trig(-yaw)
        rx = dx * cos_y + dz * sin_y
        rz = -dx * sin_y + dz * cos_y
        cos_p, sin_p = trig(-pitch)
        ry = dy * cos_p - rz * sin_p
        z1 = dy * sin_p + rz * cos_p
        result = (rx, ry, z1)
        if cache is not None:
            cache[pt] = result
        return result

    def _project_cam_pt(self, cpt):
        rx, ry, z1 = cpt
        if z1 <= 0.65:
            return None
        fov = self._focal()
        ox,oy=getattr(self,"_studio_offset",(0,0))
        sx = max(-4000.0, min(4000.0, (self.width * 0.5) + (rx * fov) / z1 + ox))
        sy = max(-4000.0, min(4000.0, (self.height * 0.48) - (ry * fov) / z1 + oy))
        return (sx, sy)

    def _clip_poly_near_z(self, cam_pts, near_z=0.75):
        out = []
        n = len(cam_pts)
        for idx in range(n):
            a = cam_pts[idx]
            b = cam_pts[(idx + 1) % n]
            a_in = a[2] >= near_z
            b_in = b[2] >= near_z
            if a_in and b_in:
                out.append(b)
            elif a_in and not b_in:
                denom = (a[2] - b[2])
                t = max(0.0, min(1.0, (a[2] - near_z) / denom)) if abs(denom) > 1e-6 else 0.0
                out.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, near_z))
            elif not a_in and b_in:
                denom = (b[2] - a[2])
                t = max(0.0, min(1.0, (near_z - a[2]) / denom)) if abs(denom) > 1e-6 else 0.0
                out.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, near_z))
                out.append(b)
        return out

    def _draw_solid_quad(self, p_a, p_b, p_c, p_d, fill_col, edge_col, cam_params):
        self._draw_solid_poly([p_a, p_b, p_c, p_d], fill_col, edge_col, cam_params)

    def _draw_solid_poly(self, pts3, fill_col, edge_col, cam_params):
        if getattr(self,"_car_face_queue",None) is not None:
            self._car_face_queue.append((pts3,fill_col,edge_col,cam_params)); return
        cam_pts = [self._cam_space_pt(p, cam_params) for p in pts3]
        self._draw_camera_poly(cam_pts,fill_col,edge_col)

    def _draw_camera_poly(self, cam_pts, fill_col, edge_col):
        if all(cp[2] > 420.0 for cp in cam_pts):
            return
        if all(cp[2] <= 0.75 for cp in cam_pts):
            return
        clipped = cam_pts if all(cp[2]>=.75 for cp in cam_pts) else self._clip_poly_near_z(cam_pts, near_z=0.75)
        if len(clipped) < 3:
            return
        projected = []
        for cp in clipped:
            pr = self._project_cam_pt(cp)
            if pr is None:
                return
            projected.append(pr)
        xs = [q[0] for q in projected]
        ys = [q[1] for q in projected]
        if max(xs) < -60 or min(xs) > self.width + 60 or max(ys) < -60 or min(ys) > self.height + 60:
            return
        try:
            pygame.draw.polygon(self.screen, fill_col, projected)
            if edge_col is not None and self._quality()>=1:
                pygame.draw.polygon(self.screen, edge_col, projected, 1)
        except Exception:
            pass

    def _render_gp1_car_solid(self, wx, wy, wz, heading, pitch, roll, primary_col, accent_col, dist_to_cam, cam_params, steer_angle=0.0, x_mode=False, compound=None, braking=False, damage=0., shape="CLASSIC", wheel_phase=0.):
        # Depth-sort body, detail and wheel faces together for close/high/side views.
        # Far cars retain the cheap original ordering.
        if dist_to_cam>=75. or lod(dist_to_cam,self._quality())>=2:
            return self._emit_gp1_car_solid(wx,wy,wz,heading,pitch,roll,primary_col,accent_col,dist_to_cam,cam_params,steer_angle,x_mode,compound,braking,damage,shape,wheel_phase)
        self._car_face_queue=[]
        try:
            self._emit_gp1_car_solid(wx,wy,wz,heading,pitch,roll,primary_col,accent_col,dist_to_cam,cam_params,steer_angle,x_mode,compound,braking,damage,shape,wheel_phase)
            faces=self._car_face_queue
        finally: self._car_face_queue=None
        # Transform shared vertices once and reuse camera coordinates for sorting and drawing.
        cache={}
        def camera_pt(p):
            if p not in cache: cache[p]=self._cam_space_pt(p,cam_params)
            return cache[p]
        projected=[([camera_pt(p) for p in pts],fill,edge) for pts,fill,edge,_ in faces]
        for pts,fill,edge in sorted(projected,key=lambda f:sum(p[2] for p in f[0])/len(f[0]),reverse=True):
            self._draw_camera_poly(pts,fill,edge)

    def _emit_gp1_car_solid(self, wx, wy, wz, heading, pitch, roll, primary_col, accent_col, dist_to_cam, cam_params, steer_angle=0.0, x_mode=False, compound=None, braking=False, damage=0., shape="CLASSIC", wheel_phase=0.):
        """Pure DOS Grand Prix 1 style solid/shaded 3D F1 car with cylindrical solid tires, rims, wings & engine cover."""
        def wpt(pt):
            return self._transform_local_3d(wx, wy, wz, heading, pitch, roll, damaged_point(shape_point(pt,shape),damage))

        depth_shade = max(0.50, min(1.15, 1.15 - dist_to_cam / 520.0))
        top_fill = self._shade_color(primary_col, 0.68 * depth_shade)
        side_fill = self._shade_color(primary_col, 0.44 * depth_shade)
        dark_fill = self._shade_color(primary_col, 0.28 * depth_shade)
        wing_fill = self._shade_color(accent_col, 0.66 * depth_shade)
        flap_fill = self._shade_color(X_MODE_COLOR if x_mode else accent_col, 0.78 * depth_shade)
        outline_col = (12, 20, 28)

        level=lod(dist_to_cam,self._quality())
        if level>=2:
            self._render_car_lod(wpt,cam_params,top_fill,side_fill,wing_fill,level,compound)
            return

        # 1. Underbody floor plank & diffuser
        self._draw_solid_quad(
            wpt((-0.82, 0.08, -1.72)), wpt((0.82, 0.08, -1.72)),
            wpt((0.78, 0.10, 0.45)), wpt((-0.78, 0.10, 0.45)),
            dark_fill, outline_col, cam_params
        )

        # 2. Left & Right sidepod outer walls & top decks
        self._draw_solid_quad(
            wpt((-0.72, 0.44, -1.45)), wpt((-0.70, 0.48, 0.25)),
            wpt((-0.80, 0.12, 0.40)), wpt((-0.80, 0.12, -1.70)),
            side_fill, outline_col, cam_params
        )
        self._draw_solid_quad(
            wpt((0.70, 0.48, 0.25)), wpt((0.72, 0.44, -1.45)),
            wpt((0.80, 0.12, -1.70)), wpt((0.80, 0.12, 0.40)),
            side_fill, outline_col, cam_params
        )
        self._draw_solid_quad(
            wpt((-0.72, 0.44, -1.45)), wpt((0.72, 0.44, -1.45)),
            wpt((0.70, 0.48, 0.25)), wpt((-0.70, 0.48, 0.25)),
            top_fill, outline_col, cam_params
        )

        # 3. Tapered front monocoque & nose cone (top + left/right cheeks)
        self._draw_solid_quad(
            wpt((-0.25, 0.52, 0.72)), wpt((0.25, 0.52, 0.72)),
            wpt((0.14, 0.32, 1.82)), wpt((-0.14, 0.32, 1.82)),
            top_fill, outline_col, cam_params
        )
        self._draw_solid_quad(
            wpt((-0.14, 0.32, 1.82)), wpt((0.14, 0.32, 1.82)),
            wpt((0.06, 0.22, 2.65)), wpt((-0.06, 0.22, 2.65)),
            top_fill, outline_col, cam_params
        )
        self._draw_solid_quad(
            wpt((-0.25, 0.52, 0.72)), wpt((-0.14, 0.32, 1.82)),
            wpt((-0.14, 0.16, 1.82)), wpt((-0.25, 0.16, 0.72)),
            side_fill, outline_col, cam_params
        )
        self._draw_solid_quad(
            wpt((0.14, 0.32, 1.82)), wpt((0.25, 0.52, 0.72)),
            wpt((0.25, 0.16, 0.72)), wpt((0.14, 0.16, 1.82)),
            side_fill, outline_col, cam_params
        )

        # 4. Roll-hoop airbox & dorsal engine cover fin
        self._draw_solid_poly(
            [wpt((0.0, 0.95, -0.15)), wpt((0.0, 0.87, -1.15)), wpt((0.0, 0.52, -2.05)), wpt((0.0, 0.46, -0.15))],
            side_fill, outline_col, cam_params
        )
        self._draw_solid_quad(
            wpt((-0.16, 0.86, -0.18)), wpt((0.16, 0.86, -0.18)),
            wpt((0.22, 0.36, -2.05)), wpt((-0.22, 0.36, -2.05)),
            top_fill, outline_col, cam_params
        )

        # 5. Front Wing + Endplates
        self._draw_solid_quad(
            wpt((-0.88, 0.14, 2.18)), wpt((0.88, 0.14, 2.18)),
            wpt((0.88, 0.12, 2.50)), wpt((-0.88, 0.12, 2.50)),
            wing_fill, outline_col, cam_params
        )
        self._draw_solid_quad(
            wpt((-0.88, 0.12, 2.48)), wpt((-0.88, 0.30, 2.20)),
            wpt((-0.88, 0.12, 2.20)), wpt((-0.88, 0.12, 2.48)),
            flap_fill, outline_col, cam_params
        )
        self._draw_solid_quad(
            wpt((0.88, 0.12, 2.48)), wpt((0.88, 0.30, 2.20)),
            wpt((0.88, 0.12, 2.20)), wpt((0.88, 0.12, 2.48)),
            flap_fill, outline_col, cam_params
        )

        self._draw_solid_poly([wpt(p) for p in aero_flap(x_mode)],flap_fill,outline_col,cam_params)

        # 6. Rear Wing Mainplane + Active Aero Upper Flap + Endplates
        ry = 0.83 if x_mode else 0.91
        rz = -2.36 if x_mode else -2.33
        self._draw_solid_quad(
            wpt((-0.50, 0.76, -2.36)), wpt((0.50, 0.76, -2.36)),
            wpt((0.50, 0.74, -2.14)), wpt((-0.50, 0.74, -2.14)),
            wing_fill, outline_col, cam_params
        )
        self._draw_solid_quad(
            wpt((-0.49, ry, rz)), wpt((0.49, ry, rz)),
            wpt((0.49, ry - 0.03, rz + 0.14)), wpt((-0.49, ry - 0.03, rz + 0.14)),
            flap_fill, outline_col, cam_params
        )
        self._draw_solid_quad(
            wpt((-0.50, 0.56, -2.14)), wpt((-0.50, 0.94, -2.38)),
            wpt((-0.50, 0.56, -2.38)), wpt((-0.50, 0.56, -2.14)),
            side_fill, outline_col, cam_params
        )
        self._draw_solid_quad(
            wpt((0.50, 0.56, -2.14)), wpt((0.50, 0.94, -2.38)),
            wpt((0.50, 0.56, -2.38)), wpt((0.50, 0.56, -2.14)),
            side_fill, outline_col, cam_params
        )

        if level==0:
            self._render_car_details(wpt,cam_params,True,primary_col,accent_col,braking,shape)
        # 7. Strictly Parallel Cylindrical Solid 3D Tires + Alloy Rims (painter's sorted per wheel)
        self._render_gp1_solid_wheels(
            wx, wy, wz, heading, pitch, roll, cam_params, steer_angle=steer_angle, front_only=False, compound=compound, wheel_phase=wheel_phase, detail=level
        )

    def _render_car_lod(self,wpt,cam,top,side,wing,level,compound):
        # Low-poly 3D silhouette: taper, two wings, four tires. Never a screen sprite.
        faces=[]
        # Pick the visible side and end of each axis-aligned local box from the
        # actual camera-space depth. A closed solid needs only 3 visible faces.
        def box(x0,x1,y0,y1,z0,z1,col):
            topface=((x0,y1,z0),(x1,y1,z0),(x1,y1,z1),(x0,y1,z1))
            faces.append((topface,col))
            # at distance, the direction to the car center approximates the direction to each box
            xx=x0 if near_x0 else x1; zz=z0 if near_z0 else z1
            shaded=tuple(int(c*.75) for c in col)
            faces.append((((xx,y0,z0),(xx,y1,z0),(xx,y1,z1),(xx,y0,z1)),shaded))
            faces.append((((x0,y0,zz),(x1,y0,zz),(x1,y1,zz),(x0,y1,zz)),shaded))
        near_x0=self._cam_space_pt(wpt((-1.,.3,0.)),cam)[2]<self._cam_space_pt(wpt((1.,.3,0.)),cam)[2]
        near_z0=self._cam_space_pt(wpt((0.,.3,-1.)),cam)[2]<self._cam_space_pt(wpt((0.,.3,1.)),cam)[2]
        box(-.62,.62,.12,.46,-1.65,.55,top)
        box(-.16,.16,.14,.31,.55,2.55,top)
        box(-.85,.85,.13,.18,2.18,2.5,wing)
        box(-.5,.5,.74,.86,-2.36,-2.1,wing)
        for x in (-.78,.78):
            for z in (-1.6,1.5): box(x-.18,x+.18,.02,.65,z-.32,z+.32,(45,48,55))
        if level==2: box(-.12,.12,.46,.72,-.28,.18,side)
        # painter sort in camera space; share transforms across faces
        cache={}
        def cp(p):
            if p not in cache: cache[p]=self._cam_space_pt(wpt(p),cam)
            return cache[p]
        transformed=[([cp(p) for p in pts],col) for pts,col in faces]
        for pts,col in sorted(transformed,key=lambda a:sum(p[2] for p in a[0])/len(a[0]),reverse=True): self._draw_camera_poly(pts,col,None)

    def _render_gp1_solid_wheels(self, wx, wy, wz, heading, pitch, roll, cam_params, steer_angle=0.0, front_only=False, compound=None, wheel_phase=0., detail=0):
        """Render strictly parallel solid cylindrical tires + rims with depth-sorted faces."""
        def wpt(pt):
            return self._transform_local_3d(wx, wy, wz, heading, pitch, roll, pt)

        rubber_tread = (22, 24, 28)
        rubber_side = (76, 84, 96)
        rim_col = (195, 220, 235)
        outline_col = (12, 20, 28)
        r_tire = 0.34
        r_rim = 0.17
        w_half = 0.18
        n_seg = QUALITY[self._quality()][3] if detail==0 else 6

        s_fwd_x = math.sin(steer_angle)
        s_fwd_z = math.cos(steer_angle)
        s_ax_x = math.cos(steer_angle)
        s_ax_z = -math.sin(steer_angle)

        wheel_specs = [(-0.78, 1.50, True), (0.78, 1.50, True)]
        if not front_only:
            wheel_specs.extend([(-0.78, -1.60, False), (0.78, -1.60, False)])

        cam_x, cam_y, cam_z = cam_params[0], cam_params[1], cam_params[2]

        arm_col = (110, 125, 140)
        for wx_o, wz_o, is_front in wheel_specs:
            if is_front:
                fx, fz = s_fwd_x, s_fwd_z
                ax_x, ax_z = s_ax_x, s_ax_z
                ch_x_hi = -0.16 if wx_o < 0.0 else 0.16
                ch_x_lo = -0.18 if wx_o < 0.0 else 0.18
            else:
                fx, fz = 0.0, 1.0
                ax_x, ax_z = 1.0, 0.0
                ch_x_hi = -0.20 if wx_o < 0.0 else 0.20
                ch_x_lo = -0.22 if wx_o < 0.0 else 0.22

            # Solid upper & lower wishbone links connecting car body to wheel hub center
            hub_pt = wpt((wx_o, r_tire, wz_o))
            up_body = wpt((ch_x_hi, 0.26, wz_o + (0.12 if is_front else 0.10)))
            lo_body = wpt((ch_x_lo, 0.16, wz_o - (0.12 if is_front else 0.10)))
            self._draw_solid_quad(
                up_body, (up_body[0], up_body[1] + 0.03, up_body[2]),
                (hub_pt[0], hub_pt[1] + 0.03, hub_pt[2]), hub_pt,
                arm_col, outline_col, cam_params
            )
            self._draw_solid_quad(
                lo_body, (lo_body[0], lo_body[1] + 0.03, lo_body[2]),
                (hub_pt[0], hub_pt[1] - 0.02, hub_pt[2]), (hub_pt[0], hub_pt[1] + 0.01, hub_pt[2]),
                arm_col, outline_col, cam_params
            )

            def wheel_world_pt(side_lat, rad_y, fwd_z):
                lx = wx_o + ax_x * side_lat + fx * fwd_z
                ly = r_tire + rad_y
                lz = wz_o + ax_z * side_lat + fz * fwd_z
                return wpt((lx, ly, lz))

            left_ring = []
            right_ring = []
            left_rim = []
            right_rim = []
            for sn,cs in ring(n_seg):
                ry = r_tire * sn
                fz_pt = r_tire * cs
                left_ring.append(wheel_world_pt(-w_half, ry, fz_pt))
                right_ring.append(wheel_world_pt(w_half, ry, fz_pt))

                rry = r_rim * sn
                rfz = r_rim * cs
                left_rim.append(wheel_world_pt(-w_half - 0.004, rry, rfz))
                right_rim.append(wheel_world_pt(w_half + 0.004, rry, rfz))

            # Hysteresis / dot-product sidewall selection so cockpit & angled views never flip-flop or flicker green
            hub_c = wheel_world_pt(0.0, 0.0, 0.0)
            to_cam_x = cam_x - hub_c[0]
            to_cam_y = cam_y - hub_c[1]
            to_cam_z = cam_z - hub_c[2]
            # Right sidewall normal in car local space rotated by heading + pitch + roll
            r_side_pt = wheel_world_pt(w_half, 0.0, 0.0)
            l_side_pt = wheel_world_pt(-w_half, 0.0, 0.0)
            ax_vx = r_side_pt[0] - l_side_pt[0]
            ax_vy = r_side_pt[1] - l_side_pt[1]
            ax_vz = r_side_pt[2] - l_side_pt[2]
            cam_dot_right = ax_vx * to_cam_x + ax_vy * to_cam_y + ax_vz * to_cam_z

            # Draw tread band with subtle dark outline so tire edges stay crisp against bright ground/green
            for k in range(n_seg):
                nxt = (k + 1) % n_seg
                self._draw_solid_quad(left_ring[k], right_ring[k], right_ring[nxt], left_ring[nxt], rubber_tread, outline_col, cam_params)

            if abs(cam_dot_right) > 0.02:
                if cam_dot_right < 0.0:
                    self._draw_solid_poly(left_ring, rubber_side, outline_col, cam_params)
                    if compound: self._draw_solid_poly([wheel_world_pt(-(w_half+.006),.26*math.sin(k*math.tau/n_seg),.26*math.cos(k*math.tau/n_seg)) for k in range(n_seg)],wk.COLORS[compound],None,cam_params)
                    self._draw_solid_poly(left_rim, rim_col, outline_col, cam_params)
                else:
                    self._draw_solid_poly(right_ring, rubber_side, outline_col, cam_params)
                    if compound: self._draw_solid_poly([wheel_world_pt(+(w_half+.006),.26*math.sin(k*math.tau/n_seg),.26*math.cos(k*math.tau/n_seg)) for k in range(n_seg)],wk.COLORS[compound],None,cam_params)
                    self._draw_solid_poly(right_rim, rim_col, outline_col, cam_params)
                # Five dark spoke wedges, offset to the visible sidewall. Visual only.
                if detail==0 and self._quality()>=1 and math.hypot(wx-cam_x,wz-cam_z)<(40. if self._quality()>=2 else 15.):
                    side=(-1 if cam_dot_right<0 else 1)*(w_half+.010)
                    for k in range(5):
                        a=wheel_phase+k*math.tau/5
                        pts=[wheel_world_pt(side,r*math.sin(a+da),r*math.cos(a+da)) for r,da in ((.035,-.15),(.145,-.09),(.145,.09),(.035,.15))]
                        self._draw_solid_poly(pts,(66,78,90),None,cam_params)


    def _render_rear_number(self,car,number,cam_params,wpt,shape="CLASSIC"):
        dx,dz=cam_params[0]-car.x,cam_params[2]-car.z
        if math.hypot(dx,dz)>55 or dx*math.sin(car.heading)+dz*math.cos(car.heading)>-2: return
        plate=[wpt(p) for p in ((-.23,.57,-2.395),(.23,.57,-2.395),(.23,.74,-2.395),(-.23,.74,-2.395))]
        if self.render_mode_idx==1: self._draw_solid_poly(plate,(25,33,41),None,cam_params)
        else:
            for a,b in zip(plate,plate[1:]+plate[:1]): self.draw_3d_line(a,b,(120,145,155),cam_params,1)
        for a,b in rear_number_edges(number)+emblem_edges(shape): self.draw_3d_line(wpt(a),wpt(b),(245,245,230),cam_params,1,False)

    def _render_car_details(self,wpt,cam_params,solid,primary,accent,braking=False,shape="CLASSIC"):
        faces=[([wpt(pt) for pt in pts],col) for pts,col in detail_faces(primary,accent,braking)+brand_faces(primary,accent,shape)+close_detail_faces(primary,accent,shape)]
        faces.sort(key=lambda f:sum(self._cam_space_pt(pt,cam_params)[2] for pt in f[0])/len(f[0]),reverse=True)
        for pts,col in faces:
            if solid: self._draw_solid_poly(pts,col,(16,22,28),cam_params)
            else:
                for a,b in zip(pts,pts[1:]+pts[:1]): self.draw_3d_line(a,b,vector_color(col),cam_params,1)

    def _render_scenery(self, cam_params, solid):
        # Cache both LOD meshes on the track; rendering never consumes gameplay RNG.
        if self.track._visual_scene is None:
            # Precompute edge keys, but preserve painter ordering and the first
            # visible face's color when an edge belongs to multiple faces.
            def prepare(prop, detail):
                return tuple((points, color, tuple((a,b,tuple(sorted((a,b))))
                    for a,b in zip(points,points[1:]+points[:1])))
                    for points,color in mesh(prop, detail))
            self.track._visual_scene = [(p, p.radius, prepare(p, True), prepare(p, False))
                for p in self.track.scenery_props]
        cx, cy, cz, yaw, pitch = cam_params
        faces = []
        quality=self._quality(); full=self.scenery_detail and quality>=1
        reach=min(360 if full else 190,(145,260,360,360)[quality])
        sin_y,cos_y=math.sin(yaw),math.cos(yaw)
        sin_p,cos_p=math.sin(-pitch),math.cos(-pitch)
        def depth_of(v):
            return (v[1]-cy)*sin_p+((v[0]-cx)*sin_y+(v[2]-cz)*cos_y)*cos_p
        for prop, radius, high, low in self.track._visual_scene:
            d = math.hypot(prop.x-cx, prop.z-cz)
            if d > reach + radius: continue
            cp = self._cam_space_pt((prop.x, prop.y+prop.height*.5, prop.z), cam_params)
            if cp[2] < -radius-8 or abs(cp[0]) > max(0,cp[2])*1.12+radius+12: continue
            if not full and prop.kind in ('tree','pine','marker','lamp') and d>90: continue
            selected = high if full and d<(0,75,105,125)[quality] else low
            for points, color, edges in selected:
                depth = sum(depth_of(v) for v in points)/len(points)
                if depth < -radius: continue
                faces.append((depth, points, color, d, edges))
        # Painter ordering is approximate (no Z-buffer). Static meshes are clear of the road.
        faces.sort(key=lambda f:f[0],reverse=True)
        palette = PALETTES[self.track.circuit_def['id']]
        if solid:
            for _, points, color, d, edges in faces:
                color = mix(color,palette[3],max(0.,d-115)/560.)
                self._draw_solid_poly(points,color,None,cam_params)
        else:
            seen=set()
            for _, points, color, d, edges in faces:
                col=mix(mix(color,(85,178,207),.45),BG_COLOR,max(0.,d-90)/390.)
                for a,b,edge in edges:
                    if edge not in seen:
                        seen.add(edge); self.draw_3d_line(a,b,col,cam_params,1,aa=d<110)

    def _render_car_shadow(self, car, cam_params):
        # Project a small footprint onto the banked road; avoid drawing across a remote segment.
        hint=self.track_idx if car is self.car else getattr(car,'track_idx',self.track_idx)
        idx,lat,_=self.track.project_point(car.x,car.z,hint)
        if abs(lat)>self.track.width*.5+1.5: return
        pts=[]
        c,s=trig(car.heading)
        n=4 if self._quality()<=1 else 8
        for j in range(n):
            a=j*math.tau/n; lx=math.cos(a)*1.23; lz=math.sin(a)*2.85
            x=car.x+lx*c+lz*s; z=car.z-lx*s+lz*c
            i,offset,dist=self.track.project_point(x,z,idx)
            _,_,_,_,y,_,bank=self.track.sample_at_distance(dist)
            pts.append((x,y+offset*math.sin(bank)+.035,z))
        self._draw_solid_poly(pts,(35,37,43),None,cam_params)

    def _render_pit_lane(self,cam,solid):
        """Prebuilt alternate ribbon; draw only nearby, potentially visible primitives."""
        road,walls,boxes=self.track.pit_mesh
        cx,cy,cz,*_=cam
        mx,_,mz=self.track.pit_center
        if (cx-mx)**2+(cz-mz)**2>570**2: return
        def near(q):
            x=sum(v[0] for v in q)/len(q); z=sum(v[2] for v in q)/len(q)
            if (x-cx)**2+(z-cz)**2 >= (310 if self._quality()>0 else 210)**2: return False
            cp=self._cam_space_pt((x,q[0][1],z),cam)
            return cp[2]>-15 and abs(cp[0])<max(0.,cp[2])*1.35+20
        for a,b,q in road:
            if not near(q): continue
            if solid: self._draw_solid_poly(q,(61,72,79),None,cam)
            self.draw_3d_line(q[0],q[3],HUD_CYAN,cam,1,aa=False)
            self.draw_3d_line(q[1],q[2],HUD_CYAN,cam,1,aa=False)
        for i,q in enumerate(boxes):
            if not near(q): continue
            col=HUD_AMBER if i==9 else (140,145,123)
            for a,b in zip(q,q[1:]+q[:1]): self.draw_3d_line(a,b,col,cam,2,aa=False)
        # Timing stripe on the separate lane.
        p=self.track.pit
        self.draw_3d_line(*self.track.pit_timing,KERB_WHITE,cam,2,aa=False)
        def label(text,point,col):
            pr=self._project_point_3d(point,cam)
            if pr and 3<pr[2]<105 and 4<pr[0]<self.width-4 and 4<pr[1]<self.height-4:
                surf=self.font_xs.render(text,True,col); self.screen.blit(surf,(int(pr[0]-surf.get_width()/2),int(pr[1]-surf.get_height())))
        for (x,y,z),text in zip(self.track.pit_signs,("PIT 80","EXIT")):
            if (x-cx)**2+(z-cz)**2>160**2: continue
            top=(x,y+2.5,z); self.draw_3d_line((x,y,z),top,HUD_CYAN,cam,3,aa=False)
            label(text,top,HUD_CYAN)
        for i,point in enumerate(self.track.pit_box_labels):
            label(str(i+1),point,HUD_AMBER if i==9 else HUD_DIM)
        for q in walls:
            if not near(q): continue
            if solid: self._draw_solid_poly(q,(157,163,167),None,cam)
            self.draw_3d_line(q[1],q[2],(196,202,204),cam,2,aa=False)
        # Service visual: low-cost crew/tyre silhouettes appear only while servicing.
        for car in [self.car,*self.ai_cars]:
            st=getattr(car,'strategy',None)
            if not st or st.service_remaining<=0 or (car.x-cx)**2+(car.z-cz)**2>65**2: continue
            phase=max(0.,min(1.,(2.5-st.service_remaining)/2.5))
            reach=1.52+.40*(1.-math.sin(math.pi*phase))
            for side,z in ((-1,1.6),(1,1.6),(-1,-1.6),(1,-1.6)):
                a=self._transform_local_3d(car.x,car.y,car.z,car.heading,0.,0.,(side*reach,.1,z))
                b=(a[0],a[1]+(.82 if self._quality()==0 else 1.15),a[2])
                self.draw_3d_line(a,b,wk.COLORS[st.next_compound],cam,4,aa=False)
                if self._quality()>0:
                    self.draw_3d_line(b,(b[0],b[1]+.26,b[2]),(210,218,220),cam,5,aa=False)
                    hand=self._transform_local_3d(car.x,car.y,car.z,car.heading,0.,0.,(side*(reach-.42),.52,z))
                    self.draw_3d_line(b,hand,(228,174,76),cam,3,aa=False)

    def _road_decoration(self, i, cam_params, solid):
        # Edge stripes and repeated braking/speed references; no extra physical road width.
        track=self.track; half=track.width*.5; j=(i+1)%len(track.points)
        def point(k,lat,up=.045):
            p=track.points[k]+track.normals[k]*lat*math.cos(float(track.bank_angles[k]))
            return (p[0],track.surface_height_at(k,lat)+up,p[1])
        col=(196,195,177) if solid else (36,136,151)
        for side in (-1,1):
            if self._quality()==0 and i%2: continue
            a=side*(half-.27); b=side*(half-.48)
            if solid: self._draw_solid_quad(point(i,a),point(i,b),point(j,b),point(j,a),col,None,cam_params)
            elif i%2==0: self.draw_3d_line(point(i,a),point(j,a),col,cam_params,1)
        if getattr(track,'weekend_mode','CLASSIC')!='CLASSIC' and not track.pit:
            dist=float(track.cum_dist[i])
            if wk.PIT_START<=dist<=wk.PIT_END:
                paint=(65,185,220) if solid else (40,220,255)
                if solid: self._draw_solid_quad(point(i,4.9,.055),point(i,8.,.055),point(j,8.,.055),point(j,4.9,.055),(48,65,75),None,cam_params)
                self.draw_3d_line(point(i,wk.PIT_EDGE,.08),point(j,wk.PIT_EDGE,.08),paint,cam_params,2)
                if dist<=wk.PIT_BOX<dist+float(track.segment_lengths[i]):
                    def baypt(d,lat):
                        k,p,n,_,y,_,bank=track.sample_at_distance(d)
                        return (p[0]+n[0]*lat*math.cos(bank),y+lat*math.sin(bank)+.10,p[1]+n[1]*lat*math.cos(bank))
                    corners=[baypt(d,l) for d,l in ((wk.PIT_BOX-4,5.),(wk.PIT_BOX-4,7.8),(wk.PIT_BOX+4,7.8),(wk.PIT_BOX+4,5.))]
                    for a,b in zip(corners,corners[1:]+corners[:1]): self.draw_3d_line(a,b,HUD_AMBER,cam_params,3)
                elif any(abs(dist-(75.+k*22))<track.avg_step/2 for k in range(5)):
                    self.draw_3d_line(point(i,5.,.1),point(i,7.8,.1),paint,cam_params,2)
        if i==0:
            # Eight checkered cells across the start/finish line.
            idx,p,nrm,heading,y,_,bank=track.sample_at_distance(0)
            t=track.tangents[idx]
            for k in range(10):
                a=-half+2*half*k/10; b=-half+2*half*(k+1)/10
                q1=point(0,a,.065); q2=point(0,b,.065)
                q3=(q2[0]+t[0]*.8,q2[1],q2[2]+t[1]*.8); q4=(q1[0]+t[0]*.8,q1[1],q1[2]+t[1]*.8)
                if solid: self._draw_solid_quad(q1,q2,q3,q4,(235,235,225) if k%2==0 else (33,35,41),None,cam_params)
                elif k%2==0: self.draw_3d_line(q1,q2,HUD_CYAN,cam_params,2)
        # Align paint with the actual 20-car grid (18+11*slot metres behind line).
        lo=float(track.cum_dist[i]); hi=lo+float(track.segment_lengths[i])
        if lo<track.total_length-235.: return
        for slot in range(20):
            dist=track.total_length-(18.+slot*11.+2.9)
            if not lo<=dist<hi: continue
            _,p,nrm,yaw,y,_,bank=track.sample_at_distance(dist)
            lane=-3.4 if slot%2==0 else 3.4
            def gridpt(lat,forward=0.):
                return (p[0]+nrm[0]*lat*math.cos(bank)+math.sin(yaw)*forward,
                        y+lat*math.sin(bank)+.05,
                        p[1]+nrm[1]*lat*math.cos(bank)+math.cos(yaw)*forward)
            q1,q2=gridpt(lane-1.2),gridpt(lane+1.2)
            self.draw_3d_line(q1,q2,col,cam_params,2,aa=False)
            for sign,q in ((-1,q1),(1,q2)):
                self.draw_3d_line(q,gridpt(lane+sign*1.2,2.1),col,cam_params,1,aa=False)

    def render_world(self):
        # Never retain camera-space vertices across frames, camera changes or errors.
        self._frame_vertices = {}
        self._frame_camera = None
        try:
            return self._render_world_scaled()
        finally:
            self._frame_vertices = None
            self._frame_camera = None

    def _render_world_scaled(self):
        # Render only the 3D scene at a smaller pixel budget. Menus, cockpit
        # instrumentation and HUD retain the display resolution. Optional on SDL only.
        scale_idx=getattr(self,'render_scale_idx',0)
        scale=(.75 if self._quality()==0 else 1.) if scale_idx==0 else (1.,1.,.75,.5)[scale_idx]
        target=self.screen; width,height=self.width,self.height
        self._perf_scale=1.
        if scale>=1. or not isinstance(getattr(pygame,'Surface',None),type) or not isinstance(target,pygame.Surface):
            return self._render_world_impl()
        size=(max(1,round(width*scale)),max(1,round(height*scale)))
        try:
            if getattr(self,'_scene_buffer_key',None)!=(size,target.get_bitsize(),target.get_masks()):
                self._scene_buffer=pygame.Surface(size).convert(target)
                self._scene_buffer_key=(size,target.get_bitsize(),target.get_masks())
        except (pygame.error,ValueError):
            return self._render_world_impl()
        self._perf_scale=scale
        self.screen=self._scene_buffer; self.width,self.height=size; self._scaled_scene=True
        try: self._render_world_impl()
        finally:
            self.screen=target; self.width,self.height=width,height; self._scaled_scene=False
        try: pygame.transform.scale(self._scene_buffer,(width,height),target)
        except (pygame.error,ValueError): target.blit(pygame.transform.scale(self._scene_buffer,(width,height)),(0,0))
        if self.camera_mode==2 and self.session_mode_idx!=4: self.render_f1_cockpit_overlay()

    def _render_world_impl(self):
        is_gp1_solid = (self.render_mode_idx == 1)

        fwd_x = math.sin(self.car.heading)
        fwd_z = math.cos(self.car.heading)
        tv=self.camera_mode==3 or self.session_mode_idx==4
        render_idx=self.track_idx
        if tv:
            target=self._tv_target()
            dist=target.dist_along if target is not self.car else self.dist_along
            render_idx=int(dist/self.track.avg_step)%len(self.track.points)
            cam_x,cam_y,cam_z=camera_anchor(self.track,dist,getattr(self,'tv_style',0))
            if self.track.pit and getattr(getattr(target,'strategy',None),'service_remaining',0.)>0:
                cam_x,cam_y,cam_z=self.track.pit.point(self.track,dist+13.,-9.1,5.8)
            dx,dz=target.x-cam_x,target.z-cam_z
            cam_yaw=math.atan2(dx,dz); cam_pitch=math.atan2(cam_y-target.y-.5,max(1.,math.hypot(dx,dz)))
        elif self.camera_mode == 0:
            cam_x = self.cam_x_smooth
            cam_y = self.cam_y_smooth
            cam_z = self.cam_z_smooth
            cam_yaw = self.cam_yaw_smooth
            cam_pitch = self.cam_pitch_smooth
        elif self.camera_mode == 1:
            cam_x = self.car.x + fwd_x * 0.30
            cam_y = self.car.y + 0.76
            cam_z = self.car.z + fwd_z * 0.30
            cam_yaw = self.car.heading
            cam_pitch = self.car.pitch - 0.03
        else:
            # Mode 2: Full F1 Driver Eye-Level Cockpit View (slightly higher & pitched toward road + front wing)
            cam_x = self.car.x + fwd_x * 0.16
            cam_y = self.car.y + 0.86
            cam_z = self.car.z + fwd_z * 0.16
            cam_yaw = self.car.heading
            cam_pitch = self.car.pitch - 0.065

        cam_params = (cam_x, cam_y, cam_z, cam_yaw, cam_pitch)
        self._last_render_camera=cam_params
        frame_start=time.perf_counter()

        # 1. Sky, Ground & Horizon Mountains (DOS GP1 Solid vs Pure Wireframe)
        horizon_y = int(self.height * 0.48 + math.tan(-cam_pitch) * (self._focal()))
        palette = PALETTES[self.track.circuit_def['id']]
        wet=getattr(self.track,"wetness",0.)
        cam_in=False
        if self.track.circuit_def['id']=='ADRIATIC':
            _,cam_lat,cam_dist=self.track.project_point(cam_x,cam_z,render_idx)
            cam_in=in_tunnel(self.track,cam_dist,cam_lat)
        if cam_in: palette=tuple(mix(c,(37,39,40),.72) for c in palette)
        if wet: palette=tuple(mix(c,(55,67,80),wet*.65) for c in palette)
        horizon_y = max(-self.height,min(self.height*2,horizon_y))
        if is_gp1_solid:
            self.screen.fill(palette[2])
            sky_h=max(0,min(self.height,horizon_y))
            for y in range(0,sky_h,12):
                pygame.draw.rect(self.screen,mix(palette[0],palette[1],y/max(1,horizon_y)),(0,y,self.width,min(12,sky_h-y)))
        else:
            self.screen.fill(BG_COLOR)
        if self.track.circuit_def['id']=='VEGAS' and horizon_y>15:
            # Stable star field, slowly panning with heading (no simulation RNG).
            for j in range(45):
                x=int((j*173.31-cam_yaw*self.width*.65)%self.width)
                y=8+(j*67)%max(1,min(self.height,horizon_y)-9)
                pygame.draw.circle(self.screen,(140,143,171) if is_gp1_solid else (70,94,121),(x,y),1)

        pygame.draw.line(self.screen, (20, 60, 80), (0, horizon_y), (self.width, horizon_y), 1)

        n_peaks = 36
        for i in range(n_peaks):
            ang1 = (2.0 * math.pi * i) / n_peaks - cam_yaw
            ang2 = (2.0 * math.pi * (i + 1)) / n_peaks - cam_yaw
            ang1 = (ang1 + math.pi) % (2.0 * math.pi) - math.pi
            ang2 = (ang2 + math.pi) % (2.0 * math.pi) - math.pi
            if abs(ang1) < 1.2 and abs(ang2) < 1.2:
                fov = self._focal()
                x1 = self.width * 0.5 + math.tan(ang1) * fov
                x2 = self.width * 0.5 + math.tan(ang2) * fov
                h1 = 22 + 28 * abs(math.sin(i * 1.7 + 0.4))
                h2 = 22 + 28 * abs(math.sin((i + 1) * 1.7 + 0.4))
                if is_gp1_solid:
                    m_col = palette[3]
                    pygame.draw.polygon(self.screen, m_col, [(x1, horizon_y), (x1, horizon_y - h1), (x2, horizon_y - h2), (x2, horizon_y)])
                else:
                    pygame.draw.aaline(self.screen, MOUNTAIN_COLOR, (x1, horizon_y - h1), (x2, horizon_y - h2))

        # 2. 3D Track Ribbon with Elevation, Lateral Banking & Horizon Occlusion Culling
        n_nodes = len(self.track.points)
        half_w = self.track.width * 0.5
        render_ahead = 78 if is_gp1_solid else 105
        render_behind = 62 if tv else (6 if is_gp1_solid else 8)
        quality=self._quality()
        if quality==0:
            render_ahead=min(render_ahead,52); render_behind=min(render_behind,42)
        elif quality==1:
            render_ahead=min(render_ahead,68); render_behind=min(render_behind,54)
        crest_horizon_sy = float(self.height + 500)
        solid_segments = []
        raised_geometry = []
        def raised_line(*args):
            if is_gp1_solid: raised_geometry.append((self.draw_3d_line,args))
            else: self.draw_3d_line(*args)
        def raised_quad(*args):
            raised_geometry.append((self._draw_solid_quad,args))

        # Track ribbon geometry is immutable for the life of a Track.
        # Store the original scalar calculations once; no changes to banking,
        # physical road widths, culling, painter order or LOD.
        ribbon = getattr(self.track, '_render_ribbon', None)
        if ribbon is None:
            ribbon = []
            for p,n,y,b in zip(self.track.points,self.track.normals,self.track.elevations,self.track.bank_angles):
                y,b=float(y),float(b)
                dy=half_w*math.sin(b); dx=math.cos(b)
                l=(p[0]-n[0]*half_w*dx,y-dy,p[1]-n[1]*half_w*dx)
                r=(p[0]+n[0]*half_w*dx,y+dy,p[1]+n[1]*half_w*dx)
                ribbon.append((y,b,dx,l,r))
            self.track._render_ribbon = tuple(ribbon)
            ribbon = self.track._render_ribbon

        for offset in range(-render_behind, render_ahead):
            i = (render_idx + offset) % n_nodes
            nxt = (i + 1) % n_nodes
            p1,n1 = self.track.points[i],self.track.normals[i]
            p2,n2 = self.track.points[nxt],self.track.normals[nxt]
            y1,b1,dx_scale1,l1,r1 = ribbon[i]
            y2,b2,dx_scale2,l2,r2 = ribbon[nxt]

            # Classic 90s horizon occlusion: cull segments hidden behind a blind hilltop crest
            if offset > 4 and not tv:
                c_mid = ((l1[0] + r1[0]) * 0.5, (l1[1] + r1[1]) * 0.5, (l1[2] + r1[2]) * 0.5)
                sy_mid = self._project_screen_y(c_mid, cam_params)
                if sy_mid is not None:
                    if sy_mid > crest_horizon_sy + 26.0:
                        continue
                    if sy_mid < crest_horizon_sy:
                        crest_horizon_sy = sy_mid

            self.draw_3d_line(l1, l2, TRACK_EDGE_COLOR, cam_params, 2)
            self.draw_3d_line(r1, r2, TRACK_EDGE_COLOR, cam_params, 2)

            # Left & Right 3D Street Fences / Catch-Fence Barriers on Street Circuits
            if self.track.has_street_fences:
                wall_off = half_w + 1.55
                left1=.7-self.track.pit.street_left(float(self.track.cum_dist[i])) if self.track.pit else wall_off
                left2=.7-self.track.pit.street_left(float(self.track.cum_dist[nxt])) if self.track.pit else wall_off
                wl1 = (p1[0] - n1[0] * left1 * dx_scale1, y1 - left1 * math.sin(b1), p1[1] - n1[1] * left1 * dx_scale1)
                wl2 = (p2[0] - n2[0] * left2 * dx_scale2, y2 - left2 * math.sin(b2), p2[1] - n2[1] * left2 * dx_scale2)
                wr1 = (p1[0] + n1[0] * wall_off * dx_scale1, y1 + wall_off * math.sin(b1), p1[1] + n1[1] * wall_off * dx_scale1)
                wr2 = (p2[0] + n2[0] * wall_off * dx_scale2, y2 + wall_off * math.sin(b2), p2[1] + n2[1] * wall_off * dx_scale2)

                if is_gp1_solid:
                    raised_quad(
                        wl1, (wl1[0], wl1[1] + 1.15, wl1[2]),
                        (wl2[0], wl2[1] + 1.15, wl2[2]), wl2,
                        (26, 52, 68), (55, 130, 165), cam_params
                    )
                    raised_quad(
                        wr1, (wr1[0], wr1[1] + 1.15, wr1[2]),
                        (wr2[0], wr2[1] + 1.15, wr2[2]), wr2,
                        (26, 52, 68), (55, 130, 165), cam_params
                    )

                # Concrete SAFER barrier top rail (1.15m) + upper debris catch-fence rail (2.55m)
                wall_col = (146,155,163) if self.track.circuit_revision else (55,130,165)
                fence_top_col = (130,143,151) if self.track.circuit_revision else HUD_AMBER if (i % 6 < 3) else (0,195,220)
                raised_line((wl1[0], wl1[1] + 1.15, wl1[2]), (wl2[0], wl2[1] + 1.15, wl2[2]), wall_col, cam_params, 2)
                raised_line((wr1[0], wr1[1] + 1.15, wr1[2]), (wr2[0], wr2[1] + 1.15, wr2[2]), wall_col, cam_params, 2)
                raised_line((wl1[0], wl1[1] + 2.55, wl1[2]), (wl2[0], wl2[1] + 2.55, wl2[2]), fence_top_col, cam_params, 1)
                raised_line((wr1[0], wr1[1] + 2.55, wr1[2]), (wr2[0], wr2[1] + 2.55, wr2[2]), fence_top_col, cam_params, 1)

                # Vertical fence stanchions every 10 meters (2 nodes)
                if i % 2 == 0:
                    raised_line(wl1, (wl1[0], wl1[1] + 2.55, wl1[2]), wall_col, cam_params, 1)
                    raised_line(wr1, (wr1[0], wr1[1] + 2.55, wr1[2]), wall_col, cam_params, 1)

            safety=self.track.safety
            if safety and not self.track.has_street_fences:
                for col in (0,1):
                    pair=(safety.low_walls if quality==0 else safety.walls).get((i,col))
                    if pair is None: continue
                    a,b=pair
                    if (a[0]-cam_x)**2+(a[2]-cam_z)**2>(145 if quality==0 else 270)**2:continue
                    top_a=(a[0],a[1]+1.05,a[2]);top_b=(b[0],b[1]+1.05,b[2])
                    if is_gp1_solid: raised_quad(a,top_a,top_b,b,cd.BARRIER,None,cam_params)
                    else: raised_line(top_a,top_b,cd.BARRIER,cam_params,1,False)
                    if i% (4 if quality==0 else 2)==0:
                        fence=(a[0],a[1]+2.3,a[2]);raised_line(top_a,fence,cd.BARRIER,cam_params,1,False)
                        if quality>=1: raised_line(fence,(b[0],b[1]+2.3,b[2]),cd.BARRIER,cam_params,1,False)
                    if not is_gp1_solid and i%2==0:
                        sign=-1 if col==0 else 1
                        self.draw_3d_line(cd.vertex(self.track,i,sign*safety.asphalt[i,col],.02),cd.vertex(self.track,nxt,sign*safety.asphalt[nxt,col],.02),(112,133,144),cam_params,1,aa=False)
            if abs(self.track.curvatures[i]) > 0.0055:
                k_col = KERB_RED if (i % 2 == 0) else KERB_WHITE
                kw1 = (half_w + 0.7) * dx_scale1
                kw2 = (half_w + 0.7) * dx_scale2
                kdy1 = (half_w + 0.7) * math.sin(b1) + 0.02
                kdy2 = (half_w + 0.7) * math.sin(b2) + 0.02
                kl1 = (p1[0] - n1[0] * kw1, y1 - kdy1 + 0.04, p1[1] - n1[1] * kw1)
                kl2 = (p2[0] - n2[0] * kw2, y2 - kdy2 + 0.04, p2[1] - n2[1] * kw2)
                kr1 = (p1[0] + n1[0] * kw1, y1 + kdy1, p1[1] + n1[1] * kw1)
                kr2 = (p2[0] + n2[0] * kw2, y2 + kdy2, p2[1] + n2[1] * kw2)
                self.draw_3d_line(kl1, kl2, k_col, cam_params, 2)
                self.draw_3d_line(kr1, kr2, k_col, cam_params, 2)

            if self.car.assist_racing_line:
                if i % 2 == 0:
                    il1 = self.track.ideal_line[i]
                    il2 = self.track.ideal_line[nxt]
                    iy1 = self.track.surface_height_at(i, float(self.track.ideal_lat_offsets[i])) + 0.02
                    iy2 = self.track.surface_height_at(nxt, float(self.track.ideal_lat_offsets[nxt])) + 0.02
                    line_col = self.track.ideal_colors[i]
                    self.draw_3d_line((il1[0], iy1, il1[1]), (il2[0], iy2, il2[1]), line_col, cam_params, 2)
            else:
                if i % 3 == 0:
                    c1 = (p1[0], y1 + 0.01, p1[1])
                    c2 = (p2[0], y2 + 0.01, p2[1])
                    self.draw_3d_line(c1, c2, TRACK_CENTER_COLOR, cam_params, 1)

            if (not is_gp1_solid) and (i % 8 == 0):
                self.draw_3d_line(l1, r1, GRID_COLOR, cam_params, 1)

            if not is_gp1_solid:
                self._road_decoration(i,cam_params,False)
            if is_gp1_solid:
                dist_s = math.hypot((p1[0] + p2[0]) * 0.5 - cam_x, (p1[1] + p2[1]) * 0.5 - cam_z)
                solid_segments.append((dist_s, i, l1, r1, l2, r2, dx_scale1, dx_scale2, y1, y2, b1, b2))

            if i == 0:
                gl_top = (l1[0], l1[1] + 5.2, l1[2])
                gr_top = (r1[0], r1[1] + 5.2, r1[2])
                if is_gp1_solid:
                    beam_col=(89,106,123)
                    raised_quad(gl_top,gr_top,(gr_top[0],gr_top[1]+.55,gr_top[2]),(gl_top[0],gl_top[1]+.55,gl_top[2]),beam_col,None,cam_params)
                raised_line(l1, gl_top, HUD_AMBER, cam_params, 2)
                raised_line(r1, gr_top, HUD_AMBER, cam_params, 2)
                raised_line(gl_top, gr_top, HUD_AMBER, cam_params, 2)
                if not is_gp1_solid: raised_line(l1, r1, KERB_WHITE, cam_params, 2)

                for pod in range(5):
                    frac = 0.25 + pod * 0.125
                    px = l1[0] + (r1[0] - l1[0]) * frac
                    py = l1[1] + (r1[1] - l1[1]) * frac
                    pz = l1[2] + (r1[2] - l1[2]) * frac
                    pod_col = HUD_RED if (not self.race_started and pod < self.red_lights_lit) else (45, 65, 80)
                    raised_line((px, py + 5.2, pz), (px, py + 4.65, pz), pod_col, cam_params, 2)

        # 2b. GP1 SOLID Mode: Back-to-Front Filled Tarmac & Kerb Polygons
        if is_gp1_solid and solid_segments:
            solid_segments.sort(key=lambda item: self._cam_space_pt(tuple((a+b)/2 for a,b in zip(item[2],item[5])),cam_params)[2], reverse=True)
            # Adriatic: stylised waterfront only on the isolated long start straight.
            if self.track.circuit_def['id']=='ADRIATIC':
                for _,i,*_rest in solid_segments:
                    j=(i+1)%n_nodes; d=float(self.track.cum_dist[i])
                    if d<340 or d>self.track.total_length-310:
                        def coast(k,l):
                            p=self.track.points[k]+self.track.normals[k]*l
                            return (p[0],float(self.track.elevations[k])-.65,p[1])
                        self._draw_solid_quad(coast(i,32 if self.track.safety else 20),coast(i,105),coast(j,105),coast(j,32 if self.track.safety else 20), (31,114,160) if i%4 else (37,127,173),None,cam_params)
            # Surface skirts follow elevation; draw before tarmac so they cannot cover the racing line.
            for _, i, l1, r1, l2, r2, *_ in solid_segments:
                j=(i+1)%n_nodes
                for sign,edge1,edge2 in ((-1,l1,l2),(1,r1,r2)):
                    safety=self.track.safety
                    if safety and not self.track.has_street_fences:
                        col=0 if sign<0 else 1
                        bands=safety.bands.get((i,col))
                        if bands:
                            self._draw_solid_quad(*bands[0],cd.ASPHALT,None,cam_params)
                            if bands[1]: self._draw_solid_quad(*bands[1],cd.GRAVEL,None,cam_params)
                        continue
                    shoulder=3.2 if self.track.has_street_fences else 10.5
                    def outer(k):
                        pp=self.track.points[k]+self.track.normals[k]*sign*(half_w+shoulder)
                        return (pp[0],float(self.track.elevations[k])-.18,pp[1])
                    shoulder_col=mix(palette[2],palette[4],.30 if self.track.has_street_fences else .12)
                    if i%2: shoulder_col=mix(shoulder_col,(0,0,0),.045)
                    self._draw_solid_quad(edge1,outer(i),outer(j),edge2,shoulder_col,None,cam_params)
            for dist_s, idx_s, sl1, sr1, sl2, sr2, ds1, ds2, sy1, sy2, sb1, sb2 in solid_segments:
                fade = max(0.45, min(1.0, 1.05 - dist_s / 440.0))
                road_col = mix(self._shade_color(palette[4],1.0 if idx_s%4<2 else .95),palette[3],max(0.,dist_s-100)/750.)
                self._draw_solid_quad(sl1, sr1, sr2, sl2, road_col, None, cam_params)
                self._road_decoration(idx_s,cam_params,True)
                if abs(self.track.curvatures[idx_s]) > 0.0055:
                    k_base = KERB_RED if (idx_s % 2 == 0) else KERB_WHITE
                    k_col = self._shade_color(k_base, 0.72 * fade)
                    kw1 = (half_w + 0.7) * ds1
                    kw2 = (half_w + 0.7) * ds2
                    kdy1 = (half_w + 0.7) * math.sin(sb1) + 0.03
                    kdy2 = (half_w + 0.7) * math.sin(sb2) + 0.03
                    p_s1 = self.track.points[idx_s]
                    n_s1 = self.track.normals[idx_s]
                    p_s2 = self.track.points[(idx_s + 1) % n_nodes]
                    n_s2 = self.track.normals[(idx_s + 1) % n_nodes]
                    self._draw_solid_quad(
                        (p_s1[0] - n_s1[0] * half_w * ds1, sy1 - half_w * math.sin(sb1) + 0.02, p_s1[1] - n_s1[1] * half_w * ds1),
                        (p_s1[0] - n_s1[0] * kw1, sy1 - kdy1, p_s1[1] - n_s1[1] * kw1),
                        (p_s2[0] - n_s2[0] * kw2, sy2 - kdy2, p_s2[1] - n_s2[1] * kw2),
                        (p_s2[0] - n_s2[0] * half_w * ds2, sy2 - half_w * math.sin(sb2) + 0.02, p_s2[1] - n_s2[1] * half_w * ds2),
                        k_col, None, cam_params
                    )
                    self._draw_solid_quad(
                        (p_s1[0] + n_s1[0] * half_w * ds1, sy1 + half_w * math.sin(sb1) + 0.02, p_s1[1] + n_s1[1] * half_w * ds1),
                        (p_s1[0] + n_s1[0] * kw1, sy1 + kdy1, p_s1[1] + n_s1[1] * kw1),
                        (p_s2[0] + n_s2[0] * kw2, sy2 + kdy2, p_s2[1] + n_s2[1] * kw2),
                        (p_s2[0] + n_s2[0] * half_w * ds2, sy2 + half_w * math.sin(sb2) + 0.02, p_s2[1] + n_s2[1] * half_w * ds2),
                        k_col, None, cam_params
                    )
                if self.car.assist_racing_line and (idx_s % 2 == 0):
                    nxt_s = (idx_s + 1) % n_nodes
                    lat1 = float(self.track.ideal_lat_offsets[idx_s])
                    lat2 = float(self.track.ideal_lat_offsets[nxt_s])
                    il1 = self.track.ideal_line[idx_s]
                    il2 = self.track.ideal_line[nxt_s]
                    iy1 = self.track.surface_height_at(idx_s, lat1) + 0.03
                    iy2 = self.track.surface_height_at(nxt_s, lat2) + 0.03
                    t1_v = self.track.normals[idx_s]
                    t2_v = self.track.normals[nxt_s]
                    hw_line = 0.42
                    l_col = self._shade_color(self.track.ideal_colors[idx_s], 0.95 * fade)
                    self._draw_solid_quad(
                        (il1[0] - t1_v[0] * hw_line, iy1, il1[1] - t1_v[1] * hw_line),
                        (il1[0] + t1_v[0] * hw_line, iy1, il1[1] + t1_v[1] * hw_line),
                        (il2[0] + t2_v[0] * hw_line, iy2, il2[1] + t2_v[1] * hw_line),
                        (il2[0] - t2_v[0] * hw_line, iy2, il2[1] - t2_v[1] * hw_line),
                        l_col, None, cam_params
                    )

        if self.track.pit: self._render_pit_lane(cam_params,is_gp1_solid)

        # 3. Raised road furniture and cached scenery. Back-to-front within each pass.
        scenery_start=time.perf_counter()
        self._render_scenery(cam_params,is_gp1_solid)
        if self.track.circuit_def['id']=='ADRIATIC':
            if not hasattr(self.track,'_tunnel_mesh'): self.track._tunnel_mesh=tunnel_faces(self.track)
            faces=[(sum(self._cam_space_pt(p,cam_params)[2] for p in pts)/len(pts),pts,col) for pts,col in self.track._tunnel_mesh if math.hypot(pts[0][0]-cam_x,pts[0][2]-cam_z)<300]
            for _,pts,col in sorted(faces,key=lambda f:f[0],reverse=True):
                if is_gp1_solid: self._draw_solid_poly(pts,col,None,cam_params)
                else:
                    for a,b in zip(pts,pts[1:]+pts[:1]): self.draw_3d_line(a,b,mix(col,(100,196,225),.45),cam_params,1)

        if raised_geometry:
            raised_geometry.sort(key=lambda item: self._cam_space_pt(item[1][0],cam_params)[2],reverse=True)
            for draw,args in raised_geometry: draw(*args)

        for s_pos, s_y, s_tang, s_nrm, s_type, s_dir, s_col in self.track.turn_signs:
            if math.hypot(s_pos[0] - cam_x, s_pos[1] - cam_z) > 380:
                continue
            if self.track.circuit_revision:
                cp=self._cam_space_pt((s_pos[0],s_y+1.,s_pos[1]),cam_params)
                if cp[2]<-3. or abs(cp[0])>max(0.,cp[2])*1.3+5.: continue
            self._draw_3d_turn_sign(s_pos, s_y, s_tang, s_nrm, s_type, s_dir, s_col, cam_params)

        # 4. Car shadows on the banked road and far-to-near opponent meshes.
        cars_start=time.perf_counter()
        self._perf_track=(scenery_start-frame_start)*1000
        self._perf_scenery=(cars_start-scenery_start)*1000
        focal=self._focal()
        visible=[a for a in self.ai_cars if not a.finished and visible_sphere(self._cam_space_pt((a.x,a.y,a.z),cam_params),focal,self.width,self.height)]
        if is_gp1_solid:
            for car in [*visible, *([] if self.session_mode_idx==4 else [self.car])]:
                if getattr(car,'finished',False): continue
                if math.hypot(car.x-cam_x,car.z-cam_z)<(25,50,80,100)[self._quality()]:
                    self._render_car_shadow(car,cam_params)
        for ai in sorted(visible,key=lambda a:self._cam_space_pt((a.x,a.y,a.z),cam_params)[2],reverse=True):
            if ai.finished: continue
            dist_to_cam = math.hypot(ai.x - cam_x, ai.z - cam_z)
            if dist_to_cam > 520.0:
                continue

            shape=team_for(ai.tag)[4]
            def ai_world(pt, _ai=ai):
                return self._transform_local_3d(_ai.x, _ai.y, _ai.z, _ai.heading, _ai.pitch, _ai.roll, shape_point(pt,shape))

            if is_gp1_solid:
                self._render_gp1_car_solid(
                    ai.x, ai.y, ai.z, ai.heading, ai.pitch, ai.roll,
                    ai.primary_col, ai.accent_col, dist_to_cam, cam_params, steer_angle=0.0, x_mode=ai.x_mode_active, compound=ai.strategy.compound if ai.strategy else None, braking=wet>.2 or (ai.strategy is not None and ai.strategy.service_remaining>0), shape=shape, wheel_phase=ai.dist_along/.34
                )
            elif lod(dist_to_cam,self._quality())>=2:
                for a, b in SHARED_LOD:
                    self.draw_3d_line(ai_world(a), ai_world(b), vector_color(ai.primary_col), cam_params, 1)
            else:
                for a, b in SHARED_CHASSIS:
                    self.draw_3d_line(ai_world(a), ai_world(b), vector_color(ai.primary_col), cam_params, 1)
                if lod(dist_to_cam,self._quality())==0:
                    self._render_car_details(ai_world,cam_params,False,ai.primary_col,ai.accent_col,wet>.2,shape)
                    flap=aero_flap(ai.x_mode_active)
                    for a,b in zip(flap,flap[1:]+flap[:1]): self.draw_3d_line(ai_world(a),ai_world(b),X_MODE_COLOR if ai.x_mode_active else vector_color(ai.accent_col),cam_params,2)
                for a, b in SHARED_ACCENT:
                    self.draw_3d_line(ai_world(a), ai_world(b), vector_color(ai.accent_col), cam_params, 2)
                for wx_off, wz_off in ((-0.78, 1.50), (0.78, 1.50), (-0.78, -1.60), (0.78, -1.60)):
                    for a, b in self.car.get_wheel_edges(wx_off, wz_off, 0.0, 10 if self._quality()>=2 else 6):
                        self.draw_3d_line(self._transform_local_3d(ai.x,ai.y,ai.z,ai.heading,ai.pitch,ai.roll,a), self._transform_local_3d(ai.x,ai.y,ai.z,ai.heading,ai.pitch,ai.roll,b), wk.COLORS[ai.strategy.compound] if ai.strategy else CAR_WHEEL_COLOR, cam_params, 1)

            self._render_rear_number(ai,ai.car_id,cam_params,ai_world,shape)

        # 5. Player 3D Wireframe 2026 F1 Car + Driver Helmet (tilted with slope pitch & banking roll)
        def to_world(pt):
            return self._transform_local_3d(
                self.car.x, self.car.y, self.car.z,
                self.car.heading, self.car.pitch, self.car.roll, damaged_point(shape_point(pt,self._player_shape()),self.car.damage_pct)
            )

        if self.session_mode_idx!=4:
            main_col = HUD_RED if (self.car.impact_flash > 0.0 or self.car.crashed_out) else self._livery()[1]
            if is_gp1_solid and self.camera_mode in (0,3):
                self._render_gp1_car_solid(
                    self.car.x, self.car.y, self.car.z, self.car.heading, self.car.pitch, self.car.roll,
                    main_col, self._livery()[2], math.hypot(self.car.x-cam_x,self.car.z-cam_z), cam_params, steer_angle=self.car.steer_angle, x_mode=self.car.x_mode_active, compound=self.car.strategy.compound if self.car.strategy else None, braking=self.car.pedal_brake>.15 or wet>.2, damage=self.car.damage_pct, shape=self._player_shape(), wheel_phase=self.dist_along/.34
                )
            elif is_gp1_solid:
                # Mode 1 (Halo Cam) & Mode 2 (F1 Cockpit) in GP1 SOLID mode: solid nose, front wing & solid front wheels!
                top_c = self._shade_color(main_col, 0.68)
                side_c = self._shade_color(main_col, 0.44)
                wing_c = self._shade_color(self._livery()[2], 0.66)
                flap_c = self._shade_color(X_MODE_COLOR if self.car.x_mode_active else self._livery()[2], 0.78)
                out_c = (12, 20, 28)

                self._draw_solid_quad(
                    to_world((-0.25, 0.52, 0.72)), to_world((0.25, 0.52, 0.72)),
                    to_world((0.14, 0.32, 1.82)), to_world((-0.14, 0.32, 1.82)),
                    top_c, out_c, cam_params
                )
                self._draw_solid_quad(
                    to_world((-0.14, 0.32, 1.82)), to_world((0.14, 0.32, 1.82)),
                    to_world((0.06, 0.22, 2.65)), to_world((-0.06, 0.22, 2.65)),
                    top_c, out_c, cam_params
                )
                self._draw_solid_quad(
                    to_world((-0.25, 0.52, 0.72)), to_world((-0.14, 0.32, 1.82)),
                    to_world((-0.14, 0.16, 1.82)), to_world((-0.25, 0.16, 0.72)),
                    side_c, out_c, cam_params
                )
                self._draw_solid_quad(
                    to_world((0.14, 0.32, 1.82)), to_world((0.25, 0.52, 0.72)),
                    to_world((0.25, 0.16, 0.72)), to_world((0.14, 0.16, 1.82)),
                    side_c, out_c, cam_params
                )
                self._draw_solid_quad(
                    to_world((-0.88, 0.14, 2.18)), to_world((0.88, 0.14, 2.18)),
                    to_world((0.88, 0.12, 2.50)), to_world((-0.88, 0.12, 2.50)),
                    wing_c, out_c, cam_params
                )
                fy = 0.16 if self.car.x_mode_active else 0.22
                fz = 2.34 if self.car.x_mode_active else 2.28
                self._draw_solid_quad(
                    to_world((-0.86, fy, fz)), to_world((0.86, fy, fz)),
                    to_world((0.86, fy - 0.02, fz + 0.14)), to_world((-0.86, fy - 0.02, fz + 0.14)),
                    flap_c, out_c, cam_params
                )
                self._render_gp1_solid_wheels(
                    self.car.x, self.car.y, self.car.z, self.car.heading, self.car.pitch, self.car.roll,
                    cam_params, steer_angle=self.car.steer_angle, front_only=True, compound=self.car.strategy.compound if self.car.strategy else None, wheel_phase=self.dist_along/.34
                )
            else:
                if self.camera_mode != 2:
                    if self.camera_mode in (0,3): self._render_car_details(to_world,cam_params,False,main_col,self._livery()[2],self.car.pedal_brake>.15 or wet>.2,self._player_shape())
                    for a, b in self.car.chassis_edges:
                        self.draw_3d_line(to_world(a), to_world(b), vector_color(main_col), cam_params, 1)
                    for a, b in self.car.accent_edges:
                        self.draw_3d_line(to_world(a), to_world(b), vector_color(self._livery()[2]), cam_params, 2)
                else:
                    for a, b in self.car.chassis_edges:
                        if a[2] > 0.55 and b[2] > 0.55:
                            self.draw_3d_line(to_world(a), to_world(b), vector_color(main_col), cam_params, 1)
                    for a, b in self.car.accent_edges:
                        if a[2] > 0.55 and b[2] > 0.55:
                            self.draw_3d_line(to_world(a), to_world(b), vector_color(self._livery()[2]), cam_params, 2)
                    self.draw_3d_line(to_world((-0.15, 0.32, 1.80)), to_world((0.0, 0.22, 2.65)), HUD_CYAN, cam_params, 2)
                    self.draw_3d_line(to_world((0.15, 0.32, 1.80)), to_world((0.0, 0.22, 2.65)), HUD_CYAN, cam_params, 2)

                if self.camera_mode in (0,3):
                    head_tilt = self.car.steer_angle * 0.25

                    def to_world_helmet(pt):
                        lx, ly, lz = pt
                        rx = lx * math.cos(head_tilt) - (ly - 0.55) * math.sin(head_tilt)
                        ry = 0.55 + lx * math.sin(head_tilt) + (ly - 0.55) * math.cos(head_tilt)
                        return to_world((rx, ry, lz))

                    for a, b in self.car.helmet_edges:
                        self.draw_3d_line(to_world_helmet(a), to_world_helmet(b), HELMET_COLOR, cam_params, 1)
                    for a, b in self.car.visor_edges:
                        self.draw_3d_line(to_world_helmet(a), to_world_helmet(b), VISOR_COLOR, cam_params, 2)

                aero_col = X_MODE_COLOR if self.car.x_mode_active else self._livery()[2]
                for a, b in self.car.get_active_aero_edges():
                    if self.camera_mode == 2 and (a[2] < 0.0 or b[2] < 0.0):
                        continue
                    self.draw_3d_line(to_world(a), to_world(b), vector_color(aero_col), cam_params, 2)

                wheels = [
                    (-0.78, 1.50, self.car.steer_angle),
                    (0.78, 1.50, self.car.steer_angle),
                ]
                if self.camera_mode != 2:
                    wheels.extend([
                        (-0.78, -1.60, 0.0),
                        (0.78, -1.60, 0.0),
                    ])
                for wx_off, wz_off, st in wheels:
                    for a, b in self.car.get_wheel_edges(wx_off, wz_off, st):
                        self.draw_3d_line(self._transform_local_3d(self.car.x,self.car.y,self.car.z,self.car.heading,self.car.pitch,self.car.roll,a), self._transform_local_3d(self.car.x,self.car.y,self.car.z,self.car.heading,self.car.pitch,self.car.roll,b), wk.COLORS[self.car.strategy.compound] if self.car.strategy else CAR_WHEEL_COLOR, cam_params, 1)

            if self.camera_mode in (0,3): self._render_rear_number(self.car,0,cam_params,to_world,self._player_shape())

        self._perf_cars=(time.perf_counter()-cars_start)*1000
        self._perf_visible=len(visible)
        # 6. 3D Wireframe Crash Sparks & Flying Carbon Debris
        for pt in self.particles:
            if pt.is_shard:
                s = pt.size
                ca, sa = math.cos(pt.angle), math.sin(pt.angle)
                p1 = (pt.x + ca * s, pt.y + sa * s * 0.5, pt.z - sa * s)
                p2 = (pt.x - ca * s, pt.y - sa * s * 0.3, pt.z + sa * s)
                p3 = (pt.x - sa * s * 0.8, pt.y + ca * s * 0.6, pt.z - ca * s * 0.8)
                self.draw_3d_line(p1, p2, pt.color, cam_params, 2)
                self.draw_3d_line(p2, p3, pt.color, cam_params, 2)
                self.draw_3d_line(p3, p1, pt.color, cam_params, 2)
            else:
                p1 = (pt.x, pt.y, pt.z)
                p2 = (pt.x - pt.vx * 0.03, pt.y - pt.vy * 0.03, pt.z - pt.vz * 0.03)
                self.draw_3d_line(p1, p2, pt.color, cam_params, 2)

        # Deterministic rain streaks; no simulation RNG.
        if wet>.15 and not cam_in:
            tick=int(self.total_session_time*60)
            for i in range(int(wet*100)):
                x=(i*137+tick*9)%self.width; y=(i*83+tick*23)%self.height
                pygame.draw.line(self.screen,(95,133,157),(x,y),(x-5,y+12),1)
        if self.session_mode_idx!=4 and not getattr(self,'replay_active',False) and getattr(self,'ghost_enabled',False) and self.lap_tracker.started:
            ghost=self.lap_log.ghost(self.lap_tracker.elapsed)
            if ghost and math.hypot(ghost['x']-cam_x,ghost['z']-cam_z)<160:
                def gw(p): return self._transform_local_3d(ghost['x'],ghost['y']+.03,ghost['z'],ghost['heading'],ghost['pitch'],ghost['roll'],p)
                for a,b in SHARED_LOD: self.draw_3d_line(gw(a),gw(b),(135,220,242),cam_params,1)
        self._render_speed_effects(cam_params,wet)
        # 7. Optional 2026 F1 Driver Cockpit Overlay (Camera Mode 2)
        if self.camera_mode == 2 and not tv and not getattr(self,"_scaled_scene",False):
            self.render_f1_cockpit_overlay()

    def _feedback_font(self, size):
        """Native HUD typography, independent of scene render scale."""
        if not hasattr(pygame, 'font'):
            return self.font_lg if size >= 28 else self.font_md
        cache = getattr(self, '_feedback_fonts', None)
        if cache is None:
            cache = self._feedback_fonts = {}
        if size not in cache:
            cache[size] = pygame.font.SysFont('monospace', size, bold=True)
        return cache[size]

    def _draw_pace_feedback(self, y):
        c = self.car; st = c.strategy
        if not c.assist_pace_notes or (st and st.requested): return
        callout, target, severity, distance = self.track.get_pace_note(self.track_idx, max(160.,min(320.,abs(c.speed)*3.5)))
        if st: target = int(target*math.sqrt(st.factor(self.track.wetness)))
        if severity < (2 if getattr(self,'compact_hud',True) else 1): return
        braking = self.track.circuit_revision and severity >= 2 and cd.brake_warning(c.speed,target/3.6,distance)
        title = 'BRAKE NOW!' if braking else callout
        detail = f'{callout} | {distance} m | TARGET {target} km/h' if braking else f'{distance} m | TARGET {target} km/h'
        col = HUD_AMBER if braking or severity >= 2 else HUD_CYAN
        size = max(20,min(36,int(self.height*.038))) if braking else max(17,min(27,int(self.height*.029)))
        for text, font, color, alpha in ((title,self._feedback_font(size),col,240),(detail,self._feedback_font(max(13,min(20,int(self.height*.022)))),HUD_DIM,230)):
            shadow = font.render(text,True,(5,10,16)); face = font.render(text,True,color)
            if hasattr(face,'set_alpha'): face.set_alpha(alpha)
            x = self.width//2-face.get_width()//2
            self.screen.blit(shadow,(x+2,y+2)); self.screen.blit(face,(x,y)); y += face.get_height()+2

    def _draw_chase_speed(self, y):
        """One compact native-resolution row, clear of the bottom corners."""
        c = self.car
        size = max(30, min(56, int(self.height*.065)))
        speed = self._feedback_font(size).render(f'{int(abs(c.speed)*3.6):03d}', True, HUD_CYAN)
        gear = self._feedback_font(max(18,size//2)).render('R' if c.gear==-1 else str(c.gear), True, HUD_AMBER)
        unit = self.font_xs.render('KM/H', True, HUD_DIM)
        width = speed.get_width()+unit.get_width()+gear.get_width()+28
        height = max(speed.get_height(),unit.get_height(),gear.get_height())+12
        x = (self.width-width)//2; y = min(y,self.height-height-16)
        if hasattr(pygame,'SRCALPHA') and hasattr(pygame,'Surface'):
            key=(width,height)
            if getattr(self,'_speed_bg_key',None)!=key:
                self._speed_bg_key=key
                self._speed_bg=pygame.Surface(key,pygame.SRCALPHA); self._speed_bg.fill((7,15,24,115))
            self.screen.blit(self._speed_bg,(x,y))
        sx=x+8
        for surf in (speed,unit,gear):
            self.screen.blit(surf,(sx,y+(height-surf.get_height())//2)); sx+=surf.get_width()+6

    def render_f1_cockpit_overlay(self):
        """2D/2.5D F1 Driver Cockpit with Rotating Steering Wheel, OLED Screen & Rear-View Mirrors (Wireframe & GP1 Solid)."""
        w, h = self.width, self.height
        cx = w // 2
        kmh = int(abs(self.car.speed) * 3.6)
        is_gp1_solid = (self.render_mode_idx == 1)

        # 1. Lower Monocoque Cowling & Cockpit Side Pods (colored body + headrest padding in GP1 SOLID, dark carbon in WIREFRAME)
        cowl_pts = [
            (0, h),
            (0, int(h * 0.76)),
            (int(w * 0.16), int(h * 0.71)),
            (int(w * 0.34), int(h * 0.74)),
            (int(w * 0.66), int(h * 0.74)),
            (int(w * 0.84), int(h * 0.71)),
            (w, int(h * 0.76)),
            (w, h),
        ]
        if is_gp1_solid:
            cowl_fill = (18, 92, 112)
            cowl_edge = (12, 24, 34)
            pygame.draw.polygon(self.screen, cowl_fill, cowl_pts)
            # Inner dark cockpit tub & side headrest bolsters
            tub_pts = [
                (int(w * 0.22), h),
                (int(w * 0.24), int(h * 0.73)),
                (int(w * 0.36), int(h * 0.75)),
                (int(w * 0.64), int(h * 0.75)),
                (int(w * 0.76), int(h * 0.73)),
                (int(w * 0.78), h),
            ]
            pygame.draw.polygon(self.screen, (34, 42, 52), tub_pts)
            pygame.draw.polygon(self.screen, cowl_edge, tub_pts, 2)
            # Red/accent livery trim stripe along cockpit edge
            pygame.draw.lines(self.screen, self._livery()[2], False, cowl_pts[1:-1], 3)
        else:
            pygame.draw.polygon(self.screen, (6, 11, 18), cowl_pts)
            pygame.draw.lines(self.screen, (0, 175, 195), False, cowl_pts[1:-1], 2)

        # Upper Halo visor arch only (center pillar removed to simulate binocular stereopsis & keep apex 100% clear)
        halo_top_y = int(h * 0.11)
        pygame.draw.line(self.screen, (22, 54, 68), (int(w * 0.12), int(h * 0.22)), (cx, halo_top_y), 2)
        pygame.draw.line(self.screen, (22, 54, 68), (int(w * 0.88), int(h * 0.22)), (cx, halo_top_y), 2)

        # 2. Left & Right Rear-View Mirrors (Live Opponent Wireframes & Blind-Spot Proximity Warning)
        fwd_x, fwd_z = math.sin(self.car.heading), math.cos(self.car.heading)
        right_x, right_z = math.cos(self.car.heading), -math.sin(self.car.heading)

        mirror_w = max(132, int(w * 0.145))
        mirror_h = max(62, int(h * 0.088))
        mirror_y = int(h * 0.59)

        for side in (-1, 1):  # -1 = Left Mirror, +1 = Right Mirror
            mx = int(w * 0.06) if side == -1 else int(w * 0.94 - mirror_w)
            # Mirror mounting stalk to cockpit sidepod
            stalk_x1 = mx + (mirror_w - 14 if side == -1 else 14)
            stalk_x2 = int(w * 0.17) if side == -1 else int(w * 0.83)
            pygame.draw.line(self.screen, (0, 165, 185), (stalk_x1, mirror_y + mirror_h), (stalk_x2, int(h * 0.69)), 3)

            # Check for AI opponents behind the car (within 75m behind)
            mirror_cars = []
            blind_spot_alert = False
            for ai in self.ai_cars:
                if ai.finished: continue
                dx = ai.x - self.car.x
                dz = ai.z - self.car.z
                long_rel = dx * fwd_x + dz * fwd_z      # negative = behind player
                lat_rel = dx * right_x + dz * right_z   # negative = left, positive = right
                if -75.0 <= long_rel <= -2.5:
                    # Left mirror sees cars behind-left & center-left; right mirror sees behind-right & center-right
                    if (side == -1 and lat_rel <= 2.2) or (side == 1 and lat_rel >= -2.2):
                        dist_back = abs(long_rel)
                        mirror_cars.append((dist_back, lat_rel, ai.primary_col, ai.accent_col))
                        if dist_back < 18.0:
                            blind_spot_alert = True

            border_col = HUD_RED if blind_spot_alert else (self._livery()[2] if is_gp1_solid else HUD_CYAN)
            if is_gp1_solid:
                # Outer colored mirror housing + sky/asphalt reflection inside mirror
                pygame.draw.rect(self.screen, (18, 92, 112), (mx - 4, mirror_y - 4, mirror_w + 8, mirror_h + 8))
                pygame.draw.rect(self.screen, (12, 20, 28), (mx - 4, mirror_y - 4, mirror_w + 8, mirror_h + 8), 2)
                m_hor_y = mirror_y + int(mirror_h * 0.44)
                pygame.draw.rect(self.screen, PALETTES[self.track.circuit_def["id"]][0], (mx, mirror_y, mirror_w, m_hor_y - mirror_y))
                pygame.draw.rect(self.screen, PALETTES[self.track.circuit_def["id"]][4], (mx, m_hor_y, mirror_w, mirror_y + mirror_h - m_hor_y))
                pygame.draw.rect(self.screen, border_col, (mx, mirror_y, mirror_w, mirror_h), 2)
            else:
                pygame.draw.rect(self.screen, (8, 16, 26), (mx, mirror_y, mirror_w, mirror_h))
                pygame.draw.rect(self.screen, border_col, (mx, mirror_y, mirror_w, mirror_h), 2)
                # Horizon & road lines inside mirror
                m_hor_y = mirror_y + int(mirror_h * 0.44)
                pygame.draw.line(self.screen, (20, 58, 72), (mx + 2, m_hor_y), (mx + mirror_w - 2, m_hor_y), 1)
                pygame.draw.line(self.screen, (0, 120, 100), (mx + mirror_w // 2, m_hor_y), (mx + 8, mirror_y + mirror_h - 2), 1)
                pygame.draw.line(self.screen, (0, 120, 100), (mx + mirror_w // 2, m_hor_y), (mx + mirror_w - 8, mirror_y + mirror_h - 2), 1)

            # Draw reflected F1 front silhouettes (farthest first)
            mirror_cars.sort(key=lambda item: item[0], reverse=True)
            for dist_back, lat_rel, p_col, a_col in mirror_cars[:3]:
                scale = max(0.24, min(1.0, 14.0 / max(6.0, dist_back)))
                # Mirror reflection flips left/right perspective naturally
                lat_norm = max(-1.0, min(1.0, (lat_rel - side * 2.5) / 7.5))
                car_cx = mx + mirror_w // 2 - int(lat_norm * (mirror_w * 0.34))
                car_cy = m_hor_y + int((mirror_h * 0.46) * scale)
                fw = int(38 * scale)
                fh = int(12 * scale)
                # Front wing + nose + wheels silhouette in mirror
                pygame.draw.line(self.screen, a_col, (car_cx - fw, car_cy + fh // 2), (car_cx + fw, car_cy + fh // 2), 2)
                pygame.draw.polygon(
                    self.screen, p_col,
                    [(car_cx, car_cy - fh), (car_cx - fw // 2, car_cy + fh // 3), (car_cx + fw // 2, car_cy + fh // 3)],
                    1
                )
                pygame.draw.rect(self.screen, CAR_WHEEL_COLOR, (car_cx - fw + 2, car_cy - fh // 2, max(3, int(7 * scale)), max(4, int(10 * scale))), 1)
                pygame.draw.rect(self.screen, CAR_WHEEL_COLOR, (car_cx + fw - max(5, int(9 * scale)), car_cy - fh // 2, max(3, int(7 * scale)), max(4, int(10 * scale))), 1)

            m_lbl = self.font_xs.render("L-MIRROR" if side == -1 else "R-MIRROR", True, border_col)
            self.screen.blit(m_lbl, (mx + mirror_w // 2 - m_lbl.get_width() // 2, mirror_y - 16))

        # Legible eye-level warning, with no opaque box over the road.
        self._draw_pace_feedback(int(h*.58))

        # 4. Rotating 2026 F1 Butterfly Steering Wheel with Integrated OLED Telemetry & Rev Display
        w_cx = cx
        w_cy = int(h * 0.865)
        wheel_angle = self.car.steer_pos * 0.72  # Matches steering direction 1:1 (left = CCW, right = CW)
        ca, sa = math.cos(wheel_angle), math.sin(wheel_angle)

        def rot_w(lx, ly):
            return (int(w_cx + lx * ca - ly * sa), int(w_cy + lx * sa + ly * ca))

        # F1 butterfly rim (shaded solid carbon/alloy in GP1 SOLID mode, neon vector outline in WIREFRAME mode)
        rim_local = [
            (-172, -60), (-120, -76), (120, -76), (172, -60),
            (186, -16), (180, 48), (140, 76), (86, 58),
            (-86, 58), (-140, 76), (-180, 48), (-186, -16),
        ]
        rim_pts = [rot_w(px, py) for px, py in rim_local]
        if is_gp1_solid:
            pygame.draw.polygon(self.screen, (52, 60, 70), rim_pts)
            pygame.draw.polygon(self.screen, (16, 22, 30), rim_pts, 2)
        else:
            pygame.draw.polygon(self.screen, (11, 20, 31), rim_pts)
            pygame.draw.polygon(self.screen, HUD_CYAN, rim_pts, 2)

        # Left & Right Alcantara ergonomic grips
        left_grip = [rot_w(px, py) for px, py in [(-180, -44), (-146, -44), (-142, 50), (-174, 50)]]
        right_grip = [rot_w(px, py) for px, py in [(146, -44), (180, -44), (174, 50), (142, 50)]]
        if is_gp1_solid:
            pygame.draw.polygon(self.screen, (28, 32, 38), left_grip)
            pygame.draw.polygon(self.screen, (14, 18, 24), left_grip, 2)
            pygame.draw.polygon(self.screen, (28, 32, 38), right_grip)
            pygame.draw.polygon(self.screen, (14, 18, 24), right_grip, 2)
        else:
            pygame.draw.polygon(self.screen, (24, 44, 58), left_grip)
            pygame.draw.polygon(self.screen, (0, 210, 225), left_grip, 2)
            pygame.draw.polygon(self.screen, (24, 44, 58), right_grip)
            pygame.draw.polygon(self.screen, (0, 210, 225), right_grip, 2)

        # Shift paddles behind left/right upper wheel edges
        left_paddle = [rot_w(px, py) for px, py in [(-156, -68), (-126, -78), (-122, -62), (-150, -54)]]
        right_paddle = [rot_w(px, py) for px, py in [(126, -78), (156, -68), (150, -54), (122, -62)]]
        if is_gp1_solid:
            pygame.draw.polygon(self.screen, (88, 98, 112), left_paddle)
            pygame.draw.polygon(self.screen, (20, 26, 34), left_paddle, 1)
            pygame.draw.polygon(self.screen, (88, 98, 112), right_paddle)
            pygame.draw.polygon(self.screen, (20, 26, 34), right_paddle, 1)
        else:
            pygame.draw.polygon(self.screen, (36, 62, 78), left_paddle)
            pygame.draw.polygon(self.screen, HUD_AMBER, left_paddle, 1)
            pygame.draw.polygon(self.screen, (36, 62, 78), right_paddle)
            pygame.draw.polygon(self.screen, HUD_GREEN, right_paddle, 1)

        # Rotary dials & thumb buttons on wheel face (solid filled caps in GP1 SOLID mode)
        for bx_l, by_l, bcol in [(-116, -28, HUD_AMBER), (116, -28, HUD_GREEN), (-112, 18, HUD_CYAN), (112, 18, HUD_RED)]:
            if is_gp1_solid:
                pygame.draw.circle(self.screen, bcol, rot_w(bx_l, by_l), 7)
                pygame.draw.circle(self.screen, (18, 24, 32), rot_w(bx_l, by_l), 7, 1)
            else:
                pygame.draw.circle(self.screen, bcol, rot_w(bx_l, by_l), 7, 2)

        # Central OLED Screen housing (tilts gently with wheel)
        scr_pts = [rot_w(px, py) for px, py in [(-92, -58), (92, -58), (92, 48), (-92, 48)]]
        pygame.draw.polygon(self.screen, (6, 12, 20), scr_pts)
        scr_border = HUD_CYAN if self.car.override_active else (HUD_GREEN if self.car.x_mode_active else (0, 175, 195))
        pygame.draw.polygon(self.screen, scr_border, scr_pts, 2)

        # 12 Shift-Light LEDs across top brow of steering wheel
        rpm_ratio = max(0.0, min(1.0, (self.car.rpm - phys.IDLE_RPM) / (phys.REDLINE-phys.IDLE_RPM)))
        shift_flash = (self.car.rpm >= phys.SHIFT_UP) and (int(self.total_session_time * 18.0) % 2 == 0)
        for led in range(12):
            lx = -78 + led * 14.2
            lpos = rot_w(lx, -66)
            if shift_flash:
                lcol = HUD_CYAN
            elif rpm_ratio >= (led + 1) / 12.0:
                lcol = HUD_GREEN if led < 4 else (HUD_AMBER if led < 8 else HUD_RED)
            else:
                lcol = (24, 38, 48)
            pygame.draw.circle(self.screen, lcol, lpos, 4)

        # Digital Readouts inside OLED Screen: Gear, Speed (KM/H), Numeric RPM & Rev Gauge
        gear_str = "R" if self.car.gear == -1 else f"{self.car.gear}"
        gear_col = HUD_RED if self.car.gear == -1 else HUD_AMBER
        g_surf = self.font_lg.render(gear_str, True, gear_col)
        s_surf = self._feedback_font(32).render(f"{kmh:03d}", True, HUD_CYAN)
        rpm_int = int(self.car.rpm)
        rpm_col = HUD_RED if rpm_int >= phys.SHIFT_UP else (HUD_AMBER if rpm_int > 11000 else HUD_GREEN)
        r_surf = self.font_xs.render(f"KM/H | {rpm_int:05d}", True, rpm_col)

        g_pos = rot_w(-62, -28)
        s_pos = rot_w(22, -37)
        r_pos = rot_w(16, -12)
        self.screen.blit(g_surf, (g_pos[0] - g_surf.get_width() // 2, g_pos[1] - g_surf.get_height() // 2))
        self.screen.blit(s_surf, (s_pos[0] - s_surf.get_width() // 2, s_pos[1] - s_surf.get_height() // 2))
        self.screen.blit(r_surf, (r_pos[0] - r_surf.get_width() // 2, r_pos[1] - r_surf.get_height() // 2))

        # Horizontal Rev Gauge Bar across middle of wheel OLED
        bar_bg = [rot_w(px, py) for px, py in [(-82, -2), (82, -2), (82, 6), (-82, 6)]]
        pygame.draw.polygon(self.screen, (20, 34, 46), bar_bg)
        fill_x = -82 + 164 * rpm_ratio
        bar_fg = [rot_w(px, py) for px, py in [(-82, -2), (fill_x, -2), (fill_x, 6), (-82, 6)]]
        pygame.draw.polygon(self.screen, rpm_col, bar_fg)

        # Active Aero & 350kW OVERRIDE indicator bar on bottom of wheel OLED
        in_aero = self.track.is_in_aero_zone(self.dist_along)
        if self.car.override_active:
            ov_box = [rot_w(px, py) for px, py in [(-82, 14), (82, 14), (82, 38), (-82, 38)]]
            pygame.draw.polygon(self.screen, (15, 75, 95), ov_box)
            pygame.draw.polygon(self.screen, HUD_CYAN, ov_box, 1)
            ov_txt = self.font_xs.render(f"OVERRIDE {int(self.car.ers_battery):3d}%", True, HUD_CYAN)
            opos = rot_w(0, 26)
            self.screen.blit(ov_txt, (opos[0] - ov_txt.get_width() // 2, opos[1] - ov_txt.get_height() // 2))
        else:
            aero_txt = "AERO: X-MODE" if self.car.x_mode_active else ("X-ZONE AVAIL" if in_aero else "AERO: Z-MODE")
            aero_col = HUD_GREEN if self.car.x_mode_active else (HUD_AMBER if in_aero else HUD_DIM)
            a_surf = self.font_xs.render(f"{aero_txt} | {int(self.car.ers_battery)}%", True, aero_col)
            apos = rot_w(0, 26)
            self.screen.blit(a_surf, (apos[0] - a_surf.get_width() // 2, apos[1] - a_surf.get_height() // 2))

    def render_start_lights_hud(self):
        if self.race_started and self.go_banner_timer <= 0.0:
            return

        panel_w, panel_h = 340, 74
        px = self.width // 2 - panel_w // 2
        py = 86

        pygame.draw.rect(self.screen, (10, 16, 26), (px, py, panel_w, panel_h))
        border_col = HUD_GREEN if self.race_started else HUD_AMBER
        pygame.draw.rect(self.screen, border_col, (px, py, panel_w, panel_h), 2)

        if not self.race_started:
            for i in range(5):
                cx = px + 44 + i * 63
                cy = py + 30
                lit = i < self.red_lights_lit
                col = HUD_RED if lit else (42, 22, 26)
                pygame.draw.circle(self.screen, col, (cx, cy), 17)
                pygame.draw.circle(self.screen, (160, 180, 195), (cx, cy), 17, 1)
            lbl = self.font_sm.render("HOLD THROTTLE — WAIT FOR LIGHTS OUT", True, HUD_DIM)
            self.screen.blit(lbl, (self.width // 2 - lbl.get_width() // 2, py + 53))
        else:
            mode_name = self.SESSION_MODES[self.session_mode_idx]
            banner = "LIGHTS OUT — GO!" if mode_name == "GRAND PRIX RACE" else f"{mode_name} — GREEN FLAG!"
            go_txt = self.font_md.render(banner, True, HUD_GREEN)
            self.screen.blit(go_txt, (self.width // 2 - go_txt.get_width() // 2, py + 24))

    def render_crash_banner(self):
        if not self.car.crashed_out:
            return
        box_w, box_h = 460, 82
        bx = self.width // 2 - box_w // 2
        by = self.height // 2 - box_h // 2
        pygame.draw.rect(self.screen, (18, 6, 10), (bx, by, box_w, box_h))
        pygame.draw.rect(self.screen, HUD_RED, (bx, by, box_w, box_h), 2)

        t1 = self.font_lg.render("TERMINAL CRASH — DNF!" if self.session_mode_idx != 0 else "TERMINAL CRASH — REPAIR", True, HUD_RED)
        msg = "[BACKSPACE] Restart  |  [N] Menu" if self.session_mode_idx != 0 else "[R] Repair & Rejoin  |  [BACKSPACE] Restart  |  [N] Menu"
        t2 = self.font_sm.render(msg, True, HUD_AMBER)
        self.screen.blit(t1, (self.width // 2 - t1.get_width() // 2, by + 10))
        self.screen.blit(t2, (self.width // 2 - t2.get_width() // 2, by + 50))

    def _render_performance(self):
        if not getattr(self,"perf_overlay",False): return
        lines=[f"{PROFILES[self._quality()]} {getattr(self,'_perf_scale',1.)*100:.0f}% | {self.clock.get_fps():.1f} FPS | {getattr(self,'_perf_visible',0)} AI",
               f"track {getattr(self,'_perf_track',0):.1f}  scenery {getattr(self,'_perf_scenery',0):.1f}  cars {getattr(self,'_perf_cars',0):.1f} ms",
               f"sim {getattr(self,'_perf_sim',0):.1f} ms | frame {getattr(self,'_perf_frame',0):.1f} | dropped {self.fixed_clock.dropped:.2f}s"]
        x,y=12,self.height-184
        if self.camera_mode==2: x,y=self.width-407,82
        pygame.draw.rect(self.screen,(8,15,24),(x,y,395,55))
        for i,line in enumerate(lines): self.screen.blit(self.font_xs.render(line,True,HUD_CYAN),(x+6,y+4+i*16))

    def render_hud(self):
        if self.session_mode_idx==4:
            self._render_spectator_hud(); return
        c=self.car; st=c.strategy; compact=getattr(self,'compact_hud',True)
        narrow_chase = self.camera_mode==0 and self.width<1000
        standings=self.compute_live_standings()
        pos=next((i+1 for i,e in enumerate(standings) if e['is_player']),1)
        fps=self.clock.get_fps()
        def panel(rows,x,y,right=False,bottom=False):
            surfaces=[font.render(text,True,col) for text,col,font in rows]
            width=max(t.get_width() for t in surfaces)+14
            heights=[t.get_height()+3 for t in surfaces]; height=sum(heights)+8
            if right: x-=width
            if bottom: y-=height
            pygame.draw.rect(self.screen,(9,18,27),(x,y,width,height))
            for t,h in zip(surfaces,heights): self.screen.blit(t,(x+7,y+4)); y+=h
            return height
        state='DNF' if self.lap_tracker.dnf else 'FINISHED' if self.lap_tracker.finish_time is not None else f'P{pos}/{len(standings)}  LAP {self.lap_count}'
        if self.session_mode_idx in (2,3): state+=f'/{self.LAP_OPTIONS[self.race_laps_idx]}'
        if not self.lap_tracker.valid: state+='  INVALID'
        rows=[(state,HUD_CYAN,self.font_sm),(f'{self.current_lap_time:.1f}s'+(f'  BEST {self.best_lap_time:.1f}s' if self.best_lap_time else ''),HUD_DIM,self.font_xs)]
        if not compact and not narrow_chase and len(standings)>1:
            for i,e in enumerate(standings[:3]): rows.append((f'P{i+1} {e["tag"]}',HUD_CYAN if e['is_player'] else e['color'],self.font_xs))
        left_h=panel(rows,8,8)
        right=[]
        if getattr(self,'show_fps',True): right.append((f'{fps:.0f} FPS' if fps>0 else 'FPS --',HUD_GREEN if fps>=50 else HUD_AMBER,self.font_xs))
        if not compact and not narrow_chase:
            right.append((f'GEAR {"AUTO" if c.assist_auto_gear else "MAN"} | BRAKE {"ON" if c.assist_brake else "OFF"}',HUD_DIM,self.font_xs))
            right.append((f'TC {"ON" if c.assist_tc_abs else "OFF"} | DMG {c.damage_pct:.0f}%' if c.crash_mode_enabled else 'DMG OFF',HUD_DIM,self.font_xs))
        if right: panel(right,self.width-8,8,True)
        if self.camera_mode not in (2,3): self._draw_pace_feedback(62)
        # Tight bottom corners; cockpit already has a dedicated wheel display.
        gear='R' if c.gear==-1 else str(c.gear)
        diagnostics=getattr(c,'drive_limit','')
        if self.camera_mode!=2 and (self.camera_mode!=0 or not compact):
            rows=[(f'{int(c.rpm):5d} RPM | {"X" if c.x_mode_active else "Z"} | ERS {c.ers_battery:.0f}%',HUD_AMBER,self.font_xs)]
            if self.camera_mode != 0: rows.insert(0,(f'{int(abs(c.speed)*3.6):03d} km/h G{gear}',HUD_CYAN,self.font_md))
            if not compact:
                rows.append((f'GRIP LOAD {c.grip_load*100:.0f}% | DMG {c.damage_pct:.0f}%',HUD_DIM,self.font_xs))
                if not getattr(self,"replay_active",False):
                    rows.append((f'GAS {c.effective_throttle*100:.0f}% | BRAKE {c.effective_brake*100:.0f}% | STEER {c.steer_pos*100:+.0f}%',HUD_DIM,self.font_xs))
                if not getattr(self,"replay_active",False): rows.append((f'ICE {getattr(c,"engine_power_kw",0.):.0f} | ERS {c.ers_power_kw:.0f} kW',HUD_DIM,self.font_xs))
            panel(rows,self.width-8,self.height-8,True,True)
        if diagnostics and (not compact or diagnostics in ('POWER TURN','PIT ASSIST','PIT LIMITER','NO FUEL','REV LIMIT') or (c.pedal_throttle>.5 and diagnostics in ('BRAKE ASSIST','GRIP LIMIT'))):
            surf=self.font_xs.render(diagnostics,True,HUD_AMBER)
            self.screen.blit(surf,(self.width-surf.get_width()-12,self.height-(100 if self.camera_mode!=2 else 36)))
        if st:
            wet=getattr(self.track,'wetness',0.)
            rows=[(f'{st.compound} | WEAR {st.wear*100:.0f}% | STOPS {st.stops}',wk.COLORS[st.compound],self.font_xs),(f'FUEL {st.fuel:.1f} kg | WET {wet*100:.0f}% | NEXT {st.next_compound}',HUD_DIM,self.font_xs)]
            if narrow_chase:
                rows=[(f'{st.compound} | WEAR {st.wear*100:.0f}%',wk.COLORS[st.compound],self.font_xs),(f'FUEL {st.fuel:.1f} kg | WET {wet*100:.0f}%',HUD_DIM,self.font_xs)]
            if st.requested or st.serviced or st.service_remaining>0:
                phase,msg=wk.pit_guidance(st,self.dist_along,self.lat_offset,c.speed,self.track.total_length,self.track.pit)
                if self.track.pit and phase in ("PIT APPROACH","STOP IN BOX","PIT REQUESTED","MOVE LEFT"):
                    phase="BOX 10 | "+phase
                    owner=self.track.pit_reservations.get(st.box)
                    if owner is not None and owner is not c and getattr(getattr(owner,'strategy',None),'service_remaining',0.)>0: msg='BOX OCCUPIED | wait clear of fast lane'
                rows.extend([(phase,HUD_GREEN if st.serviced or st.service_remaining>0 else HUD_AMBER,self.font_sm),(msg,HUD_CYAN,self.font_xs)])
                if st.service_remaining>0: rows.append(('HOLD POSITION - SERVICE IN PROGRESS',HUD_GREEN,self.font_xs))
            elif not compact and not narrow_chase: rows.append(('B PIT REQUEST | T NEXT TYRES',HUD_AMBER,self.font_xs))
            elif narrow_chase and not compact: rows.append((f'NEXT {st.next_compound} | STOPS {st.stops}',HUD_DIM,self.font_xs))
            # Anchor in upper-left for cockpit so it never covers the steering wheel.
            panel(rows,8,8+left_h+5 if self.camera_mode==2 else self.height-8,bottom=self.camera_mode!=2)
        if not compact and self.camera_mode!=2 and not (st and (st.requested or st.serviced)):
            # Preserve compact radar in Full HUD only, with room for the pit panel.
            rect=(12,self.height-(175 if st else 93),100,75)
            pts=self.track.points; key=(id(self.track),rect)
            if getattr(self,'_hud_map_key',None)!=key:
                self._hud_map_key=key; self._hud_map=map_points(pts[::4],rect)
                self._hud_map_lo=pts[::4].min(axis=0); self._hud_map_hi=pts[::4].max(axis=0)
            lo,hi=self._hud_map_lo,self._hud_map_hi; mid=(lo+hi)*.5; span=hi-lo; scale=min(rect[2]/max(1.,span[0]),rect[3]/max(1.,span[1]))
            pygame.draw.lines(self.screen,(54,137,149),True,self._hud_map,1)
            if self.track.pit:
                xy=self.track.pit_map
                pygame.draw.lines(self.screen,HUD_AMBER,False,[(int(rect[0]+rect[2]/2+(x-mid[0])*scale),int(rect[1]+rect[3]/2-(z-mid[1])*scale)) for x,_,z in xy],1)
            for car in [*self.ai_cars,c]:
                x=rect[0]+rect[2]/2+(car.x-mid[0])*scale; y=rect[1]+rect[3]/2-(car.z-mid[1])*scale
                if rect[0]-4<=x<=rect[0]+rect[2]+4 and rect[1]-4<=y<=rect[1]+rect[3]+4:
                    pygame.draw.circle(self.screen,HUD_CYAN if car is c else car.primary_col,(int(x),int(y)),3 if car is c else 2)
        if self.camera_mode==0:
            pit_busy=st and (st.requested or st.serviced or st.service_remaining>0)
            # Long pit messages may span the centre; move speed above them.
            self._draw_chase_speed(self.height-(205 if pit_busy and self.width<1100 else 68))
        if self.new_record_banner_timer>0.:
            surf=self.font_xs.render('NEW LAP RECORD',True,HUD_GREEN); self.screen.blit(surf,(self.width//2-surf.get_width()//2,44))

    HOME_ITEMS=("RACE WEEKEND", "TEAM GARAGE", "REPLAY LIBRARY", "SETTINGS", "CONTROLLER SETUP", "CONTROLS", "ABOUT / CREDITS", "EXIT GAME")

    def render_home(self):
        self.screen.fill(BG_COLOR)
        w,h=self.width,self.height
        for i in range(11):
            y=int(h*.46+i*i*h*.005)
            pygame.draw.line(self.screen,(18,52,65),(0,y),(w,y),1)
        for i in range(-8,9):
            pygame.draw.line(self.screen,(18,52,65),(w//2+i*30,int(h*.46)),(w//2+i*w//7,h),1)
        for i in range(3):
            pygame.draw.polygon(self.screen,((16,77,89),(22,108,124),(35,157,170))[i],[(w*.56+i*35,h*.16),(w*.85+i*20,h*.16),(w*.78+i*20,h*.22),(w*.50+i*35,h*.22)])
        glyphs=(
            ((0,0),(0.18,1),(.5,.48),(.82,1),(1,0)),
            ((.5,0),(.5,1)),
            ((0,1),(0,0),(.8,0),(1,.18),(1,.38),(.8,.51),(0,.51),(.48,.51),(1,1)),
            ((1,0),(0,0),(0,1),(1,1)),
            ((0,.5),(.82,.5)),
            ((1,0),(.2,0),(0,.2),(0,.8),(.2,1),(1,1),(1,.52),(.55,.52)),
            ((0,1),(0,0),(.8,0),(1,.18),(1,.4),(.8,.54),(0,.54)),
        )
        x0,y0=w*.07,h*.083; unit=min(w*.047,h*.085); gap=unit*1.22
        for i,stroke in enumerate(glyphs):
            x=x0+(i if i<4 else 3 if i==4 else i-.3)*gap
            pygame.draw.lines(self.screen,HUD_CYAN,False,[(x+px*unit,y0+py*unit) for px,py in stroke],max(2,int(unit*.09)))
        self.screen.blit(self.font_sm.render('RETRO GRAPHICS. MODERN RACING.',True,HUD_DIM),(int(w*.07),int(h*.19)))
        self.screen.blit(self.font_xs.render('v'+VERSION+'  /  7 CIRCUITS  /  VECTOR + GP SOLID',True,HUD_AMBER),(int(w*.07),int(h*.23)))
        # Actual solid model, projected in a dedicated studio camera; no simulation.
        cam=(4.3,2.4,-6.8,math.atan2(-4.3,6.8),math.atan2(2.0,8.))
        name,primary,accent=self._livery()
        # Offset screen-space center by using a smaller studio viewport via projection shift.
        self._studio_offset=(int(w*.22),int(h*.045))
        try: self._render_gp1_car_solid(0.,0.,0.,0.,0.,0.,primary,accent,8.,cam,shape=self._player_shape())
        finally: self._studio_offset=(0,0)
        self.screen.blit(self.font_sm.render(name+" / "+self._player_shape(),True,HUD_AMBER),(int(w*.58),int(h*.80)))
        for i,item in enumerate(self.HOME_ITEMS):
            y=int(h*.30)+i*int(h*.075); selected=i==getattr(self,'home_cursor',0)
            pygame.draw.rect(self.screen,(21,56,68) if selected else (10,24,34),(int(w*.065),y,int(w*.39),int(h*.064)))
            if selected: pygame.draw.rect(self.screen,HUD_CYAN,(int(w*.065),y,5,int(h*.064)))
            self.screen.blit(self.font_md.render(('> ' if selected else '  ')+item,True,HUD_CYAN if selected else HUD_DIM),(int(w*.085),y+8))
        self.screen.blit(self.font_sm.render('[UP/DOWN] SELECT  [ENTER] OPEN  [I] LIVERY  [F12] SCREEN',True,HUD_DIM),(int(w*.07),h-40))

    def _open_archive_library(self):
        self.archive_open=True; self.archive_index=0; self.archive_files=archive_paths(Path.home()/'.wire_gp_exports'); self.archive_view=None
        self.archive_message='Choose a recording. Enter to play; Esc to return.'

    def _load_archive_view(self,path):
        meta,recording=load_archive(path,{c['id'] for c in CIRCUIT_CATALOG})
        # Independent visual scene. Never call start_session or persistence from playback.
        v=copy(self); v.track=Track(next(c for c in CIRCUIT_CATALOG if c['id']==meta['circuit']),meta.get('circuit_revision',0))
        v.car=FormulaCar(v.track.points[0],0.); v.ai_cars=[]; v.particles=[]
        for i,tag in enumerate(meta['tags'][1:]):
            _,_,primary,accent,_=team_for(tag); v.ai_cars.append(AICar(i+1,tag,primary,accent,1.,v.track,0.,0.))
        v.session_mode_idx=4 if meta.get('spectator_proxy',meta.get('mode')=='SPECTATOR GP') else 2
        v.camera_mode=3 if v.session_mode_idx==4 else 0; v.track_idx=0; v.dist_along=0.; v.lat_offset=0.
        v.track.configure_pit(meta.get('weather','CLASSIC'),meta.get('pit_revision',0)); v.track.wetness=0.; v.replay_active=True; v.ghost_enabled=False; v.tv_focus=0
        v.tv_director=False; v.director_focus=None; v.director_next=-1.; v.tv_style=0
        v.livery_idx=next((i for i,t in enumerate(LIVERIES) if t[0]==meta.get('livery')),0)
        v.archived_playback=True; v.recorder=recording; v.replay_time=recording.bounds()[0]; v.replay_paused=False; v._snap_camera_to_car()
        self.archive_view=v

    def render_archive_library(self,dt):
        if self.archive_view is not None:
            v=self.archive_view
            v.screen=self.screen; v.width=self.width; v.height=self.height
            v.quality_idx=getattr(self,"quality_idx",1); v.perf_overlay=getattr(self,"perf_overlay",False); v.render_scale_idx=getattr(self,"render_scale_idx",0)
            v._render_replay(dt)
            self.screen.blit(self.font_sm.render('ARCHIVED SESSION | F6 AUTO TV | ESC: LIBRARY',True,HUD_CYAN),(18,20))
            return
        self.screen.fill(BG_COLOR); self.screen.blit(self.font_lg.render('REPLAY LIBRARY',True,HUD_CYAN),(30,25))
        files=self.archive_files; start=max(0,self.archive_index-8)
        for i,path in enumerate(files[start:start+12],start):
            y=90+(i-start)*32
            if y>self.height-95: break
            if i==self.archive_index: pygame.draw.rect(self.screen,(24,55,70),(24,y-4,self.width-48,28))
            self.screen.blit(self.font_sm.render(path.name[:82],True,HUD_CYAN if i==self.archive_index else HUD_DIM),(35,y))
        if not files: self.screen.blit(self.font_sm.render('No recordings. Enable setup F5 or export with U.',True,HUD_DIM),(35,90))
        self.screen.blit(self.font_xs.render(self.archive_message[:100],True,HUD_AMBER),(25,self.height-55))
        self.screen.blit(self.font_xs.render('[UP/DOWN] SELECT  [ENTER] PLAY  [ESC] RETURN',True,HUD_DIM),(25,self.height-30))

    def _archive_key(self,key):
        v=self.archive_view
        if key==pygame.K_ESCAPE:
            if v is not None: v._scene_audio(True); self.archive_view=None
            else: self.archive_open=False
        elif key in (pygame.K_f,pygame.K_F11,pygame.K_F12,getattr(pygame,"K_COMMA",-999),getattr(pygame,"K_PERIOD",-998)): self._presentation_key(key)
        elif v is not None:
            if key==pygame.K_SPACE: v.replay_paused=not v.replay_paused
            elif key in (pygame.K_LEFT,pygame.K_RIGHT):
                v.replay_time+=(-5 if key==pygame.K_LEFT else 5); v._scene_audio(True)
            elif key==pygame.K_m: v.muted=not v.muted
            elif key==pygame.K_c and v.session_mode_idx!=4: v.camera_mode=(v.camera_mode+1)%4
            elif key==pygame.K_v: v.render_mode_idx=(v.render_mode_idx+1)%2
            elif key==pygame.K_TAB: v.tv_director=False; v.tv_focus=(v.tv_focus+1)%(len(v.ai_cars)+1)
            elif key==pygame.K_F6: v.tv_director=not v.tv_director; v.director_next=-1.
            elif key==pygame.K_RIGHTBRACKET: v.tv_director=False; v.tv_style=(v.tv_style+1)%3
        elif self.archive_files:
            if key in (pygame.K_UP,pygame.K_DOWN): self.archive_index=(self.archive_index+(-1 if key==pygame.K_UP else 1))%len(self.archive_files)
            elif key==pygame.K_RETURN:
                try: self._load_archive_view(self.archive_files[self.archive_index])
                except (OSError,ValueError,TypeError,KeyError,IndexError,OverflowError,EOFError,RecursionError) as exc: self.archive_message='Cannot open: '+str(exc)

    def _home_key(self,key):
        if key in (pygame.K_UP,pygame.K_DOWN): self.home_cursor=(self.home_cursor+(-1 if key==pygame.K_UP else 1))%len(self.HOME_ITEMS)
        elif key==pygame.K_F1: self.home_panel='controls'; self.help_page=0
        elif key==pygame.K_RETURN:
            item=self.HOME_ITEMS[self.home_cursor]
            if item=='RACE WEEKEND': self.home_open=False
            elif item=='REPLAY LIBRARY': self._open_archive_library()
            elif item=='ABOUT / CREDITS': self.about_open=True
            elif item=='TEAM GARAGE':
                self.home_panel='garage'; self.garage_saved=self.livery_idx
            elif item=='SETTINGS': self.home_panel='settings'; self.settings_cursor=0
            elif item=='CONTROLLER SETUP': self._open_controller()
            elif item=='CONTROLS': self.home_panel='controls'; self.help_page=0
            else: self._save_user_settings(); pygame.quit(); sys.exit(0)
        elif key in (pygame.K_ESCAPE,pygame.K_x,pygame.K_F10): self._save_user_settings(); pygame.quit(); sys.exit(0)
        else: self._presentation_key(key)

    def _panel_header(self,title,sub):
        self.screen.fill(BG_COLOR)
        self.screen.blit(self.font_lg.render(title,True,HUD_CYAN),(24,22))
        self.screen.blit(self.font_sm.render(sub,True,HUD_DIM),(26,65))
        pygame.draw.line(self.screen,(40,77,92),(25,92),(self.width-25,92),1)

    def _setting_value(self,key):
        value=getattr(self,key,key in ('show_fps','pit_assist'))
        if key=="quality_idx": return PROFILES[getattr(self,key,1)]
        if key=="render_scale_idx": return ("AUTO","100%","75%","50%")[getattr(self,key,0)]
        if key=='res_idx': return '%d x %d'%RESOLUTIONS[value]
        if key=='render_mode_idx': return ('WIREFRAME', 'GP SOLID')[value]
        if key=='fullscreen': return 'FULLSCREEN' if value else 'WINDOWED'
        if key=='scenery_detail': return 'FULL' if value else 'REDUCED'
        if key=='compact_hud': return 'COMPACT' if value else 'FULL'
        if key=='keyboard_wasd': return 'WASD / QZ' if value else 'ARROWS / AZ'
        if key=='muted': return 'OFF' if value else 'ON'
        return 'ON' if value else 'OFF'

    def _change_setting(self,key,delta):
        if key=='res_idx': self.res_idx=(self.res_idx+delta)%len(RESOLUTIONS); self._apply_display()
        elif key=='render_mode_idx': self.render_mode_idx=(self.render_mode_idx+delta)%len(self.RENDER_MODES)
        elif key=='quality_idx': self.quality_idx=(getattr(self,key,1)+delta)%len(PROFILES); self._adaptive=AdaptiveQuality()
        elif key=='render_scale_idx': self.render_scale_idx=(getattr(self,key,0)+delta)%4
        else:
            setattr(self,key,not getattr(self,key,key in ('show_fps','pit_assist')))
            if key=='fullscreen': self._apply_display()
            if key=='adaptive_quality': self._adaptive=AdaptiveQuality()
        self._save_user_settings()

    def render_settings(self):
        self._panel_header('SETTINGS','Display / presentation / recording')
        step=min(50,(self.height-165)//len(SETTINGS)); width=min(self.width-60,840)
        for i,(label,key) in enumerate(SETTINGS):
            y=108+i*step; selected=i==getattr(self,'settings_cursor',0)
            pygame.draw.rect(self.screen,(24,58,72) if selected else (12,25,35),(30,y,width,step-5))
            self.screen.blit(self.font_md.render(label,True,HUD_CYAN if selected else HUD_DIM),(43,y+5))
            value=self.font_md.render('< '+self._setting_value(key)+' >',True,HUD_AMBER if selected else HUD_CYAN)
            self.screen.blit(value,(30+width-14-value.get_width(),y+5))
        self.screen.blit(self.font_sm.render('UP/DOWN select | LEFT/RIGHT or ENTER change | ESC back',True,HUD_DIM),(30,self.height-42))

    def render_controls(self):
        page=getattr(self,'help_page',0)%len(HELP_PAGES); title,rows=HELP_PAGES[page]
        self._panel_header('CONTROLS / '+title,f'Page {page+1}/{len(HELP_PAGES)} | WIRE GP v{VERSION}')
        step=min(37,(self.height-155)//len(rows))
        for i,(key,action) in enumerate(rows):
            y=107+i*step
            if i%2==0: pygame.draw.rect(self.screen,(12,25,35),(24,y-2,self.width-48,step-1))
            self.screen.blit(self.font_xs.render(key,True,HUD_CYAN),(32,y))
            self.screen.blit(self.font_xs.render(action,True,HUD_DIM),(int(self.width*.39),y))
        self.screen.blit(self.font_sm.render('LEFT/RIGHT: page | F1 / ESC: close | F12: screenshot',True,HUD_AMBER),(26,self.height-34))

    def render_garage(self,dt=0.):
        self._panel_header('TEAM GARAGE','Original fictional racing identities | visual geometry only')
        if getattr(self,'garage_spin',True): self.garage_angle=(getattr(self,'garage_angle',.55)+dt*.42)%math.tau
        angle=getattr(self,'garage_angle',.55); name,primary,accent=self._livery(); shape=self._player_shape()
        radius=8.6; x=math.sin(angle)*radius; z=-math.cos(angle)*radius
        cam=(x,3.7,z,math.atan2(-x,-z),math.atan2(3.2,radius))
        self._studio_offset=(int(self.width*.15),int(self.height*.015))
        try:
            if self.render_mode_idx==1:
                self._render_gp1_car_solid(0.,0.,0.,0.,0.,0.,primary,accent,radius,cam,x_mode=getattr(self,'garage_aero',False),shape=shape)
            else:
                def wpt(p): return shape_point(p,shape)
                for edges,col in ((SHARED_CHASSIS,primary),(SHARED_ACCENT,accent)):
                    for a,b in edges: self.draw_3d_line(wpt(a),wpt(b),vector_color(col),cam,2)
                self._render_car_details(wpt,cam,False,primary,accent,shape=shape)
                for x,z in ((-.78,1.5),(.78,1.5),(-.78,-1.6),(.78,-1.6)):
                    for a,b in self.car.get_wheel_edges(x,z): self.draw_3d_line(a,b,CAR_WHEEL_COLOR,cam,1)
                flap=aero_flap(getattr(self,'garage_aero',False))
                for a,b in zip(flap,flap[1:]+flap[:1]): self.draw_3d_line(wpt(a),wpt(b),HUD_GREEN if self.garage_aero else vector_color(accent),cam,2)
        finally: self._studio_offset=(0,0)
        self.screen.blit(self.font_md.render(name,True,HUD_CYAN),(28,125))
        for i,line in enumerate((f'{self.livery_idx+1:02d} / {len(LIVERIES):02d}',f'CHASSIS: {shape}',f'PARTNER: {sponsor_for(name)}',f'AERO: {"X" if getattr(self,"garage_aero",False) else "Z"}-MODE',('WIREFRAME', 'GP SOLID')[self.render_mode_idx])):
            self.screen.blit(self.font_sm.render(line,True,HUD_DIM),(28,170+i*26))
        pygame.draw.rect(self.screen,primary,(28,315,84,18)); pygame.draw.rect(self.screen,accent,(120,315,84,18))
        self.screen.blit(self.font_sm.render('LEFT/RIGHT livery | SPACE spin | A aero | V renderer',True,HUD_DIM),(26,self.height-60))
        self.screen.blit(self.font_sm.render('ENTER confirm | ESC cancel livery | F12 screenshot',True,HUD_AMBER),(26,self.height-34))

    CONTROLLER_ROWS = ('Input mode','Capture device','Steering','Throttle','Brake','Active Aero','ERS Boost','Gear up','Gear down','Camera','Steering dead zone','Pedal dead zone','Steering response','SAVE & BACK')

    def _open_controller(self):
        self.home_panel='controller'; self.controller_cursor=0
        self.controller_draft=deepcopy(self.wheel_mgr.config)
        self.controller_device=0; self.controller_capture=None
        self.controller_message='Select a device and calibrate all three driving axes.'

    def _controller_key(self,key):
        if key in (pygame.K_f,pygame.K_F11,pygame.K_F12): self._presentation_key(key); return
        if key==pygame.K_ESCAPE:
            if self.controller_capture: self.controller_capture=None; self.controller_message='Capture cancelled.'
            else: self.home_panel=None
            return
        if key==pygame.K_j:
            self.wheel_mgr.rescan(); self.controller_capture=None; self.controller_device=0; self.controller_message='Devices rescanned.'; return
        draft=self.controller_draft; devices=list(self.wheel_mgr.devices)
        if self.controller_capture:
            if key!=pygame.K_RETURN: return
            c=self.controller_capture; action=c['action']; dev=c['device']
            try:
                if action in INPUT_BUTTONS:
                    pressed=self.wheel_mgr.button_snapshot(dev)
                    if len(pressed)!=1: raise ValueError('Hold exactly one controller button')
                    draft['buttons'][action]={'device':dev,'index':pressed[0]}
                else:
                    now=self.wheel_mgr.axes_snapshot(dev)
                    if c['stage']=='rest':
                        c['rest']=now; c['stage']='left' if action=='steering' else 'full'
                        self.controller_message='Turn fully LEFT and press Enter.' if action=='steering' else 'Fully press pedal / move axis and press Enter.'; return
                    if c['stage']=='left':
                        c['index']=capture_axis(c['rest'],now); c['left']=now[c['index']]; c['stage']='right'; self.controller_message='Turn fully RIGHT and press Enter.'; return
                    idx=c['index'] if action=='steering' else capture_axis(c['rest'],now)
                    b={'device':dev,'index':idx,'rest':c['rest'][idx],'full':now[idx]}
                    if action=='steering': b['left']=c['left']
                    b=input_binding(b,True,action=='steering')
                    if not b: raise ValueError('Invalid range; capture again')
                    draft['axes'][action]=b
                self.controller_capture=None; self.controller_message='Mapped '+action+'. Release control before next capture.'
            except (ValueError,KeyError,IndexError) as exc: self.controller_message=str(exc)[:90]
            except Exception: self.controller_capture=None; self.controller_message='Device read failed. Press J to rescan.'
            return
        if key in (pygame.K_UP,pygame.K_DOWN):
            self.controller_cursor=(self.controller_cursor+(-1 if key==pygame.K_UP else 1))%len(self.CONTROLLER_ROWS); return
        i=self.controller_cursor; delta=-1 if key==pygame.K_LEFT else 1
        if key==pygame.K_BACKSPACE and 2<=i<=9:
            group='axes' if i<=4 else 'buttons'; action=(INPUT_AXES+INPUT_BUTTONS)[i-2]; draft[group].pop(action,None); self.controller_message='Binding cleared.'; return
        if key not in (pygame.K_LEFT,pygame.K_RIGHT,pygame.K_RETURN): return
        if i==0: draft['enabled']=not draft['enabled']
        elif i==1 and devices: self.controller_device=(self.controller_device+delta)%len(devices)
        elif 2<=i<=9 and key==pygame.K_RETURN:
            if not devices: self.controller_message='No USB controller found. Connect one and press J.'; return
            action=(INPUT_AXES+INPUT_BUTTONS)[i-2]; dev=devices[self.controller_device%len(devices)]
            self.controller_capture={'action':action,'device':dev,'stage':'rest'}
            self.controller_message=('Center steering and press Enter.' if action=='steering' else 'Release pedal / center axis and press Enter.' if action in INPUT_AXES else 'Hold the desired button and press Enter.')
        elif i in (10,11,12):
            field=('steer_deadzone','pedal_deadzone','steer_exponent')[i-10]
            vals=(0.,.02,.03,.05,.08,.12,.20) if i!=12 else (.5,.75,1.,1.25,1.5,2.,3.)
            pos=min(range(len(vals)),key=lambda n:abs(vals[n]-draft[field])); draft[field]=vals[(pos+delta)%len(vals)]
        elif i==13 and key==pygame.K_RETURN:
            conflict=mapping_conflict(draft)
            if draft['enabled'] and conflict: self.controller_message=conflict; return
            if draft['enabled'] and self.wheel_mgr.sample(draft)[1]!='Ready': self.controller_message='Complete all three axes and connect mapped devices before saving.'; return
            self.wheel_mgr.apply(draft); self.profile.data['settings']['controller']=deepcopy(self.wheel_mgr.config)
            self.home_panel=None; self._save_user_settings()

    def render_controller(self):
        self._panel_header('CONTROLLER SETUP','Calibrate wheel, pedals, gamepad or joystick | keyboard always available')
        draft=self.controller_draft; devices=list(self.wheel_mgr.devices)
        device=devices[self.controller_device%len(devices)] if devices else None
        values=['ANALOG' if draft['enabled'] else 'KEYBOARD', (str(self.controller_device%len(devices)+1)+'/'+str(len(devices))+' '+self.wheel_mgr.names[device]) if device else 'NO DEVICE']
        for action in INPUT_AXES+INPUT_BUTTONS:
            b=draft['axes' if action in INPUT_AXES else 'buttons'].get(action)
            values.append(('AXIS ' if action in INPUT_AXES else 'BUTTON ')+str(b['index'])+' / '+self.wheel_mgr.names.get(b['device'],'DISCONNECTED') if b else 'UNMAPPED')
        values.extend((f"{draft['steer_deadzone']*100:.0f}%",f"{draft['pedal_deadzone']*100:.0f}%",f"{draft['steer_exponent']:.2f}",'ENTER'))
        step=min(29,(self.height-210)//len(values))
        for i,(label,value) in enumerate(zip(self.CONTROLLER_ROWS,values)):
            y=100+i*step; sel=i==self.controller_cursor
            pygame.draw.rect(self.screen,(24,58,72) if sel else (12,25,35),(26,y,self.width-52,step-2))
            self.screen.blit(self.font_xs.render(('> ' if sel else '  ')+label,True,HUD_CYAN if sel else HUD_DIM),(32,y+3))
            txt=self.font_xs.render(value[:48],True,HUD_AMBER if sel else HUD_CYAN)
            self.screen.blit(txt,(self.width-36-txt.get_width(),y+3))
        result,status=self.wheel_mgr.sample({**draft,'enabled':True})
        y=104+len(values)*step; bw=(self.width-90)//3
        for j,(label,val) in enumerate(zip(('STEER','THROTTLE','BRAKE'),result[:3])):
            x=30+j*(bw+12); self.screen.blit(self.font_xs.render(f'{label} {val:+.2f}',True,HUD_DIM),(x,y))
            pygame.draw.rect(self.screen,(28,45,55),(x,y+19,bw,10))
            if j==0:
                end=int(bw*val/2); pygame.draw.rect(self.screen,HUD_CYAN,(x+bw//2+min(0,end),y+19,abs(end),10))
            else: pygame.draw.rect(self.screen,HUD_GREEN if j==1 else HUD_RED,(x,y+19,int(bw*val),10))
        self.screen.blit(self.font_xs.render(self.controller_message[:min(94,(self.width-52)//8)],True,HUD_AMBER),(26,self.height-66))
        self.screen.blit(self.font_xs.render('UP/DOWN select | LEFT/RIGHT change | ENTER capture/save | BKSP clear',True,HUD_DIM),(26,self.height-42))
        self.screen.blit(self.font_xs.render('J rescan | ESC cancel | Center steering and release pedals before driving',True,HUD_DIM),(26,self.height-23))

    def _panel_key(self,key):
        panel=self.home_panel
        if panel=='controller': self._controller_key(key); return
        if key in (pygame.K_f,pygame.K_F11,pygame.K_F12,getattr(pygame,"K_COMMA",-999),getattr(pygame,"K_PERIOD",-998)): self._presentation_key(key); return
        if key==pygame.K_ESCAPE or (panel=='controls' and key==pygame.K_F1):
            if panel=='garage': self.livery_idx=self.garage_saved; self._save_user_settings()
            self.home_panel=None; return
        if panel=='settings':
            if key in (pygame.K_UP,pygame.K_DOWN): self.settings_cursor=(self.settings_cursor+(-1 if key==pygame.K_UP else 1))%len(SETTINGS)
            elif key in (pygame.K_LEFT,pygame.K_RIGHT,pygame.K_RETURN): self._change_setting(SETTINGS[self.settings_cursor][1],-1 if key==pygame.K_LEFT else 1)
        elif panel=='controls':
            if key in (pygame.K_LEFT,pygame.K_RIGHT): self.help_page=(self.help_page+(-1 if key==pygame.K_LEFT else 1))%len(HELP_PAGES)
        elif panel=='garage':
            if key in (pygame.K_LEFT,pygame.K_RIGHT): self.livery_idx=(self.livery_idx+(-1 if key==pygame.K_LEFT else 1))%len(LIVERIES)
            elif key==pygame.K_SPACE: self.garage_spin=not self.garage_spin
            elif key==pygame.K_a: self.garage_aero=not self.garage_aero
            elif key==pygame.K_v: self.render_mode_idx=(self.render_mode_idx+1)%len(self.RENDER_MODES); self._save_user_settings()
            elif key==pygame.K_RETURN: self.home_panel=None; self._save_user_settings()

    def render_setup_menu(self):
        self.screen.fill(BG_COLOR)
        if getattr(self,'about_open',False):
            self._render_about(); return

        pts = self.track.points
        min_x, max_x = np.min(pts[:, 0]), np.max(pts[:, 0])
        min_z, max_z = np.min(pts[:, 1]), np.max(pts[:, 1])
        scale = min(self.width, self.height) * 0.65 / max(max_x - min_x, max_z - min_z)
        mid_x, mid_z = (min_x + max_x) * 0.5, (min_z + max_z) * 0.5
        bg_poly = [
            (self.width * 0.5 + (p[0] - mid_x) * scale, self.height * 0.54 - (p[1] - mid_z) * scale)
            for p in pts[::2]
        ]
        pygame.draw.lines(self.screen, (14, 34, 44), True, bg_poly, 3)

        title = (self.font_md if self.width<900 else self.font_lg).render(f"WIRE GP v{VERSION} — 2026 GRAND PRIX WEEKEND", True, HUD_CYAN)
        sub = self.font_sm.render("Configure Session, Circuit, Championship & Cockpit View (UP/DOWN, LEFT/RIGHT, ENTER)", True, HUD_DIM)
        self.screen.blit(title, (self.width // 2 - title.get_width() // 2, 18))
        self.screen.blit(sub, (self.width // 2 - sub.get_width() // 2, 54))

        champ = self.profile.data.get("championship")
        if self.SESSION_MODES[self.session_mode_idx] == "CHAMPIONSHIP (7 GP)" and champ and champ.get("active"):
            disp_circ_idx = champ["round_idx"] % len(CIRCUIT_CATALOG)
        else:
            disp_circ_idx = self.circuit_idx

        circ = CIRCUIT_CATALOG[disp_circ_idx]
        mode_name = self.SESSION_MODES[self.session_mode_idx]
        lvl_name, lvl_pct = AI_LEVELS[self.ai_level_idx]
        race_laps = self.LAP_OPTIONS[self.race_laps_idx]
        grid_info = f"P{self.earned_grid_pos}" if (mode_name == "GRAND PRIX RACE" and self.earned_grid_pos and self.qualified_key == self._grid_key()) else "AUTO"
        dmg_str = "ON  (Wing Damage + Terminal Crashes)" if self.crash_mode_enabled else "OFF (Bumper-to-Bumper Arcade)"

        if mode_name == "CHAMPIONSHIP (7 GP)" and champ and champ.get("active"):
            you_pts = champ["standings"].get("YOU", 0)
            start_val = f"[  CONTINUE ROUND {champ['round_idx']+1}/{champ['total_rounds']} ({you_pts} PTS)  ]"
        elif mode_name == "CHAMPIONSHIP (7 GP)":
            start_val = "[  START NEW 7-ROUND CHAMPIONSHIP  ]"
        else:
            start_val = "[  PRESS ENTER TO HIT THE TRACK  ]"

        if self.reset_confirm_timer > 0.0:
            reset_val = "[  PRESS ENTER AGAIN TO CONFIRM WIPE!  ]"
        else:
            reset_val = "[  WIPE RECORDS, STATS & CHAMPIONSHIP  ]"

        menu_items = [
            ("SESSION MODE", f"<  {mode_name}  >"),
            ("GP CIRCUIT", f"<  {circ['name']}  >"),
            ("CAMERA VIEW", f"<  {self.CAMERA_NAMES[self.camera_mode]}  >"),
            ("RENDER STYLE", f"<  {self.RENDER_MODES[self.render_mode_idx].replace('GP1 SOLID', 'GP SOLID')}  >"),
            ("AI OPPONENTS", "20 AI / NO PLAYER" if mode_name=="SPECTATOR GP" else f"<  {self.ai_count} CARS  (Total Grid: {1 + self.ai_count})  >"),
            ("AI SKILL LEVEL", f"<  {lvl_name}  ({int(lvl_pct * 100)}% Target)  >"),
            ("RACE DISTANCE", f"<  {race_laps} LAPS  (Grid: {grid_info})  >"),
            ("CRASH & DAMAGE", f"<  {dmg_str}  >"),
            ("STRATEGY / WEATHER", f"<  {getattr(self,'weekend_mode','CLASSIC')}  >"),
            ("START TYRES", f"<  {getattr(self,'compound','MEDIUM')}  >"),
            ("START SESSION", start_val),
            ("RESET SCORES", reset_val),
            ("EXIT GAME", "[  ENTER TO QUIT / ESC TO HOME  ]"),
        ]

        wide=self.width>=1000
        box_w = min(780, self.width - (350 if wide else 44))
        row_h = min(32,(self.height-210)//13)
        box_h = 13*row_h+12
        bx = 22 if wide else self.width // 2 - box_w // 2
        by = 82
        pygame.draw.rect(self.screen, (8, 15, 24), (bx, by, box_w, box_h))
        pygame.draw.rect(self.screen, HUD_CYAN, (bx, by, box_w, box_h), 2)

        for idx, (label, val) in enumerate(menu_items):
            y = by + 10 + idx * row_h
            selected = (idx == self.menu_cursor)
            if selected:
                pygame.draw.rect(self.screen, (18, 38, 54), (bx + 14, y - 4, box_w - 28, row_h-2))
                pygame.draw.rect(self.screen, HUD_AMBER, (bx + 14, y - 4, box_w - 28, row_h-2), 1)

            l_col = HUD_AMBER if selected else HUD_DIM
            if idx == 12:
                v_col = HUD_RED
            elif idx == 11:
                v_col = HUD_RED if self.reset_confirm_timer > 0.0 else HUD_AMBER
            elif idx == 10:
                v_col = HUD_GREEN
            elif idx == 7:
                v_col = HUD_AMBER if self.crash_mode_enabled else HUD_CYAN
            else:
                v_col = HUD_CYAN if selected else (190, 215, 230)

            l_surf = self.font_sm.render(label, True, l_col)
            v_surf = self.font_sm.render(val, True, v_col)
            if v_surf.get_width()+l_surf.get_width()>box_w-64:
                v_surf=self.font_xs.render(val,True,v_col)
            if v_surf.get_width()+l_surf.get_width()>box_w-64:
                while len(val)>4 and self.font_xs.render(val+'...',True,v_col).get_width()+l_surf.get_width()>box_w-64: val=val[:-1]
                v_surf=self.font_xs.render(val+'...',True,v_col)
            self.screen.blit(l_surf, (bx + 24, y + 2))
            self.screen.blit(v_surf, (bx + box_w - v_surf.get_width() - 24, y + 2))

        if wide:
            px=bx+box_w+18; pw=self.width-px-22
            pygame.draw.rect(self.screen,(8,15,24),(px,by,pw,box_h)); pygame.draw.rect(self.screen,HUD_CYAN,(px,by,pw,box_h),1)
            preview=getattr(self,'_menu_preview_track',None)
            if preview is None or preview.circuit_def['id']!=circ['id']:
                preview=self.track if self.track.circuit_def['id']==circ['id'] else Track(circ)
                self._menu_preview_track=preview
            def label(text,yy,col=HUD_DIM): self.screen.blit(self.font_xs.render(text,True,col),(px+12,yy))
            label(circ['id']+' / CIRCUIT PREVIEW',by+13,HUD_CYAN)
            label(f'{preview.total_length/1000:.3f} km  |  {len(preview.active_aero_zones)} aero zones',by+33)
            points=map_points(preview.points,(px+18,by+62,pw-36,box_h-178))
            pygame.draw.lines(self.screen,(82,104,117),True,points,7)
            pygame.draw.lines(self.screen,HUD_CYAN,True,points,2)
            pygame.draw.circle(self.screen,HUD_RED,points[0],5)
            label('[I] LIVERY: '+self._livery()[0],by+box_h-102,HUD_AMBER)
            pygame.draw.rect(self.screen,self._livery()[1],(px+14,by+box_h-81,pw//2-18,12)); pygame.draw.rect(self.screen,self._livery()[2],(px+pw//2,by+box_h-81,pw//2-14,12))
            label('[H] HUD: '+('COMPACT' if getattr(self,'compact_hud',False) else 'FULL'),by+box_h-58)
            label('[F4] FOV: '+('DYNAMIC' if getattr(self,'dynamic_fov',False) else 'FIXED')+'  [F5] REC: '+('ON' if getattr(self,'archive_session',False) else 'OFF'),by+box_h-38)
        # Persistent Track Record & Career Telemetry Strip below menu box
        def fmt_rec(sec):
            if sec is None:
                return "--:--.---"
            return f"{int(sec // 60):02d}:{sec % 60.0:06.3f}"

        q_rec, r_rec = self.profile.get_record(circ["id"])
        st = self.profile.data["stats"]
        rec_line = (
            f"{circ['id']} CLASSIC — QUAL: {fmt_rec(q_rec)}  |  RACE: {fmt_rec(r_rec)}   ||   "
            f"CAREER: {st['wins']}W / {st['podiums']} POD / {st['poles']} POLE / {int(st['total_km'])} KM"
        )
        rec_surf = self.font_xs.render(rec_line, True, HUD_GREEN)
        self.screen.blit(rec_surf, (self.width // 2 - rec_surf.get_width() // 2, by + box_h + 10))

        desc_surf = self.font_xs.render(f"TRACK BRIEF: {circ['desc']}", True, HUD_AMBER)
        self.screen.blit(desc_surf, (self.width // 2 - desc_surf.get_width() // 2, by + box_h + 30))

        if self.profile.last_error:
            warning = self.font_xs.render("PROFILE I/O ERROR — check permissions / console", True, HUD_RED)
            self.screen.blit(warning, (self.width//2-warning.get_width()//2, by+box_h+48))
        elif self.status_flash_timer > 0.0 and self.status_flash_msg:
            fl_surf = self.font_sm.render(self.status_flash_msg, True, HUD_GREEN)
            self.screen.blit(fl_surf, (self.width // 2 - fl_surf.get_width() // 2, by + box_h + 48))

        hot=self.font_xs.render('[I] LIVERY '+self._livery()[0]+'  [H] HUD  [F4] FOV  [F5] REC  [F] FULL  [ESC] HOME',True,HUD_CYAN)
        self.screen.blit(hot,(max(8,self.width//2-hot.get_width()//2),self.height-43))
        ctrl_surf = self.font_xs.render(
            f"CONTROLLER: {self.wheel_mgr.device_name}   |   [J] RESCAN WHEEL   |   [F11] RES ({self.width}x{self.height})",
            True,
            HUD_GREEN if self.wheel_mgr.active_analog else HUD_DIM,
        )
        self.screen.blit(ctrl_surf, (self.width // 2 - ctrl_surf.get_width() // 2, self.height - 22))

    def _render_about(self):
        self.screen.fill(BG_COLOR)
        rows=[('WIRE GP  /  '+VERSION,HUD_CYAN),('RETRO GRAPHICS. MODERN RACING.',HUD_AMBER),('Created by Tomo Popovic',HUD_DIM),('AI-assisted: Gemini and ChatGPT',HUD_DIM),('Independent experimental project | AS IS',HUD_AMBER),('MIT licence | Python / Pygame / NumPy',HUD_DIM),('7 fictional tracks | 2 renderers | 4 cameras',HUD_GREEN),('Procedural graphics and audio',HUD_DIM),('See README, MANUAL, ARCHITECTURE and REBUILD',HUD_DIM),('[O / ESC] BACK',HUD_AMBER)]
        for i,(text,col) in enumerate(rows):
            surf=(self.font_lg if i==0 else self.font_sm).render(text,True,col)
            self.screen.blit(surf,(max(12,(self.width-surf.get_width())//2),90+i*38))

    def render_session_finish_overlay(self):
        overlay = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        overlay.fill((4, 8, 14, 225))
        self.screen.blit(overlay, (0, 0))

        mode_name = self.SESSION_MODES[self.session_mode_idx]
        is_champ = (mode_name == "CHAMPIONSHIP (7 GP)")
        header = "CHAMPIONSHIP ROUND RESULTS" if is_champ else ("CHECKERED FLAG — GRAND PRIX RESULTS" if mode_name == "GRAND PRIX RACE" else f"{mode_name} — CLASSIFICATION")
        h_surf = (self.font_md if self.width<900 else self.font_lg).render(header, True, HUD_AMBER)
        self.screen.blit(h_surf, (self.width // 2 - h_surf.get_width() // 2, 28))

        def fmt_time(sec):
            if sec is None:
                return "--:--.---"
            m = int(sec // 60)
            s = sec % 60.0
            return f"{m:02d}:{s:06.3f}"

        standings = self.final_standings
        pages=max(1,(len(standings)+9)//10)
        page=min(self.result_page,pages-1)
        shown=list(range(page*10,min((page+1)*10,len(standings))))
        if pages>1:
            page_label=self.font_xs.render(f"PAGE {page+1}/{pages}   [LEFT/RIGHT] ALL RESULTS",True,HUD_DIM)
            self.screen.blit(page_label,(self.width//2-page_label.get_width()//2,64))
        y = 82
        for idx in shown:
            e = standings[idx]
            col = HUD_CYAN if e["is_player"] else e["color"]
            driver_label = e["tag"] if e["is_player"] else f"AI DRIVER {e['tag']}"
            if e.get("dnf") and not e["is_player"]: driver_label += " DNF"
            best_str = fmt_time(e["best_lap"])
            pts_gain = F1_POINTS_TABLE[idx] if (is_champ and idx < len(F1_POINTS_TABLE) and not e.get("dnf") and e.get("finish_time") is not None) else 0
            pts_str = f"   +{pts_gain:02d} PTS" if is_champ else ""
            lap_info = f" L{e.get('laps_completed',0):02d}" if self.session_mode_idx in (2,3,4) else ""
            row = self.font_sm.render(f"P{idx+1:02d}   {driver_label:<18}{lap_info}   BEST: {best_str}{pts_str}", True, col)
            self.screen.blit(row, (self.width // 2 - row.get_width() // 2, y))
            y += 24

        if is_champ:
            champ = self.profile.data.get("championship")
            if champ:
                sorted_champ = sorted(champ["standings"].items(), key=lambda kv: kv[1], reverse=True)
                top_str = "   |   ".join(f"{k}: {v}pts" for k, v in sorted_champ[:5])
                c_hdr = self.font_sm.render(
                    f"CHAMPIONSHIP STANDINGS (ROUNDS COMPLETED: {champ['round_idx']}/{champ['total_rounds']}):",
                    True, HUD_AMBER
                )
                c_row = self.font_sm.render(top_str, True, HUD_GREEN)
                self.screen.blit(c_hdr, (self.width // 2 - c_hdr.get_width() // 2, self.height - 118))
                self.screen.blit(c_row, (self.width // 2 - c_row.get_width() // 2, self.height - 94))
                if champ.get("completed"):
                    win_tag = sorted_champ[0][0]
                    done_msg = self.font_md.render(f"SEASON COMPLETE — CHAMPION: {win_tag}!", True, HUD_CYAN)
                    self.screen.blit(done_msg, (self.width // 2 - done_msg.get_width() // 2, self.height - 68))

        elif mode_name == "QUALIFYING" and self.earned_grid_pos:
            q_msg = self.font_md.render(
                f"QUALIFIED P{self.earned_grid_pos}! Press [ENTER] to Start Grand Prix Race from P{self.earned_grid_pos}",
                True,
                HUD_GREEN,
            )
            self.screen.blit(q_msg, (self.width // 2 - q_msg.get_width() // 2, self.height - 82))

        foot_text = "[ENTER] NEXT / RACE  |  [L] REPLAY  |  [Y] TELEMETRY  |  [N] MENU"
        if self.profile.last_error: foot_text = "SAVE ERROR — check profile permissions / console | [N] MENU"
        foot = self.font_sm.render(foot_text, True, HUD_CYAN)
        self.screen.blit(foot, (self.width // 2 - foot.get_width() // 2, self.height - 36))

    def render_freeze_pause_banner(self):
        title = self.font_md.render("SIMULATION PAUSED", True, HUD_AMBER)
        help_lines = ["[P] Resume  |  [N] Menu  |  [F1] Help  |  [X] Exit"]
        lines = [self.font_sm.render(t, True, HUD_CYAN) for t in help_lines]
        if lines[0].get_width()+32 > self.width-24:
            lines = [self.font_sm.render(t, True, HUD_CYAN) for t in
                     ("[P] Resume  |  [N] Menu", "[F1] Help  |  [X] Exit")]
        surfaces = [title]+lines
        box_w = max(t.get_width() for t in surfaces)+32
        box_h = sum(t.get_height() for t in surfaces)+16+8*len(surfaces)
        bx, by = (self.width-box_w)//2, (self.height-box_h)//2
        pygame.draw.rect(self.screen, (8, 14, 22), (bx, by, box_w, box_h))
        pygame.draw.rect(self.screen, HUD_AMBER, (bx, by, box_w, box_h), 2)
        y=by+12
        for t in surfaces:
            self.screen.blit(t, ((self.width-t.get_width())//2,y))
            y+=t.get_height()+8

    def render_help_overlay(self):
        self.render_controls()

    def handle_menu_key(self, key):
        n_items = 13
        if key in (pygame.K_ESCAPE, pygame.K_x, pygame.K_F10):
            self._save_user_settings()
            self.recorder.close_archive()
            pygame.quit()
            sys.exit(0)
        elif key in (pygame.K_UP, pygame.K_w):
            self.menu_cursor = (self.menu_cursor - 1) % n_items
            self.reset_confirm_timer = 0.0
        elif key in (pygame.K_DOWN, pygame.K_s):
            self.menu_cursor = (self.menu_cursor + 1) % n_items
            self.reset_confirm_timer = 0.0
        elif key in (pygame.K_LEFT, pygame.K_a, pygame.K_RIGHT, pygame.K_d):
            delta = -1 if key in (pygame.K_LEFT, pygame.K_a) else 1
            self.reset_confirm_timer = 0.0
            if self.menu_cursor == 0:
                self.session_mode_idx = (self.session_mode_idx + delta) % len(self.SESSION_MODES)
            elif self.menu_cursor == 1:
                self.earned_grid_pos = self.qualified_key = None
                self.circuit_idx = (self.circuit_idx + delta) % len(CIRCUIT_CATALOG)
                self.track = Track(CIRCUIT_CATALOG[self.circuit_idx])
            elif self.menu_cursor == 2:
                self.camera_mode = (self.camera_mode + delta) % 4
                self._save_user_settings()
            elif self.menu_cursor == 3:
                self.render_mode_idx = (self.render_mode_idx + delta) % len(self.RENDER_MODES)
                self._save_user_settings()
            elif self.menu_cursor == 4:
                self.earned_grid_pos = self.qualified_key = None
                self.ai_count = max(1 if self.SESSION_MODES[self.session_mode_idx] == "CHAMPIONSHIP (7 GP)" else 0, min(19, self.ai_count + delta))
            elif self.menu_cursor == 5:
                self.earned_grid_pos = self.qualified_key = None
                self.ai_level_idx = (self.ai_level_idx + delta) % len(AI_LEVELS)
            elif self.menu_cursor == 6:
                self.race_laps_idx = (self.race_laps_idx + delta) % len(self.LAP_OPTIONS)
            elif self.menu_cursor == 7:
                self.crash_mode_enabled = not self.crash_mode_enabled
                self.car.crash_mode_enabled = self.crash_mode_enabled
            elif self.menu_cursor == 8:
                self.weekend_mode=wk.MODES[(wk.MODES.index(getattr(self,'weekend_mode','CLASSIC'))+delta)%len(wk.MODES)]
                self.earned_grid_pos=self.qualified_key=None
                self._save_user_settings()
            elif self.menu_cursor == 9:
                self.compound=wk.COMPOUNDS[(wk.COMPOUNDS.index(getattr(self,'compound','MEDIUM'))+delta)%len(wk.COMPOUNDS)]
                self._save_user_settings()
            elif self.menu_cursor == 10:
                self.start_session()
            elif self.menu_cursor == 12:
                self._save_user_settings()
                self.recorder.close_archive()
                pygame.quit()
                sys.exit(0)
        elif key in (pygame.K_RETURN, pygame.K_SPACE):
            if self.menu_cursor == 10:
                self.start_session()
            elif self.menu_cursor == 11:
                if self.reset_confirm_timer > 0.0:
                    self.profile.reset_all_scores()
                    self.earned_grid_pos = self.qualified_key = None
                    self.reset_confirm_timer = 0.0
                    self.status_flash_msg = "ALL TRACK RECORDS, CAREER STATS & CHAMPIONSHIP RESET!"
                    self.status_flash_timer = 3.5
                else:
                    self.reset_confirm_timer = 4.0
            elif self.menu_cursor == 12:
                self._save_user_settings()
                self.recorder.close_archive()
                pygame.quit()
                sys.exit(0)
            else:
                self.handle_menu_key(pygame.K_RIGHT)
        elif key == pygame.K_j:
            self.wheel_mgr.rescan()
        elif key == pygame.K_F11:
            self.cycle_resolution()
            self._save_user_settings()

    def _resolve_environment(self):
        c=self.car; track=self.track
        # Near the centerline the footprint cannot touch scenery or tunnel walls.
        if abs(self.lat_offset)<(6.6 if track.pit and track.pit.active(self.dist_along) else 7.3): return
        for _ in range(3):
            hits=list(track.environment.contacts(c.x,c.z,c.y,c.heading))
            if not hits: break
            _,(nx,nz,pen)=min(hits,key=lambda h:h[1][2])
            c.x+=nx*(pen+.025); c.z+=nz*(pen+.025)
            c.speed,c.lat_vel,closing=resolve_velocity(c.speed,c.lat_vel,c.heading,nx,nz)
            self.lap_tracker.invalidate()
            if closing>3. and c.impact_flash<=.04:
                c.impact_flash=.25
                if c.crash_mode_enabled and not c.crashed_out:
                    c.damage_pct=min(100.,c.damage_pct+min(100.,(closing-3.)*2.1))
                    c.crashed_out=c.damage_pct>=100.
                self.audio.play_crash_sfx(min(1.5,closing/30.),self.muted)
                self._spawn_crash_particles(c.x,c.z,math.sin(c.heading)*c.speed,math.cos(c.heading)*c.speed,
                    CAR_MAIN_COLOR,CAR_ACCENT_COLOR,count=12,include_shards=c.crash_mode_enabled,wy=c.y+.45)
            self.track_idx,self.lat_offset,self.dist_along=track.project_point(c.x,c.z,self.track_idx)
            _,_,_,_,elev,slope,bank=track.sample_at_distance(self.dist_along)
            c.y=float(elev+self.lat_offset*math.sin(bank));c.pitch=float(slope);c.roll=float(bank)

    def _simulate_step(self,dt,throttle,brake,steer,using_analog,aero_toggle,override_in,shift_up,shift_down,mode_name,race_laps):
        """Advance one fixed step, without drawing or polling input."""
        st=self.car.strategy
        self.track.wetness=wk.wetness(getattr(self.track,'weekend_mode','CLASSIC'),self.total_session_time)
        servicing=False
        pit=self.track.pit
        if pit:
            self.car.pit_dist=self.dist_along; self.car.pit_route=pit.contains(self.dist_along,self.lat_offset)
        if st and self.race_started and not self.car.crashed_out and not getattr(self.car,'race_inactive',False):
            old_stops=st.stops
            allowed=not pit or not st.requested or not pit.in_box(self.dist_along,self.lat_offset,st.box) or self.track.reserve_pit(self.car,self.ai_cars)
            servicing=allowed and st.tick_pit(dt,self.dist_along,self.lat_offset,self.car.speed,self.car.damage_pct,pit)
            if servicing:
                self.car.power_turn=False; self.car.drive_limit="PIT SERVICE"
                self.car.speed=self.car.lat_vel=self.car.spin_vel=self.car.yaw_rate=0.
                self.car.pedal_throttle=self.car.pedal_brake=0.; self.car.engine_power_kw=0.; self.car.ers_power_kw=0.; self.car.override_active=False; self.car.x_mode_active=False
                self.lap_tracker.invalidate()
            if st.stops>old_stops:
                self.car.damage_pct=0.; self.car.gear=1
                self.presentation_msg=f'PIT COMPLETE: {st.compound} FITTED | STOP {st.stops}'; self.presentation_timer=4.
            if st.fuel<=0. and abs(self.car.speed)<.5 and mode_name!='PRACTICE': self.car.crashed_out=True
        if getattr(self.car,"race_inactive",False):
            # Player is stationary and non-collidable; skip unnecessary physics
            # during accelerated completion of the active field.
            for ai in self.ai_cars:
                ai.update(dt,self.ai_cars,self.car,self.dist_along,self.lat_offset,self.race_started,race_laps,mode_name in ("GRAND PRIX RACE","CHAMPIONSHIP (7 GP)","SPECTATOR GP"))
            self._resolve_ai_contacts(dt)
            for pt in self.particles: pt.update(dt)
            self.particles=[pt for pt in self.particles if pt.life>0.]
            self._update_race_timing(dt,mode_name,race_laps)
            self.recorder.record(self,force=self.session_finished)
            return None
        if not getattr(self.car,"race_inactive",False) and not servicing:
            pit_braking=False
            if (getattr(self,'pit_assist',True) and st and st.requested and self.race_started and not self.car.crashed_out
                    and self.track.pit_contains(self.dist_along,self.lat_offset) and (pit.remaining(self.dist_along,st.box)>=-4 if pit else self.dist_along<=st.box+4)
                    and self.car.gear>=1 and self.car.speed>=0
                    and math.cos(self.car.heading-float(self.track.headings[self.track_idx]))>.8
                    and not (throttle<.05 and brake>.1 and self.car.speed<.35)):
                target=pl.target_speed(pit.remaining(self.dist_along,st.box)) if pit else wk.pit_target_speed(self.dist_along)
                # Throttle is never added; steering and the final service still require the physical strip.
                if self.car.speed>=target-.6:
                    throttle=0.; override_in=False
                    brake=max(brake,min(1.,max(.12,(self.car.speed-target+.8)/3.)))
                    pit_braking=True
            self.car.update(
                dt, throttle, brake, steer, using_analog,
                aero_toggle, override_in, shift_up, shift_down,
                self.track, self.track_idx, self.lat_offset,
                self.dist_along, self.race_started
            )
            if pit_braking: self.car.drive_limit="PIT ASSIST"
            if self.car.power_turn: self.lap_tracker.invalidate()

        self.prev_dist = self.dist_along
        self.track_idx, self.lat_offset, self.dist_along = self.track.project_point(
            self.car.x, self.car.z, self.track_idx
        )
        _, _, _, _, elev_y, slope, bank = self.track.sample_at_distance(self.dist_along)
        self.car.y = float(elev_y + self.lat_offset * math.sin(bank))
        self.car.pitch = float(slope)
        self.car.roll = float(bank)

        # Solid Street-Fence Wall Clamping (for circuits with left/right street fences at +/- 9.1m)
        if not getattr(self.car,"race_inactive",False) and self.track.has_street_fences and (self.lat_offset>9.1 or self.lat_offset<(pit.street_left(self.dist_along) if pit else -9.1)):
            wall_sign = 1.0 if self.lat_offset > 0.0 else -1.0
            wall_limit=9.1 if wall_sign>0 else -(pit.street_left(self.dist_along) if pit else -9.1)
            pen_w = abs(self.lat_offset) - wall_limit
            nrm_w = self.track.normals[self.track_idx]
            self.car.x -= nrm_w[0] * wall_sign * pen_w
            self.car.z -= nrm_w[1] * wall_sign * pen_w
            self.lat_offset = wall_sign * wall_limit

            # Align heading slightly back toward track tangent on wall scrape
            t_head = float(self.track.headings[self.track_idx])
            h_err = (t_head - self.car.heading + math.pi) % (2.0 * math.pi) - math.pi
            self.car.heading += h_err * 0.35
            self.car.lat_vel *= -0.25

            if self.car.speed > 12.0 and self.car.impact_flash <= 0.04:
                scrape_intensity = min(1.4, abs(h_err) * 2.2 + self.car.speed / 85.0)
                self.car.speed *= max(0.72, 1.0 - 0.14 * scrape_intensity)
                self.car.impact_flash = 0.14
                if self.car.crash_mode_enabled and not self.car.crashed_out:
                    wall_dmg = min(65.0, max(2.5, (self.car.speed * abs(math.sin(h_err))) * 1.35))
                    self.car.damage_pct = min(100.0, self.car.damage_pct + wall_dmg)
                    self.audio.play_crash_sfx(scrape_intensity, self.muted)
                    if self.car.damage_pct >= 100.0:
                        self.car.crashed_out = True
                self._spawn_crash_particles(
                    self.car.x, self.car.z,
                    math.sin(self.car.heading) * self.car.speed,
                    math.cos(self.car.heading) * self.car.speed,
                    HUD_AMBER, CAR_MAIN_COLOR, count=10, include_shards=False, wy=self.car.y + 0.45
                )

        # Physical scenery replaces the invisible open-circuit runoff impact.
        # Player only: AI stays on its constrained spline and never visits props.
        if not getattr(self.car,"race_inactive",False) and not servicing:
            self._resolve_environment()

        # Update AI Cars, Car-to-Car Collisions, and Nearest Opponent Doppler Telemetry
        all_ai = self.ai_cars
        nearest_rival_info = None
        nearest_dist = 999.0

        p_vx = math.sin(self.car.heading) * self.car.speed
        p_vz = math.cos(self.car.heading) * self.car.speed
        p_right_x = math.cos(self.car.heading)
        p_right_z = -math.sin(self.car.heading)

        for ai in all_ai:
            ai.update(
                dt, all_ai, self.car, self.dist_along, self.lat_offset,
                self.race_started, race_laps, mode_name in ("GRAND PRIX RACE","CHAMPIONSHIP (7 GP)")
            )
            p_vx = math.sin(self.car.heading) * self.car.speed
            p_vz = math.cos(self.car.heading) * self.car.speed
            dx = self.car.x - ai.x
            dz = self.car.z - ai.z
            dist2 = dx * dx + dz * dz
            d = math.sqrt(dist2)

            # Track nearest AI opponent for spatial + Doppler audio
            if not ai.finished and d < nearest_dist and d > 0.01:
                nearest_dist = d
                a_vx = math.sin(ai.heading) * ai.speed
                a_vz = math.cos(ai.heading) * ai.speed
                # Relative closing speed along line-of-sight
                rel_vx = p_vx - a_vx
                rel_vz = p_vz - a_vz
                closing_mps = (rel_vx * (-dx / d)) + (rel_vz * (-dz / d))
                # Stereo pan (-1 left, +1 right)
                pan = max(-1.0, min(1.0, ((-dx) * p_right_x + (-dz) * p_right_z) / max(4.0, d)))
                nearest_rival_info = (d, closing_mps, pan, ai.rpm)

            # Solid Oriented Bounding Box (OBB) Car-to-Car Collision Solver (5.36m x 1.92m)
            # Discrete SAT contact (not continuous collision detection).
            if self.race_started and d < 6.2 and not ai.finished and not getattr(self.car,"race_inactive",False):
                contact=obb_contact(self.car.x,self.car.z,self.car.heading,ai.x,ai.z,ai.heading)
                if contact:
                    nx,nz,pen=contact
                    ai_fx,ai_fz=math.sin(ai.heading),math.cos(ai.heading)
                    ai_rx,ai_rz=math.cos(ai.heading),-math.sin(ai.heading)
                    a_vx,a_vz=ai_fx*ai.speed,ai_fz*ai.speed
                    rel_vx,rel_vz=p_vx-a_vx,p_vz-a_vz
                    closing=max(0.,-(rel_vx*nx+rel_vz*nz))
                    rel_impact_spd=closing
                    sep=pen+.04
                    self.car.x+=nx*sep*.65
                    self.car.z+=nz*sep*.65
                    nrm=self.track.normals[ai.track_idx]
                    tang=self.track.tangents[ai.track_idx]
                    ai.lat_offset=self.track.clamp_ai_lat(ai,ai.lat_offset-(nx*nrm[0]+nz*nrm[1])*sep*.35)
                    ai.target_lat=ai.lat_offset
                    ai.dist_along=(ai.dist_along-(nx*tang[0]+nz*tang[1])*sep*.35)%self.track.total_length
                    ai.prev_lat=ai.lat_offset
                    ai._sync_world_pose(dt)
                    # Equal-mass inelastic normal impulse projected onto each longitudinal axis.
                    self.car.speed+=closing*.5*(nx*math.sin(self.car.heading)+nz*math.cos(self.car.heading))
                    ai.speed=max(0.,ai.speed-closing*.5*(nx*ai_fx+nz*ai_fz))
                    if self.car.crash_mode_enabled:
                        if rel_impact_spd > 4.2 and self.car.impact_flash <= 0.05:
                            dmg_add = min(100.0, (rel_impact_spd - 3.2) * 2.1)
                            self.car.damage_pct = min(100.0, self.car.damage_pct + dmg_add)
                            self.car.impact_flash = 0.22
                            side_dot = nx * p_right_x + nz * p_right_z
                            self.car.lat_vel += side_dot * min(8.5, rel_impact_spd * 0.42)
                            self.car.spin_vel += side_dot * min(4.2, rel_impact_spd * 0.15)
                            self.car.speed *= max(0.62, 1.0 - rel_impact_spd * 0.011)
                            ai.stun_timer = 1.1

                            mid_x = (self.car.x + ai.x) * 0.5
                            mid_z = (self.car.z + ai.z) * 0.5
                            self._spawn_crash_particles(
                                mid_x, mid_z, (p_vx + a_vx) * 0.5, (p_vz + a_vz) * 0.5,
                                ai.primary_col, CAR_MAIN_COLOR,
                                count=min(28, int(8 + rel_impact_spd * 0.7)),
                                include_shards=(rel_impact_spd > 12.0)
                            )
                            self.audio.play_crash_sfx(rel_impact_spd / 18.0, self.muted)

                            if self.car.damage_pct >= 100.0:
                                self.car.crashed_out = True
                    else:
                        # Arcade Mode (Crash Damage OFF): solid physical block + light sparks, zero DNF
                        if rel_impact_spd > 6.5 and self.car.impact_flash <= 0.02:
                            self.car.impact_flash = 0.12
                            mid_x = (self.car.x + ai.x) * 0.5
                            mid_z = (self.car.z + ai.z) * 0.5
                            self._spawn_crash_particles(
                                mid_x, mid_z, (p_vx + a_vx) * 0.5, (p_vz + a_vz) * 0.5,
                                HUD_AMBER, HUD_CYAN, count=6, include_shards=False
                            )

        if self.race_started:
            self._resolve_ai_contacts(dt)

        # Update 3D Crash Sparks & Debris Particles
        if self.particles:
            for pt in self.particles:
                pt.update(dt)
            self.particles = [pt for pt in self.particles if pt.life > 0.0]

        # Critically damped 3D Chase Camera tracking (follows hills, drops & pitch)
        target_yaw = self.car.heading + self.car.steer_angle * 0.14
        yaw_diff = (target_yaw - self.cam_yaw_smooth + math.pi) % (2.0 * math.pi) - math.pi
        self.cam_yaw_smooth += yaw_diff * min(1.0, 14.0 * dt)

        desired_pitch = -self.car.pitch + 0.10
        self.cam_pitch_smooth += (desired_pitch - self.cam_pitch_smooth) * min(1.0, 10.0 * dt)

        desired_cx = self.car.x - math.sin(self.cam_yaw_smooth) * 8.5
        desired_cy = self.car.y + 2.45 - math.sin(self.car.pitch) * 8.5
        desired_cz = self.car.z - math.cos(self.cam_yaw_smooth) * 8.5
        cam_lerp = min(1.0, 24.0 * dt)
        self.cam_x_smooth += (desired_cx - self.cam_x_smooth) * cam_lerp
        self.cam_y_smooth += (desired_cy - self.cam_y_smooth) * cam_lerp
        self.cam_z_smooth += (desired_cz - self.cam_z_smooth) * cam_lerp

        self.track_idx, self.lat_offset, self.dist_along = self.track.project_point(self.car.x,self.car.z,self.track_idx)
        _,_,_,_,elev_y,slope,bank=self.track.sample_at_distance(self.dist_along)
        self.car.y=float(elev_y+self.lat_offset*math.sin(bank))
        self.car.pitch=float(slope)
        self.car.roll=float(bank)
        self._update_race_timing(dt,mode_name,race_laps)
        self.recorder.record(self,force=self.session_finished)
        return nearest_rival_info

    def _resolve_ai_contacts(self,dt):
        """One bounded SAT pass over active AI pairs, constrained to the spline."""
        active=[ai for ai in self.ai_cars if not ai.finished]
        for i,a in enumerate(active):
            for b in active[i+1:]:
                if (a.x-b.x)**2+(a.z-b.z)**2>6.2**2: continue
                contact=obb_contact(a.x,a.z,a.heading,b.x,b.z,b.heading)
                if contact is None: continue
                nx,nz,pen=contact
                af=(math.sin(a.heading),math.cos(a.heading))
                bf=(math.sin(b.heading),math.cos(b.heading))
                closing=max(0.,-((af[0]*a.speed-bf[0]*b.speed)*nx+(af[1]*a.speed-bf[1]*b.speed)*nz))
                for car,sign,fwd in ((a,1,af),(b,-1,bf)):
                    # Correct in track tangent/normal coordinates rather than teleporting off spline.
                    tang=self.track.tangents[car.track_idx]
                    norm=self.track.normals[car.track_idx]
                    move=sign*(pen+.03)*.5
                    car.dist_along=(car.dist_along+move*(nx*tang[0]+nz*tang[1]))%self.track.total_length
                    car.lat_offset=self.track.clamp_ai_lat(car,car.lat_offset+move*(nx*norm[0]+nz*norm[1]))
                    car.target_lat=car.lat_offset
                    car.prev_lat=car.lat_offset
                    car.speed=max(0.,car.speed+sign*closing*.5*(nx*fwd[0]+nz*fwd[1]))
                    car._sync_world_pose(dt)

    def run(self):
        aero_pressed_last = False
        cam_btn_last = False

        while True:
            raw_dt = self.clock.tick(60) / 1000.0
            dt = min(0.25, max(0.0, raw_dt))

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self._save_user_settings()
                    self.recorder.close_archive()
                    pygame.quit()
                    sys.exit(0)
                elif event.type in (pygame.JOYDEVICEADDED, pygame.JOYDEVICEREMOVED):
                    self.wheel_mgr.rescan()
                    if getattr(self,"home_panel",None)=="controller": self.controller_capture=None; self.controller_device=0; self.controller_message="Device list changed. Restart capture."
                elif event.type == pygame.KEYDOWN:
                    if getattr(self,'archive_open',False):
                        self._archive_key(event.key); continue
                    if self.in_setup_menu and getattr(self,'about_open',False):
                        if event.key in (pygame.K_o,pygame.K_ESCAPE): self.about_open=False
                        elif event.key in (pygame.K_F12,pygame.K_f,pygame.K_F11): self._presentation_key(event.key)
                        continue
                    if self.in_setup_menu and getattr(self,"home_panel",None): self._panel_key(event.key); continue
                    if self.in_setup_menu and getattr(self,'home_open',False): self._home_key(event.key); continue
                    if self._presentation_key(event.key): continue
                    if self.in_setup_menu:
                        if event.key==pygame.K_F1: self.home_panel="controls"; self.help_page=0; continue
                        if event.key==pygame.K_ESCAPE: self.home_open=True; continue
                        self.handle_menu_key(event.key)
                        continue

                    if self.pause_mode==2:
                        if event.key in (pygame.K_LEFT,pygame.K_RIGHT): self.help_page=(getattr(self,"help_page",0)+(-1 if event.key==pygame.K_LEFT else 1))%len(HELP_PAGES)
                        elif event.key in (pygame.K_F1,pygame.K_ESCAPE): self.pause_mode=0; self.fixed_clock.reset()
                        elif event.key in (pygame.K_x,pygame.K_F10): self._save_user_settings(); self.recorder.close_archive(); pygame.quit(); sys.exit(0)
                        continue
                    if event.key==pygame.K_l:
                        self._toggle_replay(); continue
                    if event.key==pygame.K_y and not self.replay_active and self.session_mode_idx!=4:
                        self.telemetry_open=not self.telemetry_open; self.fixed_clock.reset(); continue
                    if event.key==pygame.K_k and not self.replay_active:
                        self._export_telemetry(); continue
                    if event.key==pygame.K_g and not self.replay_active:
                        self.ghost_enabled=not self.ghost_enabled; continue
                    if event.key==pygame.K_F6 and (self.camera_mode==3 or self.session_mode_idx==4) and (self.replay_active or self.session_mode_idx==4):
                        self.tv_director=not self.tv_director; self.director_next=-1.; continue
                    if event.key==pygame.K_RIGHTBRACKET and (self.camera_mode==3 or self.session_mode_idx==4):
                        self.tv_director=False; self.tv_style=(self.tv_style+1)%3; continue
                    if event.key==pygame.K_TAB:
                        self.tv_director=False; self.tv_focus=(self.tv_focus+1)%(len(self.ai_cars)+1); continue
                    if self.replay_active:
                        if event.key in (pygame.K_ESCAPE,pygame.K_n): self._scene_audio(True); self.replay_active=False; self.fixed_clock.reset()
                        elif event.key==pygame.K_SPACE: self.replay_paused=not self.replay_paused
                        elif event.key in (pygame.K_LEFT,pygame.K_RIGHT):
                            self.replay_time+=(-5 if event.key==pygame.K_LEFT else 5); self._scene_audio(True)
                        elif event.key==pygame.K_m: self.muted=not self.muted; self._save_user_settings()
                        elif event.key==pygame.K_c and self.session_mode_idx!=4: self.camera_mode=(self.camera_mode+1)%4
                        elif event.key==pygame.K_v: self.render_mode_idx=(self.render_mode_idx+1)%2
                        continue
                    if self.telemetry_open:
                        if event.key in (pygame.K_ESCAPE,pygame.K_n): self.telemetry_open=False; self.fixed_clock.reset()
                        continue
                    if self.session_mode_idx==4 and event.key in (pygame.K_r,pygame.K_b,pygame.K_t,pygame.K_F8): continue
                    if self.session_finished:
                        if event.key in (pygame.K_LEFT,pygame.K_RIGHT,pygame.K_UP,pygame.K_DOWN):
                            self.result_page=(self.result_page+(-1 if event.key in (pygame.K_LEFT,pygame.K_UP) else 1))%max(1,(len(self.final_standings)+9)//10)
                        elif event.key == pygame.K_RETURN:
                            if self.SESSION_MODES[self.session_mode_idx] == "QUALIFYING":
                                self.session_mode_idx = 2
                            elif self.SESSION_MODES[self.session_mode_idx] == "CHAMPIONSHIP (7 GP)":
                                champ = self.profile.data.get("championship")
                                if champ and champ.get("completed"):
                                    self.in_setup_menu = True
                                    self.session_finished = False
                                    continue
                            self.start_session()
                        elif event.key == pygame.K_n:
                            self.in_setup_menu = True
                            self.session_finished = False
                        continue

                    if event.key == pygame.K_n:
                        self.recorder.close_archive()
                        self._save_user_settings()
                        self.in_setup_menu = True
                        self.audio.update(4200.0, 0.0, False, 0.0, False, None, True)
                    elif event.key == pygame.K_p:
                        self.pause_mode = 0 if self.pause_mode == 1 else 1
                    elif event.key in (pygame.K_F1, pygame.K_ESCAPE):
                        self.pause_mode = 0 if self.pause_mode == 2 else 2
                        self.help_page=0
                    elif event.key in (pygame.K_x, pygame.K_F10) and self.pause_mode in (1, 2):
                        self._save_user_settings()
                        self.recorder.close_archive()
                        pygame.quit()
                        sys.exit(0)
                    elif event.key == pygame.K_F9:
                        self.scenery_detail = not self.scenery_detail
                        self._save_user_settings()
                    elif event.key == pygame.K_c and self.session_mode_idx!=4:
                        self.camera_mode = (self.camera_mode + 1) % 4
                        self._save_user_settings()
                    elif event.key == pygame.K_v:
                        self.render_mode_idx = (self.render_mode_idx + 1) % len(self.RENDER_MODES)
                        self._save_user_settings()
                    elif event.key == pygame.K_j:
                        self.wheel_mgr.rescan()
                    elif event.key in (pygame.K_b,pygame.K_t) and not getattr(self.car,'race_inactive',False):
                        st=self.car.strategy
                        if not st:
                            self.presentation_msg='PIT: select DRY, WET or CHANGEABLE in Weekend Setup'; self.presentation_timer=4.
                        elif event.key==pygame.K_b:
                            st.request(); self.presentation_msg='PIT REQUESTED' if st.requested else 'PIT NOT ARMED'; self.presentation_timer=2.
                        elif st.service_remaining<=0:
                            st.next_compound=wk.COMPOUNDS[(wk.COMPOUNDS.index(st.next_compound)+1)%len(wk.COMPOUNDS)]
                            self.presentation_msg='NEXT TYRES: '+st.next_compound; self.presentation_timer=2.
                    elif event.key == pygame.K_r:
                        if self.session_mode_idx == 0 or not self.car.crashed_out:
                            self.reset_car()
                    elif event.key == pygame.K_BACKSPACE:
                        self.start_session()
                    elif event.key == pygame.K_m:
                        self.muted = not self.muted
                        self._save_user_settings()
                    elif event.key == pygame.K_F2:
                        self.car.assist_auto_gear = not self.car.assist_auto_gear
                        self._save_user_settings()
                        self.presentation_msg="AUTO GEAR: "+("ON" if self.car.assist_auto_gear else "OFF"); self.presentation_timer=1.8
                    elif event.key == pygame.K_F3:
                        self.car.assist_brake = not self.car.assist_brake
                        self._save_user_settings()
                        self.presentation_msg="BRAKE ASSIST: "+("ON" if self.car.assist_brake else "OFF"); self.presentation_timer=1.8
                    elif event.key == pygame.K_F4:
                        self.car.assist_auto_aero = not self.car.assist_auto_aero
                        self._save_user_settings()
                        self.presentation_msg="AUTO AERO: "+("ON" if self.car.assist_auto_aero else "OFF"); self.presentation_timer=1.8
                    elif event.key == pygame.K_F5:
                        self.car.assist_tc_abs = not self.car.assist_tc_abs
                        self._save_user_settings()
                        self.presentation_msg="TC + ABS: "+("ON" if self.car.assist_tc_abs else "OFF"); self.presentation_timer=1.8
                    elif event.key == pygame.K_F6:
                        self.car.assist_pace_notes = not self.car.assist_pace_notes
                        self._save_user_settings()
                        self.presentation_msg="PACE NOTES: "+("ON" if self.car.assist_pace_notes else "OFF"); self.presentation_timer=1.8
                    elif event.key == pygame.K_F7:
                        self.car.assist_racing_line = not self.car.assist_racing_line
                        self._save_user_settings()
                        self.presentation_msg="RACING LINE: "+("ON" if self.car.assist_racing_line else "OFF"); self.presentation_timer=1.8
                    elif event.key == pygame.K_F8:
                        self.crash_mode_enabled = not self.crash_mode_enabled
                        self.car.crash_mode_enabled = self.crash_mode_enabled
                        if not self.crash_mode_enabled and not self.lap_tracker.dnf:
                            self.car.damage_pct = 0.0
                            self.car.crashed_out = False
                        self._save_user_settings()

            if self.reset_confirm_timer > 0.0:
                self.reset_confirm_timer = max(0.0, self.reset_confirm_timer - dt)
            if self.status_flash_timer > 0.0:
                self.status_flash_timer = max(0.0, self.status_flash_timer - dt)
            if self.new_record_banner_timer > 0.0:
                self.new_record_banner_timer = max(0.0, self.new_record_banner_timer - dt)

            if self.in_setup_menu:
                self.fixed_clock.reset()
                if not (getattr(self,"archive_open",False) and self.archive_view is not None):
                    self.audio.update(4200.0, 0.0, False, 0.0, False, None, True)
                if getattr(self,'archive_open',False): self.render_archive_library(dt)
                elif getattr(self,'home_panel',None)=='garage': self.render_garage(dt)
                elif getattr(self,'home_panel',None)=='settings': self.render_settings()
                elif getattr(self,'home_panel',None)=='controller': self.render_controller()
                elif getattr(self,'home_panel',None)=='controls': self.render_controls()
                elif getattr(self,'home_open',False) and not self.about_open: self.render_home()
                else: self.render_setup_menu()
                self._presentation_notice(dt)
                pygame.display.flip()
                continue

            if self.replay_active:
                self.fixed_clock.reset()
                self._render_replay(dt); self._presentation_notice(dt); pygame.display.flip(); continue
            if self.telemetry_open:
                self.fixed_clock.reset(); self.audio.update(4200.,0.,False,0.,False,None,True)
                self._render_telemetry(); self._presentation_notice(dt); pygame.display.flip(); continue
            keys = pygame.key.get_pressed()
            mode_name = self.SESSION_MODES[self.session_mode_idx]
            race_laps = self.LAP_OPTIONS[self.race_laps_idx]

            sim_start=time.perf_counter()
            if self.pause_mode == 0 and not self.session_finished:
                nearest_rival_info = None
                steps = self.fixed_clock.consume(raw_dt)
                if self.player_terminal_since is not None:
                    steps = min(48,steps*8)  # same 120 Hz steps, accelerated field completion
                dt = self.fixed_clock.step
                for _ in range(steps):
                    if self.session_finished or self.in_setup_menu or self.pause_mode:
                        break
                    if not self.race_started:
                        self.start_timer += dt
                        new_lights = min(5, int(self.start_timer / 0.75) + 1)
                        if new_lights > self.red_lights_lit:
                            self.red_lights_lit = new_lights
                            self.audio.play_start_beep(go_signal=False, muted=self.muted)
                        if self.start_timer >= 4.35:
                            self.race_started = True
                            self.go_banner_timer = 1.4
                            self.audio.play_start_beep(go_signal=True, muted=self.muted)
                    elif self.go_banner_timer > 0.0:
                        self.go_banner_timer = max(0.0, self.go_banner_timer - dt)

                    kb_throttle,kb_brake,kb_steer,kb_up,kb_down=keyboard_controls(keys,pygame,getattr(self,'keyboard_wasd',False))

                    j_steer, j_throt, j_brk, j_aero, j_ovrd, j_sup, j_sdn, j_cam = self.wheel_mgr.read_controls()

                    if j_cam and not cam_btn_last and self.session_mode_idx!=4:
                        self.camera_mode = (self.camera_mode + 1) % 4
                        self._save_user_settings()
                    cam_btn_last = j_cam

                    kb_active = (kb_throttle > 0.0 or kb_brake > 0.0 or abs(kb_steer) > 0.0)
                    using_analog = self.wheel_mgr.active_analog and not kb_active

                    if using_analog:
                        throttle, brake, steer = j_throt, j_brk, j_steer
                    else:
                        throttle, brake, steer = kb_throttle, kb_brake, kb_steer

                    aero_now = bool(keys[pygame.K_SPACE]) or j_aero
                    aero_toggle = aero_now and not aero_pressed_last
                    aero_pressed_last = aero_now

                    override_in = bool(keys[pygame.K_LSHIFT] or keys[pygame.K_e]) or j_ovrd
                    shift_up = kb_up or j_sup
                    shift_down = kb_down or j_sdn

                    nearest_rival_info=self._simulate_step(dt,throttle,brake,steer,using_analog,
                        aero_toggle,override_in,shift_up,shift_down,mode_name,race_laps)
            else:
                self.fixed_clock.reset()
                self.audio.update(4200.0, 0.0, False, 0.0, False, None, True)

            self._perf_sim=(time.perf_counter()-sim_start)*1000
            self.render_world()
            if self.pause_mode==0 and not self.session_finished: self._scene_audio()
            self.render_hud()
            self._perf_frame=raw_dt*1000
            if getattr(self,"adaptive_quality",False) and self.pause_mode==0 and not self.session_finished:
                self._adaptive.update(raw_dt,self.quality_idx)
            self._render_performance()
            if self.session_mode_idx!=4 and self.camera_mode==3: self._draw_tv_label()
            self.render_start_lights_hud()
            if self.session_mode_idx!=4: self.render_crash_banner()
            if self.session_finished:
                self.render_session_finish_overlay()
            elif self.pause_mode == 1:
                self.render_freeze_pause_banner()
            elif self.pause_mode == 2:
                self.render_help_overlay()

            self._presentation_notice(min(.25,max(0.,raw_dt)))
            pygame.display.flip()


def executable_smoke_test(capture_dir=None):
    """Native dummy-SDL gate, including full grids and all renderer/camera combinations."""
    import os, tempfile, json, time, traceback
    os.environ.setdefault('SDL_VIDEODRIVER','dummy'); os.environ.setdefault('SDL_AUDIODRIVER','dummy')
    out=Path(capture_dir) if capture_dir else None
    if out: out.mkdir(parents=True,exist_ok=True)
    started=time.perf_counter(); report={'release':VERSION,'status':'FAIL','world_cases':0,'screens':[]}
    global ProfileSaveManager
    original=ProfileSaveManager
    try:
        if pygame is None: raise RuntimeError('Pygame/SDL unavailable')
        report['pygame']=pygame.version.ver; report['sdl']=list(pygame.get_sdl_version())
        with tempfile.TemporaryDirectory() as tmp:
            profile=original(Path(tmp)/'profile.json'); profile.data['settings']['res_idx']=0
            ProfileSaveManager=lambda: profile
            g=WireGPGame(); g.muted=True; g.ai_count=19
            def capture(name,draw):
                draw(); pygame.display.flip()
                if out:
                    filename=name+'.png'; pygame.image.save(g.screen,str(out/filename)); report['screens'].append(filename)
            g._open_controller()
            for name,draw in [('home',g.render_home),('settings',g.render_settings),('garage',g.render_garage),('controls',g.render_controls),('controller',g.render_controller)]: capture(name,draw)
            g.home_panel=None
            report["controller_screen"]="PASS"
            for circuit in range(len(CIRCUIT_CATALOG)):
                g.circuit_idx=circuit; g.session_mode_idx=2; g.start_session(); g.race_started=True
                for mode in (0,1):
                    g.render_mode_idx=mode
                    for cam in range(4):
                        g.camera_mode=cam
                        g.render_world(); g.render_hud(); pygame.display.flip(); report['world_cases']+=1
                        if out and cam==0 and mode==1:
                            filename=f'{g.track.circuit_def["id"].lower()}-solid.png'; pygame.image.save(g.screen,str(out/filename)); report['screens'].append(filename)
            g.weekend_mode='DRY'; g.session_mode_idx=0; g.ai_count=0; g.start_session(); g.race_started=True
            pit=g.track.pit; assert pit and g.track.pit_revision==pl.REVISION
            d=70.; lat=pl.SERVICE; i,p,n,h,y,sl,b=g.track.sample_at_distance(d)
            g.track_idx=i;g.dist_along=d;g.lat_offset=lat;g.car.x,g.car.z=p+n*lat;g.car.heading=h;g.car.y=y+lat*math.sin(b);g.car.pitch=sl;g.car.roll=b;g._snap_camera_to_car()
            g.car.strategy.requested=True;g.car.strategy.next_compound='SOFT';g.car.speed=15.;g.pit_assist=True
            g.camera_mode=0;g.render_mode_idx=1
            capture('pit-approach',lambda:(g.render_world(),g.render_hud()))
            for _ in range(120*25):
                g._simulate_step(1/120,1,0,0,False,False,False,False,False,'PRACTICE',3)
                if g.car.strategy.stops: break
            assert g.car.strategy.stops==1 and g.car.strategy.compound=='SOFT'
            report['pit_scene']='PASS'
            g.quality_idx=0; g.render_scale_idx=0; g.camera_mode=2; g.render_mode_idx=1
            g.render_world(); g.render_hud(); pygame.display.flip()
            assert g._perf_scale==.75 and (g.width,g.height)==g.screen.get_size()
            report["scaled_scene"]="PASS"
            g.recorder.close_archive()
        report['status']='PASS'
        return 0
    except Exception:
        report['error']=traceback.format_exc()
        if sys.stderr is not None: print(report['error'],file=sys.stderr)
        return 1
    finally:
        ProfileSaveManager=original
        if pygame is not None: pygame.quit()
        report['elapsed_s']=round(time.perf_counter()-started,3)
        if out: (out/'smoke-report.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')

if __name__ == "__main__":
    if '--version' in sys.argv:
        if sys.stdout is not None: print(VERSION)
        sys.exit(0)
    if '--smoke-test' in sys.argv:
        import argparse
        parser=argparse.ArgumentParser(); parser.add_argument('--smoke-test',action='store_true'); parser.add_argument('--capture-dir')
        args=parser.parse_args(); sys.exit(executable_smoke_test(args.capture_dir))
    WireGPGame().run()
