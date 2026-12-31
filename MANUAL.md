# WIRE GP — Illustrated Pilot’s Field Manual (v2.0.0-rc9)

> RC9 public source candidate: independent display names, AI-assisted credits, MIT and distribution notices; simulation, saved profile keys and revisions unchanged from RC8. Historical names and evidence below refer to their original versions. See [README](README.md) and [PUBLIC_RELEASE](PUBLIC_RELEASE.md).


## RC8 — Faster opponents and redesigned circuits

![New Adriatic environment](images/99_rc8_adriatic.png)

In Race Weekend select AI SKILL LEVEL: NOVICE 70%, ROOKIE 78%, SPORT 85%, CLUB 88%, EXPERT 92%, PRO 96%, ELITE 100%, ACE 103%, MASTER 106%, LEGEND 110%. Start at CLUB or PRO, then try ELITE or ACE. At 88%, the AI is deliberately slower through corners, but now uses much more straight-line performance and energy; it is no longer limited to ~266 km/h on Adriatic in the isolated benchmark. For a fair comparison run CLASSIC, same weather/assists and three clean laps; compare best times, not a single overtake. If you are consistently faster, increase one level.

On approach to curves follow 200/150/100/50 boards, lift, brake earlier, and release brake progressively before turning. The HUD displays the first upcoming significant turn and distance and may show BRAKE NOW. This is advice only: F3 OFF means you must brake yourself. Digital steering is more progressive at speed; analog calibration remains unchanged. Asphalt runoff offers some recovery grip; gravel slows the car and reduces grip; all off-track excursions invalidate a timed lap. Barriers are physical even when damage is disabled. Do not rely on runoff to complete a valid lap.

![Adriatic start straight and pit complex](images/100_rc8_adriatic_straight.png)

Pit procedure unchanged: DRY/WET/CHANGEABLE, T selects tyres, B requests stop, enter left before timing line, 80 km/h, stop at amber BOX 10, wait for TYRES FITTED, exit right. CLASSIC has no active pit service. A/Z manual gear, F2 auto, F3 brake assist, F4 aero assist, F5 TC/ABS, E/Shift ERS and H Compact/Full HUD retained. Recommended first test: Practice on Adriatic, CLASSIC, Auto Gear ON, Brake Assist OFF, Auto Aero ON, TC/ABS ON, AI 88% then 100%, 800×600 LOW/AUTO on slow hardware. Keep a safe braking margin and compare clean laps. See [TRACK_DESIGN](TRACK_DESIGN.md) for physical details. Earlier sections are historical; RC8 archives RC7 bests.

---
## RC7 — Driving the recalibrated car

The automatic gearbox now uses all eight ratios on long X-mode straights without ERS. For the first playtest choose **Adriatic (7), PRACTICE, CLASSIC or DRY, zero AI**, F2 auto gear ON, F3 Brake Assist OFF, F4 auto aero ON, F5 TC/ABS ON. Leave damage ON for normal driving. Use arrows to drive, and hold E or Left Shift for ERS only when desired. On the main straight, first try full throttle without ERS; expect a quicker G4→G5 near 213 km/h, G5→G6 near 246, G6→G7 near 275 and G7→G8 near 295 when accelerating. In manual mode F2 OFF, A up / Z down (Q is an alias); cockpit shift flash at 12,500 RPM, rev taper from 13,500 to 14,000. Do not hold a low gear against the limiter. X means low resistance on eligible straights; it does not imply boost. ERS battery is finite. H selects Full HUD to see estimated ICE/ERS kW in live non-cockpit view; Compact preserves the open view. REV LIMIT and LAUNCH LIMIT are diagnostic labels, not failures. Braking distances and approach speeds need relearning; the pace note estimates a nominal or corner approach speed, not a promised top speed. Brake before the next corner; do not try to repeat the numerical endpoint with a late brake.

![Measured unboosted main-straight endpoint](images/90_rc7_adriatic_no_ers.png)

![Measured boosted endpoint, cockpit](images/91_rc7_adriatic_ers.png)

The pictured test begins at 200 km/h, −300 m before the timing line, and ends 600 m later. These are actual offline draw calls, not SDL captures or complete lap times. RC6 pit instructions below are still valid in RC7: in DRY/WET/CHANGEABLE choose T then B, enter LEFT before the line, speed limit 80 km/h, stop at amber BOX 10, wait for TYRES FITTED, exit right. CLASSIC has no separate pit. [PHYSICS](PHYSICS.md) explains calibration and old record migration. RC5 and earlier pit-strip instructions are historical.

---

## RC6 — Try the new separate pit lane

![Pit complex plan](images/architecture/12_pit_layout.svg)

1. Home → Settings: Pit stop assist ON, HUD COMPACT, LOW/AUTO if using a modest PC. Race Weekend: PRACTICE, VELOCE, DRY, MEDIUM, 0 opponents. CLASSIC retains original road and does not enable pit service.
2. Press T until NEXT SOFT, then B. Drive a lap until you see the PIT 80 marker **on the left before the start/finish line** (entry begins 220 m before the timing line). Slow early, steer left into the cyan branch. Do not try to cross the wall from the main straight.
3. Follow the separate asphalt past the garages and wall. Stay below 80 km/h. The small HUD shows the remaining distance to your amber **box 10**, which is 120 m after the timing line. As you approach it, move toward the garage side of the lane. Keep the car parallel and use gentle throttle; the optional assist brakes but does not steer.
4. Stop inside the amber rectangle. Wait through SERVICE; the engine holds the car for 2.5 s plus repair time. Watch TYRES FITTED, current compound SOFT, WEAR 0% and STOPS 1. A car sharing your box may require waiting clear of the fast lane. If you miss it, carefully reverse when clear; or continue and try next lap.
5. Release the brake, steer into the fast lane, follow the cyan exit as it curves right, look for traffic, and merge. The pit limiter releases outside the alternate paved route. No refuelling. A pit lap counts toward the race but is not a best lap. In TV and replay, a servicing target gets an elevated pit shot. M mutes all procedural audio.

