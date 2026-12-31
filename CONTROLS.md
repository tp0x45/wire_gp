# WIRE GP v2.0.0-rc9 — Controls quick reference

> RC9 public source candidate: independent display names, AI-assisted credits, MIT and distribution notices; simulation, saved profile keys and revisions unchanged from RC8. Historical names and evidence below refer to their original versions. See [README](README.md) and [PUBLIC_RELEASE](PUBLIC_RELEASE.md).


## RC8 controls note

No key changes. A/Z shift in manual mode; F2 auto, F3 brake assist, F4 auto aero, F5 TC/ABS, F6 pace notes in driving, F7 racing line, B/T pit/tyres. High-speed digital steering builds more gradually; analog calibration unchanged. Optional pace note can display BRAKE NOW and distance; it is not auto braking. Race Weekend AI SKILL LEVEL now cycles ten choices 70–110%. See [TRACK_DESIGN](TRACK_DESIGN.md).

---
## RC7 current driving note

A/Z remains the default manual shift pair; F2 toggles Auto. New upshift cue is 12,500 RPM, rev taper 13,500–14,000 RPM, auto kickdown prevents unnecessarily high gears. F3 Brake Assist remains independent of F2 and F4 auto aero. Hold E/Left Shift only when boost is wanted. H toggles Full HUD, which now shows realized ICE and ERS kW in live chase/halo view; Compact is unchanged apart from occasional REV LIMIT. Pit commands below remain valid. [PHYSICS](PHYSICS.md).

---

## RC6 pit controls (current)

T selects the next compound; B requests/cancels. In DRY/WET/CHANGEABLE, enter the cyan branch **left before the timing line**, slow to 80 km/h and stop in amber box 10 at +120 m. Optional Pit stop assist brakes but does not steer. Wait for TYRES FITTED, exit right. H remains Compact/Full; F1 in-game Controls is updated. C / Tab / ] / F6 retain previous camera/director behaviour; TV follows a servicing target with a close pit shot. A/Z remain default; Power Turn unavailable on the active pit surface. See [Manual](MANUAL.md). Prior right-strip instructions apply only to legacy geometry.

---

## RC5 current driving controls (supersede historical Q/Z and WASD defaults)

| Key | Action |
|---|---|
| Up / W | Throttle |
| Down / S | Brake; reverse at rest |
| Left / Right | Steering |
| **A / Z** | Manual gear up / down (F2 auto gear OFF); Q also upshifts |
| Up + Down + Left/Right | Power Turn at under 5 km/h; release any input to stop |
| B / T | Request pit / choose next compound in DRY, WET or CHANGEABLE |
| H | Compact / Full redesigned HUD |
| . | Performance monitor (includes dropped wall time) |
| Settings → Keyboard layout | ARROWS / AZ (default), or WASD / QZ |
| Settings → Pit stop assist | Optional automatic approach braking, ON by default |

Garage A still previews aero; menu arrows retain their contextual functions. Controller paddles and analog mapping are unchanged. F1 opens the updated in-game help. See [Manual](MANUAL.md).

---

## RC4 controller setup (keyboard navigation)

| Key | Action |
|---|---|
| Up / Down | Select row |
| Left / Right | Change mode, capture device, dead zone or response |
| Enter | Start/advance calibration, capture button, or Save & Back |
| Backspace | Clear selected axis/button mapping |
| J | Rescan USB controllers |
| Esc | Cancel active capture, then discard draft/back |
| F11 / F / F12 | Resolution / fullscreen / screenshot |

Analog bindings are configured by the player; there are no fixed numbered button defaults. See [Input Devices](INPUT_DEVICES.md). Keyboard remains available.

---

## RC3 changes

No new keyboard commands. Settings → Adaptive quality toggles the live-only governor; selected Graphics quality is the ceiling. Comma cycles the selected profile and resets the governor; period shows effective quality. F8 controls mechanical damage, not solid-environment contact. M mute in replay and live as before. See Manual for interaction.

---

## RC2 additions (current)

