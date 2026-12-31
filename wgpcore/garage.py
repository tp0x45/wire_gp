"""Presentation-only garage, help and settings data (no pygame dependency)."""
from .identity import TEAMS

SETTINGS = (
    ('Resolution','res_idx'), ('Display mode','fullscreen'), ('Renderer','render_mode_idx'),
    ('Scenery detail','scenery_detail'), ('HUD','compact_hud'), ('Dynamic Chase FOV','dynamic_fov'),
    ('Graphics quality','quality_idx'), ('Adaptive quality','adaptive_quality'), ('3D render scale','render_scale_idx'), ('Performance monitor','perf_overlay'), ('Engine audio','muted'), ('Whole-session recording','archive_session'), ('Keyboard layout','keyboard_wasd'), ('Pit stop assist','pit_assist'), ('FPS display','show_fps'),
)
HELP_PAGES = (
 ('DRIVING',(('Arrows (default)','Drive; WASD layout optional in Settings'),('Wheel / joystick / J','Controller Setup / rescan USB devices'),('Space / mapped button','Manual Active Aero X/Z toggle in zone'),('E / left Shift / mapped','Hold ERS boost under throttle'),('A / Z / paddles','Shift up/down with auto gear OFF (F2)'),('F2 / F3','Auto gear / brake assist'),('F4 / F5','Active Aero assist / TC+ABS (driving)'),('F6 / F7 / F8','Pace notes / racing line / damage'),('Up + Down + steer','Power Turn below 5 km/h'),('P / F1 / Esc','Pause / help / resume'),('R / Backspace / N','Recover / restart / menu'),('X / F10','Exit from menu or pause/help'))),
 ('DISPLAY & GARAGE',(('F11','Cycle six resolutions (4:3 and 16:9)'),('F / F12','Fullscreen / save PNG screenshot'),('V / C','Renderer / camera (Spectator fixed TV)'),('H / F9','Compact / Full HUD; scenery detail'),('M / , / .','Mute / quality / performance monitor'),('Home: Settings','Display, audio, recording and FPS options'),('Home: Team Garage','Left/right livery; V preview renderer'),('Garage: Space / A','Pause rotation / preview aero X or Z'),('Garage: Enter / Esc','Confirm livery / cancel selection'),('I / O (home/setup)','Cycle livery / About'),('F4 / F5 (setup)','Dynamic FOV / full-session recording'),('Home / setup: F1','Open this controls guide'))),
 ('STRATEGY & REPLAY',(('B / T','Arm pit request / select next tyre'),('Pit lane','Left before line; 80 km/h; amber box 10 (assist optional)'),('L','Open/close rolling 180-second replay'),('Space / Left / Right','Replay play/pause / seek 5 seconds'),('G / Y / K','Ghost / lap telemetry / export CSV'),('U','Export rolling replay (JSON.GZ)'),('Home: Replay Library','Open saved JSON.GZ / JSONL.GZ'),('Tab / ]','TV focus / TV shot; cancel auto director'),('F6 (Spectator / TV replay)','Toggle automatic TV director'),('Esc (archive)','Return to library, then Home'),('Enter (results)','Next session; arrows browse results'),('Exports','~/.wire_gp_exports/'))),
)
SPONSORS=('APEX LABS','ORBIT DATA','VECTOR WORKS','ION DRIVE','COASTAL TECH','NOVA SYSTEMS','PULSE LAB','POLAR GRID','CARBON LAB','AZURE DYNAMICS')

def sponsor_for(name):
    return next((s for t,s in zip(TEAMS,SPONSORS) if t[1]==name),'WIRE GP')

def aero_flap(x_mode):
    """Local front flap, existing X/Z positions, shared between full and cockpit models."""
    y,z=(.16,2.34) if x_mode else (.22,2.28)
    return ((-.86,y,z),(.86,y,z),(.86,y-.02,z+.14),(-.86,y-.02,z+.14))

def close_detail_faces(primary,accent,shape):
    """Additional visual-only multi-element wing, floor edge and helmet stripe."""
    if shape=='CLASSIC': return []
    faces=[]
    for s in (-1,1):
        def mirror(pts): return [(s*x,y,z) for x,y,z in pts]
        faces.extend([(mirror([(.34,.18,2.20),(.80,.20,2.20),(.82,.16,2.35),(.34,.15,2.35)]),accent),
                      (mirror([(.32,.12,-1.65),(.76,.12,-1.65),(.76,.12,.35),(.40,.12,.45)]),(47,57,65)),
                      (mirror([(.44,.76,-2.39),(.50,.76,-2.39),(.50,.89,-2.37),(.44,.89,-2.37)]),primary)])
    faces.append(([(-.035,.758,.155),(.035,.758,.155),(.035,.583,.027),(-.035,.583,.027)],accent))
    return faces