![Left entry](images/83_rc6_entry.png)
![Separate fast lane](images/84_rc6_fastlane.png)
![Box 10 approach](images/85_rc6_box.png)
![Actual service in TV](images/86_rc6_tv_service.png)
![Actual fitted SOFT tyres](images/87_rc6_fitted.png)
![Wireframe exit](images/88_rc6_exit.png)

These are actual offline game render calls during a continuous numerical test-driver pass, not SDL screenshots. For the precise design and limitations, see [PIT_LANE.md](PIT_LANE.md). Earlier RC5 pit-strip instructions below are historical and apply only to old recordings/legacy geometry, **not RC6 sessions**. All other RC5 driving/HUD controls remain valid.

---

## RC5 — Driving controls, tyre-change practice and unobstructed HUD

### Quick start: try a tyre change

1. In Home → Settings choose **Pit stop assist: ON** and **HUD: COMPACT**. In Race Weekend choose **PRACTICE**, VELOCE, DRY, MEDIUM, and zero opponents. Classic mode does not enable tyre/fuel strategy.
2. Start driving. Press T until the desired NEXT compound appears (SOFT → MEDIUM → HARD → INTER → WET → SOFT). Press B to request service; a small pit panel shows entry distance and next compound.
3. After the start/finish line, steer right into the cyan strip (25–235 m, lateral offset 4.7–8 m). Approach at or below 80 km/h. Keep the car parallel to the road and use gentle throttle as needed. Pit assist will progressively reduce throttle and brake towards the amber box; it does not steer. You can also brake manually.
4. Stop in the amber box around 190 m (within ±4 m, speed below 0.8 m/s). The car is held during the 2.5-second tyre service, plus time for repairs. The countdown and selected compound are visible. Do not press B to cancel while approaching unless you intend to abandon the request.
5. Wait for TYRES FITTED; the compound changes, wear resets to 0%, STOPS increases by one, and repairable damage is cleared. Release brake, accelerate and merge left safely. There is no refuelling and no physically separate pit lane. If you miss the box, stop and carefully reverse into it or try again next lap.

![RC5 pit approach](images/77_rc5_pit_approach.png)
![RC5 actual service countdown](images/78_rc5_pit_service.png)
![RC5 completed service](images/79_rc5_pit_complete.png)

![RC5 cockpit after service — clear road and wheel instruments](images/82_rc5_pit_cockpit.png)

### Driving layout and Power Turn

Default: arrows for steering/gas/brake, **A upshift / Z downshift** (Q also upshifts). W/S remain optional pedals. F2 toggles automatic gear. Settings → Keyboard layout restores WASD / QZ if desired. Hold Up + Down + Left or Right while nearly stationary (below 5 km/h) to make a low-speed rotating arc. The same works with calibrated analog pedals and steering. Release either pedal or steer to stop turning. This is a simplified recovery feature, not a faithful stationary F1 tyre model; contacts remain active and the lap becomes invalid. Power Turn is blocked during an active/requested pit service strip, when out of fuel, before green and after a terminal crash. Normal reverse: brake/down while stationary; hold throttle/up to slow reverse and return to first gear. R recovery restrictions are unchanged.

### HUD

H toggles Compact/Full. Compact uses only small corner displays: lap/position/time, FPS (if enabled), speed, gear (A auto / M manual), RPM, aero and ERS. In strategy modes tyre wear, current/next compound, fuel, wetness, stops and pit instructions remain visible. Serious pace warnings remain if F6 is enabled. Full adds three standings rows, basic assist status, grip/damage and a small radar (hidden in cockpit and during active pit request/service). The cockpit keeps its wheel instruments. Use F1 for shortcuts, period for optional performance detail; these overlays intentionally consume more space. Full/Compact are both smaller than RC4's Full HUD. The TV tower and replay timeline also use less screen area.

![RC5 Compact HUD](images/75_rc5_compact.png)
![RC5 Full HUD](images/76_rc5_full.png)

---

## RC4 — Analog driving

![Controller Setup](images/72_rc4_controller.png)

Home → Controller Setup: select Capture device, calibrate Steering (center/left/right), Throttle and Brake (rest/full), optionally assign buttons, enable ANALOG and Save & Back. Press J to rescan, Esc to cancel, Backspace to clear a selected binding. Test the live meters; center steering and release all pedals and buttons before driving. Use the keyboard to navigate the menus. See the complete [Input device guide](INPUT_DEVICES.md) for wheel, gamepad, joystick and separate pedal setup. The legacy automatic wheel axis heuristics and numbered button defaults are superseded. No physical hardware compatibility is certified yet.

---

## RC3 driving, audio and environment

![RC3 adaptive-quality setting at 800×600](images/66_rc3_settings.png)

Start with the RC2 LOW/AUTO settings and 19 opponents. Adaptive quality (Settings, OFF by default) optionally lowers detail during live driving under sustained slow frames, and raises it up to your selected quality if performance improves. Select BALANCED as ceiling to permit LOW↔BALANCED changes; LOW ceiling never raises quality. No new keys. Comma still cycles the selected profile; period displays effective profile and performance. No change to physics, AI or race distance.

**Driving:** a slow corner exit, Z mode drag, F3 Brake Assist and depleted ERS can all reduce speed. Use F3 to toggle brake assist, F4 automatic aero, E/Left Shift boost, keep throttle and steering controlled. A controlled flat-road calibration shows ~235 km/h Z/no boost, ~270 X/no boost and a transient ~336 X/boost peak; actual stints vary. See technical [Architecture](ARCHITECTURE.md) for curves and model.

![Tyre force budget](images/architecture/02_force_budget.svg)