| Key | Context | Action |
|---|---|---|
| `,` (comma) | Home, Setup, Settings, driving, replay, archive | Cycle LOW/BALANCED/HIGH/ULTRA (saved) |
| `.` (period) | Same | Toggle performance monitor (saved; shown in world/replay) |
| M | Driving, rolling replay, archived playback | Mute/unmute; archive mute is local to playback |
| F9 | Setup/driving | Full/reduced scenery preference; LOW caps detail |
| F10 / X | Existing menu/pause/help contexts | Exit, unchanged |

Home → Settings: Graphics quality, 3D render scale (AUTO/100/75/50), Performance monitor. F11 still resolution, F fullscreen. All older driving shortcuts preserved. Replay sound is reconstructed; Space pauses silently and arrows seek. F1 guide updated. See [Manual](MANUAL.md) and [Performance](PERFORMANCE.md). Earlier release notes below are historical.

---


RC1 retains the v1.9.3 design and commands unchanged. Current release validation and display fallback are documented in [MANUAL.md](MANUAL.md) and [RELEASE_CHECKLIST.md](RELEASE_CHECKLIST.md).

![Controls screen](images/51_v193_controls_800.png)

The following table mirrors the in-game guide. Controls are context-sensitive; see [Manual](MANUAL.md) for full procedures.

## Driving

| Key/context | Action |
|---|---|
| Arrows (default) / WASD (optional layout) | Throttle, brake/reverse, steering |
| Wheel / joystick | Explicit calibration in Home: Controller Setup |
| Space / mapped button | Manual Active Aero X/Z toggle in zone |
| E / left Shift / mapped button | Hold ERS boost under throttle |
| A / Z / paddles | Shift up/down with auto gear OFF (Q alias) |
| F2 / F3 | Auto gear / brake assist |
| F4 / F5 | Active Aero assist / TC+ABS (driving) |
| F6 / F7 / F8 | Pace notes / racing line / damage |
| R / J | Recover (not terminal DNF) / rescan USB controllers |
| P / F1 / Esc | Pause / help / resume |
| Backspace / N | Restart session / return to setup |
| X / F10 | Exit from menu or pause/help |

## Display & Garage

| Key/context | Action |
|---|---|
| F11 | Cycle six resolutions (4:3 and 16:9) |
| F / F12 | Fullscreen / save PNG screenshot |
| V / C | Renderer / camera (Spectator fixed TV) |
| H / F9 | Compact HUD / scenery detail |
| M | Mute audio while driving |
| Home: Settings | Display, audio, recording and FPS options |
| Home: Team Garage | Left/right livery; V preview renderer |
| Garage: Space / A | Pause rotation / preview aero X or Z |
| Garage: Enter / Esc | Confirm livery / cancel selection |
| I / O (home/setup) | Cycle livery / About |
| F4 / F5 (setup) | Dynamic FOV / full-session recording |
| Home / setup: F1 | Open this controls guide |

## Strategy & Replay

| Key/context | Action |
|---|---|
| B / T | Arm pit request / select next tyre |
| Pit route | Left side; 80 km/h; stop in assigned amber box (legacy recordings: right strip) |
| L | Open/close rolling 180-second replay |
| Space / Left / Right | Replay play/pause / seek 5 seconds |
| G / Y / K | Ghost / lap telemetry / export CSV |
| U | Export rolling replay (JSON.GZ) |
| Home: Replay Library | Open saved JSON.GZ / JSONL.GZ |
| Tab / ] | TV focus / TV shot; cancel auto director |
| F6 (Spectator / TV replay) | Toggle automatic TV director |
| Esc (archive) | Return to library, then Home |
| Enter (results) | Next session; arrows browse results |
| Exports | ~/.wire_gp_exports/ |

## Menu navigation

Home: Up/Down and Enter; Setup: Up/Down select, Left/Right change, Enter start/confirm, Esc Home; Settings: Up/Down select, Left/Right or Enter change, Esc Home. Controls: Left/Right page, F1/Esc closes. Garage: selection is tentative until Enter; Esc restores previous livery. V in Garage changes global renderer. X/F10 quits from Home or Setup or paused driving. F11 cycles six resolutions in all main contexts.