**Environmental contact:** trees (trunks), many solid buildings, lamps, markers, stone walls and Adriatic tunnel side walls now resist the player's car. F8 Damage ON adds mechanical damage, and a strong impact can cause DNF. Damage OFF still prevents crossing solid footprints, without adding damage. Do not assume every decoration is solid; water/marina and some decorative stands/signs remain scenery. AI follows its racing spline. Open runoff no longer has the invisible 14.5m impact. Contacts invalidate lap; use R recovery only in permitted modes.

**Replay sound:** rolling and archived TV replay retain camera-relative stereo/Doppler with a richer V6-style rasp. M mute, pause and seek remain. No tunnel reverb or original recorded waveform. User listening and native RC3 FPS tests are pending. Older descriptions of non-physical tunnel walls and silent replay are superseded.

---

## RC2 quick setup — play on a slower PC

![New settings at 800×600](images/61_rc2_settings.png)

Home → Settings: choose Resolution 800×600, Graphics quality LOW, 3D render scale AUTO, GP1 SOLID or WIREFRAME, Performance monitor ON. In AUTO, LOW renders the 3D scene at 75% (600×450 at 800×600), then upscales with the HUD and cockpit overlay at full resolution. If necessary choose 50% manually; select 100% to disable scaling. Keep all 19 opponents initially: quality is presentation-only. Scenery detail FULL is still capped by LOW; REDUCED can further reduce load. Set audio ON. Prefer stable frame times, not just peak FPS.

| Key | RC2 action |
|---|---|
| `,` | Cycle LOW / BALANCED / HIGH / ULTRA (saved) |
| `.` | Toggle performance monitor (saved) |
| F9 | Toggle scenery preference (quality can cap effective detail) |
| F11 / F | Cycle screen resolutions / fullscreen |
| M | Mute/unmute during driving, rolling replay and archived playback (archive-local) |
| L / Space / arrows | Replay / play-pause / seek ±5 seconds |
| C / Tab / ] / F6 | Camera / TV focus / TV shot / auto TV director in TV replay or Spectator |

![LOW Solid, full grid](images/62_rc2_low_solid.png)
![ULTRA Solid, same full grid](images/63_rc2_ultra_solid.png)
![LOW Wireframe, same full grid](images/64_rc2_low_wire.png)

The images show real offline draw-call previews at 100% adapter resolution; SDL scaling is not shown. Lower quality changes the display only, never simulation or recorded laps. LOW uses fewer tire segments, simplified distant cars, short scenery reach, reduced outlines/AA and simpler shadows. Higher profiles preserve more detail. The monitor reports previous frame duration (including cap), track, scenery, car draw groups, simulation interval and visible AI count; groups are not a full accounting of all frame costs. Replay simulation time is zero. Native measurements remain required.

### Replay sound

Use L to replay or open a saved file from Home → Replay Library. M toggles audio, Space pauses (silent), arrows seek and flush old audio. C switches cameras; the Trackside TV listener is the camera, not the followed car. Listen to pass-by pitch and pan with `]` and F6. Older pose files still work; sound is approximate, not original recorded audio. Live and archived playback never update race results or records. See [PERFORMANCE.md](PERFORMANCE.md) for troubleshooting and technical details. Earlier release sections below are historical.

---


## Release candidate quick start

![RC1 Home](images/56_rc1_home.png)

Select Race Weekend, choose circuit and mode, then Start Session. Garage, Settings, Controls and Replay Library remain available from Home. RC1 does not change the controls, physics or track layouts.

![RC1 Race Weekend](images/57_rc1_setup.png)

| Key | Action |
|---|---|
| F11 / F | Cycle resolution / fullscreen; failed modes fall back to windowed, restoring the previous resolution if necessary |
| F12 | Save a native screenshot to `~/.wire_gp_exports/` |
| F9 / H | Full/reduced scenery / full/compact HUD |
| F1 | Three-page controls reference (driving pauses) |
| V / C | Renderer / camera |
| N / Esc | Return to Setup from live driving / Home from Setup |

![RC1 Controls](images/58_rc1_controls.png)

![RC1 Adriatic start grid](images/59_rc1_adriatic_grid.png)

These are staged offline renders. For low FPS use F9, F11, reduce opponents and compare Wireframe/Solid. If the profile save fails, a notification appears on settings saves; check permissions and back up the profile. Malformed recordings are rejected in Replay Library. See [Controls](CONTROLS.md) and [local release acceptance](RELEASE_CHECKLIST.md).

---

## Current release: Home, Team Garage and Settings

![Home with seven menu entries](images/46_v193_home.png)

Use Up/Down and Enter on Home. Race Weekend starts the setup workflow; N returns from driving to Setup and Esc from Setup returns Home. Open Team Garage to choose your model, Settings to configure display/audio, Controls to read the three-page reference, Replay Library to open recordings, About/Credits or Exit. All prior racing controls and modes remain.

![Team Garage in GP1 Solid](images/47_v193_garage_solid.png)

![Team Garage in Wireframe, X-mode preview](images/48_v193_garage_wire.png)

| Key | Context | Action |
|---|---|---|
| Up/Down, Enter | Home | Select/open item |
| Left/Right | Team Garage | Cycle 16 liveries |
| Space | Team Garage | Toggle rotation |
| A | Team Garage | Preview Active Aero X/Z, no physics change |
| V | Team Garage | Change global renderer and save preference |
| Enter / Esc | Team Garage | Confirm / cancel livery selection |
| Up/Down | Settings | Select option |
| Left/Right or Enter | Settings | Change selected option |
| Esc | Settings | Return Home; changes applied immediately |
| F1 | Home/Setup/driving | Open Controls; driving pauses |
| Left/Right | Controls | Previous/next page |
| F1/Esc | Controls | Close; resumes if opened during driving |
| F11 / F / F12 | Menus and sessions | Cycle resolution / fullscreen / screenshot |
| I / O | Home/Setup | Cycle livery / About |
| M | Driving | Mute/unmute (now persistent) |

![Settings menu](images/49_v193_settings.png)

Six resolutions: 800×600, 1024×768, 1280×960, 1280×720, 1600×900, 1920×1080. F11 cycles, Settings permits both directions. F toggles fullscreen; on restart the game is windowed. Display fallback on SDL error is windowed. FPS display preference applies to full driving HUD. F12 writes PNG in `~/.wire_gp_exports/`. Settings persists changes other than fullscreen.

![Controls guide in the minimum 800x600 resolution](images/51_v193_controls_800.png)

![Strategy and replay page](images/50_v193_controls.png)

See [CONTROLS](CONTROLS.md) for complete contextual commands. F4/F5 during Setup still change dynamic FOV/recording; in driving they control aero assistance/TC+ABS. Garage A is preview-only; in a live session use manual Space (inside eligible zone, assist off). F6 in TV replay or Spectator controls the director; ordinary driving F6 is pace notes.

![Team colors and fictional partners](images/53_v193_branding_plate.png)

![X/Z Active Aero visual comparison](images/54_v193_aero_guide.png)

Partners are fictional display labels in Garage, not real commercial sponsors. Additional wing geometry and spinning rim spokes are visual-only. Original physics and records are unchanged. See [Car design](CAR_DESIGN.md), [Branding](BRANDING.md). All new screens are staged offline renders; F12 produces native captures on your machine. Previous-release sections below are retained for reference.

---

## Current v1.9.2: Home, team identities and broadcast

![Home screen with actual studio model](images/38_v192_home.png)

At launch use Up/Down and Enter to choose Race Weekend, Replay Library, About/Credits or Exit. In Race Weekend the original setup controls remain; `Esc` returns home instead of quitting. `N` from driving returns to Weekend Setup; press Esc again for Home. I cycles 16 liveries (six legacy, ten modern-inspired fictional identities). The original six retain Classic body shape. New team choices also select a visual body variant. Opponent identities are automatic, with historical timing tags unchanged. All cars remain mechanically equivalent to their prior version.

![Team showroom (offline staged render)](images/44_v192_team_showroom.png)

### New and changed controls — v1.9.2

| Key | Context | Action |
|---|---|---|
| Up / Down, Enter | Home | Select/open main menu item |
| I | Home or Weekend Setup | Cycle all 16 liveries / associated body shapes |
| Esc | Weekend Setup | Return to Home (X/F10 still exit) |
| Up / Down, Enter | Replay Library | Choose and open recording |
| Esc | Archive playback | Return to library; Esc again returns Home |
| Space | Archive playback | Play / Pause |
| Left / Right | Archive playback | Seek −5/+5 seconds |
| C | Archive or rolling playback | Camera (Spectator fixed to TV) |
| V | Archive or rolling playback | Wireframe / GP1 Solid |
| Tab | TV/live/replay | Manual focus, cancel auto director |
| ] | TV/live/replay | Cycle trackside / high / kerbside shot, cancel auto director |
| F6 | Spectator or TV replay | Toggle automatic TV director; **during regular driving F6 remains pace notes** |
| F / F11 / F12 | Home, Setup, Library, Archive playback | Fullscreen, resolution, PNG screen capture |
| F5 | Weekend Setup | Toggle whole-session recording (unchanged) |
| U | Live session / rolling replay | Export rolling replay (unchanged) |

### Saved recordings

From Home choose Replay Library. Files named `session-*.jsonl.gz` and `replay-*.json.gz` in `~/.wire_gp_exports/` appear newest-first (up to 100). Enable F5 **in Setup** before a session to record its full pose history; U saves the last 180 s. The library loads existing v1.9.1 recordings. Opening never changes lap records, championship, live state or original file. Use Enter, Space, arrows, C, V and Tab as above. Invalid/oversized recordings show an error. Import caps: 18,001 frames (nominal 30 minutes at 10 Hz), 256 MiB decoded. No saved-game resume or historical timing; RC2 reconstructs engine audio from poses. Older archives lack exact paint metadata; the current geometry/colors are used.

![Replay library](images/42_v192_replay_library.png)

![Playing a saved archive](images/43_v192_archive_playback.png)

### Trackside broadcast

Choose camera 4 or Spectator GP. `]` cycles three shot styles. In Spectator GP or while watching a TV replay press F6 to activate auto direction: every four simulated/recorded seconds it chooses a close battle, pit activity or impact candidate and rotates shot style. Tab returns to manual focus. This is a heuristic, not event-by-event broadcast commentary.

![Elevated TV camera](images/41_v192_high_tv.png)

### Adriatic tunnel

On Adriatic GP drive normally through the covered section from 730 to 860 m along the lap. Ceiling lights and walls are rendered in both styles; rain streaks are suppressed when the camera is inside. The road, grip and timing are unmodified; in RC3 side walls have approximate physical contacts, while the roof is visual. There is no acoustic reverb or separate weather surface simulation.

![Adriatic tunnel, GP1 Solid](images/39_v192_adriatic_tunnel.png)

![Adriatic tunnel, Wireframe](images/40_v192_tunnel_wire.png)

All new pictures are staged offline render captures, not native gameplay screenshots. The controls above take precedence over historical v1.9.1 descriptions below; all other prior driving controls remain.

---

## Historical baseline and previous-release details

**2026 Vector & GP1 Solid Formula Telemetry, Street Circuits, F1 Cockpit & Grand Prix Operations Guide**

---

## Current version: v1.9.1 — Visual Polish & Usability

![Current widescreen setup and track preview](images/31_v191_setup_wide.png)

![Current 4:3 setup](images/36_v191_setup_43.png)

The game opens in Weekend Setup. Select rows with Up/Down or W/S, change values with Left/Right or A/D; select START SESSION and Enter. The circuit side card shows the real selected course, length, aero zones and start marker at 1024 px or wider. An active championship previews its next round. The old 800×600 layout remains single-column. Use `I` in the menu to select VECTOR, ADRIATIC, SCARLET, MIDNIGHT, EMERALD or SILVER; only the player's paint changes, never performance. Rear plates identify player 00 and AI 01–20.

![Adriatic GP, selected livery and full HUD](images/33_v191_adriatic_wide_full.png)

![Compact HUD](images/34_v191_adriatic_compact.png)

![Widescreen wireframe cockpit](images/35_v191_cockpit_wire.png)

Full HUD shows standings, pace notes, aids, map, grip, ERS, speed and strategy as before. Compact `H` hides secondary telemetry and keeps lap/position, speed, gear, time, ERS and tyre/fuel/next compound if applicable; cockpit instruments and start/finish banners remain. RC5 replaces these historical layouts: pit instructions are now available in both HUD modes. `F11` cycles 800×600, 1024×768, 1280×960, 1280×720, 1600×900 and 1920×1080. `F` attempts aspect-preserving SDL fullscreen; if unavailable the game falls back to a window. Dynamic Chase FOV gently widens at speed, only when enabled in setup. Default fixed view preserves the previous 4:3 framing.

![About and credits screen](images/32_v191_about.png)

### New commands (context matters)

| Key | Setup | Live session / replay / results |
|---|---|---|
| I | Cycle player livery | — |
| O | About / Credits (O or Esc returns) | — |
| F | Fullscreen / windowed | Same |
| F11 | Next logical resolution | Same |
| F12 | Save current screen PNG | Same, including replay, telemetry and results |
| H | Select Full / Compact HUD | Toggle player HUD (Spectator has its own HUD) |
| F4 | Optional dynamic Chase FOV | Live: existing auto/manual Active Aero |
| F5 | Toggle whole-session archive for next session | Live: existing TC/ABS |
| F9 | Full / Reduced scenery | Live: existing scenery setting |
| U | — | Export rolling replay frames to compressed JSON (also from replay/results) |

Settings for livery, selected resolution, HUD, FOV, archive toggle and scenery persist; fullscreen starts windowed on next launch. F4/F5 in setup are **not** changes to driving aids. Replay and telemetry consume their own contextual keys; global display/capture keys remain usable. `F12` captures the currently drawn framebuffer; no AI image generation. Files are saved to `~/.wire_gp_exports/` (Windows: `%USERPROFILE%\.wire_gp_exports\`).

### Save a session archive or replay segment

1. Before START SESSION press setup F5 until REC ON. Drive or run Spectator as usual. A compressed `session-<timestamp>.jsonl.gz` file starts at session time zero and receives pose frames at 10 Hz. Finish the session, return to setup or exit normally to close the archive. Very long sessions consume disk space; leave REC OFF if not needed.
2. Press U during a session, in replay, telemetry or on results to export the current rolling history to `replay-<timestamp>.json.gz`. It contains at most 180 s and metadata; a notice reports success or failure.
3. L still opens the interactive, in-memory replay; Space pauses, arrows seek, C changes camera outside Spectator, V renderer, Tab target. Archived files are data for offline analysis; they cannot yet be opened in-game as replays. K separately exports the latest valid timed lap CSV.

All new images (31–37) are staged offline renders using actual drawing functions, not interactive SDL screenshots. The older examples in the remaining chapters document earlier releases; controls below are current.

## New in v1.9.0: Adriatic GP, Replay and Spectator

![Adriatic GP setup](images/24_v190_adriatic_setup.png)

Select the seventh circuit **Adriatic GP**, a fictional coastal layout (3.642 km), and any session/strategy mode. New seasons have seven rounds; saved six-round seasons keep six rounds. The original circuits, records and physics remain unchanged.

![Adriatic GP circuit map and elevation](images/29_v190_adriatic_map.png)

![Adriatic GP Chase](images/25_v190_adriatic_chase.png)

### Viewing, playback and telemetry

| Key | Action |
|---|---|
| C | Cycle Chase, Halo, Cockpit, Trackside TV (Spectator always TV). |
| Tab | Change TV target; cycle back to default player / automatic leader. |
| L | Open/close replay; available while driving, paused or on results. |
| Left/Right in replay | Seek backward/forward five seconds. |
| Space in replay | Play/pause. |
| V | Toggle wireframe/solid, including replay. |
| Esc in replay | Return to live session; race state is unchanged. |
| G | Toggle session-best ghost (valid flying lap required). |
| Y | Open/close telemetry (pauses simulation); Esc closes it. |
| K | Export last valid lap to CSV under `~/.wire_gp_exports/`; works inside telemetry. |

Choose **SPECTATOR GP** in Session Mode for a full 20-AI race; the AI count setting is ignored in this mode. Race distance, circuit, AI skill and strategy still apply. The left tower shows the leaders and the bottom bar the camera target. Tab cycles drivers. No human competitor or career points are recorded. Press P to pause or N to return to setup. Results can be paged with arrows.

![Spectator TV view](images/26_v190_spectator_tv.png)

Replay uses a rolling 180-second pose buffer sampled at 10 Hz. It opens about 15 seconds before the end; use the arrow keys to seek further back. Playback interpolates recorded poses and freezes the live simulation. RC2 reconstructs approximate engine audio; it does not reconstruct debris or live timing history, and is not a saved full-race file. Interactive playback retains only the last three minutes; v1.9.1 optional whole-session recording is described above.

![Replay with timeline](images/27_v190_replay.png)

Drive at least one complete, valid timed lap before the ghost or telemetry becomes available. The first outlap is not a valid flying lap. The ghost follows the best recorded lap by elapsed lap time and does not collide. The plots compare the latest valid lap with the session best: speed, throttle, brake and ERS power against track distance. CSV additionally stores sample time, distance, position, orientation and gear. These lap traces are RAM-only until exported and reset when a new session starts.

![Telemetry panel – illustrative traces](images/28_v190_telemetry.png)

All new images are offline draw-call captures with staged poses; the telemetry trace is illustrative, not recorded driver performance or measured FPS. The new water/spray and wing damage are visual, not new physical surfaces or independently simulated wing components.

## New in v1.8.0: Grand Prix Weekend

![v1.8.0 setup menu](images/18_v180_weekend_setup.png)

In the two new setup rows, select the session conditions and starting compound with LEFT/RIGHT. **CLASSIC** (default) is the previous driving model, without tyre/fuel management. DRY adds strategy on dry asphalt; WET starts at 85% wetness; CHANGEABLE starts dry, rain increases between 50 and 115 simulated seconds, then dries after 230 s. Weather changes when simulation advances, not when paused.

| Tyre | Colour | Typical use |
|---|---|---|
| SOFT | Red | Dry, fastest grip, higher wear |
| MEDIUM | Yellow | Dry, balanced |
| HARD | White | Dry, lower wear |
| INTER | Green | Damp / intermediate conditions |
| WET | Blue | Heavy rain |

![v1.8.0 Chase with soft tyres and new bodywork](images/19_v180_chase_soft.png)

![v1.8.0 wet cockpit with strategy HUD](images/20_v180_wet_cockpit.png)

The left strategy panel shows fuel (kg), wetness, tyre compound, wear (0% new, 100% worn), pit stops and next tyre. Brake assist and AI pace targets adapt to current grip; the ideal racing line remains the baseline dry line. Fuel is loaded automatically for the chosen distance with a reserve; it decreases while driving. No refuelling during a race. In strategy practice only, R resets car, tyres and fuel; R is disabled in strategy qualifying/races. Running out of fuel can lead to retirement.

### Pit service procedure

1. Choose DRY, WET or CHANGEABLE before starting. Press `T` repeatedly to select the next tyre (check HUD).
2. Press `B` to arm the stop (again to cancel before service begins).
3. After crossing the start line, steer into the cyan-marked strip on the **right** (25–235 m after the line). Slow to 80 km/h before entering; the limiter also reduces power/brakes in the strip when armed.
4. Stop at the amber service box about 190 m after the line (HUD gives distance). Keep the car stationary; service locks the controls for about 2.5 s, plus time for damage repair. Completion replaces tyres, repairs non-terminal damage, increments STOPS, and releases controls. No fuel is added.
5. Accelerate gently, merge left when safe and continue. A serviced lap is invalid for fastest-lap timing, not lap completion. AI has separate assigned bays in the strip. No pit crew animations or separated pit road in this version.

![Pit request in Wireframe Halo view](images/21_v180_pit_halo.png)

![Timed service at amber box in GP1 Solid](images/23_v180_pit_service.png)

The new images (18–23) are generated with real game drawing functions using staged poses and a Pillow adapter, not live SDL screenshots. Previous screenshots are historical. Classic persistent records are unchanged; strategy sessions only show session bests, so times from different compounds/weather do not overwrite classic records. Both modes continue to count career results.


## Driving changes in v1.7.0

- **Grip:** The new `GRIP REQ` indicator shows requested combined braking/acceleration and cornering force as a percentage of available tire grip (display capped at 300%). Green up to 80%, amber near the limit, red above 100%. High demand produces understeer/outward drift; ease steering, throttle or brake. Kerbs have lower grip than asphalt, and runoff has much lower grip. Banking helps when it slopes into the turn and hurts in the opposite direction.
- **ERS:** Hold `E`, left Shift or mapped boost button under throttle, above 18 km/h. Available deployment is up to 350 kW, limited by tire grip, speed, 5.5 kN force cap and remaining energy. The HUD shows delivered kW and remaining battery percentage. Braking recharges the 4 MJ battery; no recharge while coasting. Release boost before braking and save charge for straights. `F4` still controls active aero separately.
- **Assists:** F3 uses the new reference braking envelope; F5 TC/ABS reduces the extra sliding-grip penalty, not the physical traction limit. Neither assist steers the car. F6 pace notes and F7 ideal line use the revised corner speeds. The existing controls remain unchanged.
- **AI:** The four difficulty levels set nominal target pace, not guaranteed lap-time percentages. Rivals have different following gaps and passing intent; they check nearby lanes and may slow behind traffic. AI shares force limits but is still guided along the track spline.
- **Records:** v1.5/v1.6 times are preserved in `physics_records["v1.5-v1.6"]`; v1.7.0 starts a fresh record table. Stats, settings and active championship are retained. Previous-layout records stay under `legacy_records`. Back up your profile before upgrading.

The historical v1.7.0 images below were generated from actual v1.7.0 drawing functions with an offline Pillow adapter, using staged poses. They are not interactive SDL screenshots; FPS is unavailable. Historical v1.4j and v1.6.0 references are retained for comparison.

**v1.6.0 visual update:** `F9` selects Full or Reduced scenery detail and saves the preference. Full is the default. Reduced limits draw distance and fine meshes; it does not change handling or lap times. V switches both cars and scenery between Wireframe and GP1 Solid. C still cycles Chase, Halo, Cockpit. Chase now uses a farther, downward-tilted view. New garages, grandstands, forests, towers, marina and wheel are scenery only; v1.6.0 had no operational pit lane or new collision geometry. Vegas is now visually a night race; grip and weather are unchanged.

![v1.6.0 environment preview, generated offline](images/09_scenery_v160_preview.png)
![v1.6.0 renderer comparison, generated offline](images/10_render_modes_v160_preview.png)

The v1.6.0 images are offline raster previews using a Pillow draw-call adapter, not Pygame screenshots.

**v1.5.0 notes:** Historical v1.4j screenshots illustrate the retained visual modes, not the revised circuit layouts. See the new actual geometry maps below. Grid crossing and out-laps do not count as completed laps; timing starts at the first forward crossing. An invalid lap does not set a record. Major shortcuts or discontinuous jumps cannot complete a lap. Race results use the checkered flag: lapped cars finish on their next completed lap. After the player finishes or retires, the field runs in accelerated simulation until classification. Use left/right on results to page through all cars. A terminal race/qualifying DNF cannot be repaired; `R` remains available in Practice and for non-terminal recovery, invalidating that lap's record. `BACKSPACE` restarts; leaving before final classification abandons that session. Pre-v1.5.0 layout records are archived under `legacy_records` in the profile; settings, career and valid championship progress are retained.

![Actual v1.5.0 circuit maps](images/08_circuit_layouts_v150.png)

## 1. Grand Prix Weekend Menu, Render Style & Championship (`N`)

When launching **WIRE GP** (or pressing **`N`** during a session), you enter the **Weekend Configuration Screen**, which displays your saved **Circuit Lap Records** and **Career Telemetry** at the bottom:

![v1.9.1 weekend setup menu — offline preview](images/31_v191_setup_wide.png)

Historical comparison: [v1.4j weekend setup](images/01_weekend_setup.png).

1. **Session Mode:**
   - **PRACTICE:** Open track laps with optional AI traffic; saves Qualifying/Practice circuit lap records.
   - **QUALIFYING:** Out-lap followed by a 2-lap flying shootout against the AI field to earn your starting grid slot (`P1`–`P20`), then press **`ENTER`** to advance straight to the Grand Prix Race.
   - **GRAND PRIX RACE:** Single standalone GP race with 5 red lights and full standings.
   - **SPECTATOR GP:** Standalone 20-AI race, TV view, no personal records or points.
   - **CHAMPIONSHIP (7 GP):** New 7-round world championship across all 7 circuits using official F1 points (`25–18–15–12–10–8–6–4–2–1`). Progress saves automatically to `~/.wire_gp_profile.json` after every round so you can exit the game and select **CONTINUE ROUND X/7 (or X/6 for legacy seasons)** anytime.
2. **GP Circuit Selection (7 Circuits):**
   - **1. Autodromo Veloce:** High-speed straights, banked sweeping bends, and heavy braking chicanes.
   - **2. Ardennes GP:** Steep Eau Rouge valley climb, blind hilltop crests, and sweeping forest bends.
   - **3. Pacifica Technical:** Climbing S-curves, banked sweeping bends, blind crest, and flat-out 130R kink.
   - **4. Monte Harbor (Street Circuit):** Uphill Casino climb, Mirabeau plunge, tight hairpin, and left/right street fences.
   - **5. Interlagos Highlands:** Plunging Senna S-dive, banked final corner, and long uphill main straight.
   - **6. Las Vegas Night Strip (Street Circuit):** Flat high-speed boulevard, 90-degree city corners, and continuous left/right 3D catch-fences.
   - **7. Adriatic GP:** Original fictional coastal circuit, waterfront, hills and Mediterranean scenery.
3. **Camera View (`C`):** Choose between **Chase Cam**, **Halo Cam**, **F1 Cockpit**, and **Trackside TV** (Spectator is always TV).
4. **Render Style (`V`):** Switch between classic **WIREFRAME** (1990s vector lines on dark backdrop) and **GP1 SOLID** (DOS *Grand Prix 1* style shaded 3D polygons).
5. **AI Opponents (`0–19`), Skill Level (`Rookie`–`Ace`), Race Distance (`3–20` Laps) & Crash/Damage (`ON`/`OFF`).
6. **Reset Scores:** Select **RESET SCORES** and press **`ENTER`** twice within 4 seconds to wipe all active and archived lap records, career stats, and active championship standings.

---

## 2. Wireframe vs. GP1 Solid Render Modes (`[V]`)

Press **`V`** at any time during driving (or toggle **RENDER STYLE** in the Setup Menu) to switch between the two visual engines:

### A. Classic 3D Wireframe Mode (`WIREFRAME`)
![v1.7.0 Halo wireframe at Las Vegas — offline preview](images/14_v170_wireframe_halo.png)

Historical comparison: [v1.4j Chase wireframe](images/02_chase_active_aero.png).

### B. DOS Grand Prix 1 Solid Polygon Mode (`GP1 SOLID`)
![v1.7.0 GP1 Solid Chase with ERS deployment and GRIP REQ — offline preview](images/12_v170_chase_ers.png)

Historical comparison: [v1.4j Solid Chase](images/06_gp1_solid_mode.png).

- **Full-World Polygon Rendering:** Draws blue sky, shaded mountains, green grass (or dark urban asphalt on street circuits), medium-grey tarmac, red/white corner kerbs, the speed-graded ideal racing line ribbon (`[F7]`), solid grandstands/barriers, and multi-faceted 3D F1 cars with suspension wishbones, strictly parallel cylindrical tires with alloy rims, active `X-Mode` aero flaps, and a yellow driver helmet.

---

## 3. Full 2026 F1 Driver Cockpit View (`C` — Wireframe & GP1 Solid)

Pressing **`C`** cycles through **1. Chase Cam**, **2. Clean Halo Cam**, and **3. Full F1 Cockpit** — available in both **Wireframe** and **GP1 Solid** styles:

### A. Wireframe F1 Cockpit View
![Historical v1.4j Wireframe F1 Driver Cockpit View with Rotating Wheel, Rear-View Mirrors and 3D Hill Climb](images/03_cockpit_turn_signs.png)

### B. GP1 Solid F1 Cockpit View
![v1.7.0 Solid Cockpit, braking and red GRIP REQ indicator — offline preview](images/13_v170_cockpit_grip.png)

Historical comparison: [v1.4j Solid cockpit](images/07_gp1_solid_cockpit.png).

- **Front Nose Cone Tip & Active Front Wing:** Visible ahead of the cockpit tub, aiming directly into corners and pitching/rolling over hills and banking.
- **Unobstructed Binocular Forward View:** The vertical center Halo pillar is omitted in `F1 COCKPIT` mode (simulating real-life binocular stereopsis) so the apex and braking boards stay 100% clear.
- **Rotating 2026 F1 Butterfly Steering Wheel & Shift Paddles:** Turns 1:1 with steering input, featuring left/right shift paddles behind the upper rim, rotary dials, 12 shift-light LEDs, and an integrated OLED telemetry screen (Gear, `KM/H`, numeric `RPM`, rev bar, `X-MODE`, and glowing `OVERRIDE` badge).
- **Left & Right Rear-View Mirrors (`L-MIRROR` / `R-MIRROR`):** Render live reflections of AI cars approaching behind you on either side; the mirror border turns **red** when a rival enters your close blind spot (`< 18m`).

---

## 4. Street Circuits (`Las Vegas` & `Monte Harbor`) & Crash Damage (`F8`)

![Historical v1.4j Las Vegas Night Strip Street Circuit with Left and Right 3D Fences](images/05_las_vegas_street_fences.png)

![Historical v1.4j Wheel-to-Wheel Crash Sparks and Carbon Debris](images/04_crash_sparks_damage.png)

- **Wall Clamping & Scrape Physics:** Street circuits (**4. Monte Harbor** and **6. Las Vegas Night Strip**) enclose both sides of the track with 3D SAFER walls and catch-fences (`±9.8 m`) and physical wall deflection (`±9.1 m`) with sparks and wing damage when **`[F8] CRASH DMG`** is `ON`.

---

## 5. Controls Reference (Keyboard & Optional Racing Wheel)

| Key / Control | Action | Notes |
| :--- | :--- | :--- |
| **`UP` / `W`** | **Progressive Throttle** | Ramps power (shifts from `GR` back to `G1`) |
| **`DOWN` / `S`** | **Progressive Brake / Reverse** | Hold when stopped (`0 KM/H`) to engage Reverse (`GR`) |
| **`LEFT` / `RIGHT` (`A`/`D`)** | **Soft DOS Steering** | Self-centering curve (or 1:1 analog with USB wheel/joystick) |
| **`SPACE` / `BTN 1`** | **Toggle X-Mode / Z-Mode** | Active when `[F4] ACTV AERO` is `MANUAL` inside Aero zones |
| **`L-SHIFT` / `E` / `BTN 2`** | **Up to 350 kW Manual Override (`MOM`)** | Hold under throttle for electrical overtake boost; braking restores energy |
| **`A` / `Z` / `PADDLES`** | **Manual Shift Up / Down** | Active when `[F2] AUTO GEAR` is `OFF` |
| **`C` / `BTN 4`** | **Cycle Camera View** | **Chase Cam** → **Halo** → **F1 Cockpit** → **Trackside TV** |
| **`V`** | **Toggle Render Style** | Switch live between **WIREFRAME** and **GP1 SOLID** |
| **`F2` – `F8`** | **Driving Aids & Crash Mode** | Auto-Gear (`F2`), Brake Assist (`F3`), Active Aero (`F4`), TC/ABS (`F5`), Pace (`F6`), Line (`F7`), Crash Dmg (`F8`) |
| **`N`** | **Weekend Setup Menu** | Configure modes, circuits, camera, render style & reset scores |
| **`P` / `F1` / `ESC`** | **Pause / Help Overlay** | Freeze simulation (`P`) or open full controls overlay (`F1`/`ESC`) |
| **`R` / `J`** | **Recover / Rescan Wheel** | Recovers to the track; invalidates current lap, cannot revive terminal race/qualifying DNF (`R`) or hot-detects USB wheel (`J`) |
| **`F9`** | **Scenery detail** | Toggle Full / Reduced (persistent; no gameplay change) |
| **`M` / `F11`** | **Mute Audio / Resolution** | Toggle 44.1 kHz V6 + Doppler audio (`M`) or cycle resolution (`F11`) |
| **`X` / `F10`** | **Exit Game** | Cleanly saves settings and exits to desktop (from Menu or Help/Pause) |
| **`LEFT` / `RIGHT` (results)** | **Results page** | Browse the entire classified field |
| **`B` / `T`** | Pit request / next compound | Strategy modes only |
| **`TAB`** | TV target | Auto/player default, then AI targets |
| **`L`** | Replay | Open/close rolling 180 s; Space pause, arrows ±5 s, Esc returns |
| **`Y` / `G` / `K`** | Telemetry / ghost / CSV | Valid flying lap required; Y toggles telemetry, G ghost, K export |
| **`BACKSPACE`** | Restart session | Live/paused before results; abandons current run |
| **`F` / `F11` / `F12`** | Fullscreen / resolution / PNG | Menu, live, replay, telemetry, results |
| **`H`** | Full / compact player HUD | Persistent; spectator unaffected |
| **`I` / `O` (setup)** | Player livery / About | O or Esc closes About |
| **`F4` (setup)** | Dynamic Chase FOV | Live F4 is still Active Aero assist |
| **`F5` (setup)** | Whole-session archive | Live F5 is still TC/ABS |
| **`U`** | Rolling replay export | Session, replay, telemetry or results |
| **`ENTER` (results)** | Next session | Qualifying → race; championship → next round; other modes restart |

### Reconstruction and technical documents

For developers, use [ARCHITECTURE.md](ARCHITECTURE.md), [REBUILD.md](REBUILD.md), [REFERENCE_DATA.md](REFERENCE_DATA.md) and [TESTING.md](TESTING.md). They specify coordinates, constants, control semantics, state machine, physics, visual and data formats so a compatible game can be rebuilt from scratch.
