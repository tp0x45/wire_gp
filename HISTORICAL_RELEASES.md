# Historical release notes — through RC8

## RC8 — Competitive AI & Circuit Design

![RC8 seven circuits, actual offline draw calls](images/101_rc8_montage.png)

RC8 addresses the post-RC7 speed imbalance and roadside scenery. Ten difficulty levels (70–110%); AI straight-line pace, energy use and predictive braking are recalibrated using the same engine as the player. Adriatic isolated CLUB 88% AI peak increases from 266.44 to 312.38 km/h, while a grip-aware corner ceiling keeps measured lap speeds bounded. Five open circuits gain adaptive asphalt/gravel runoff and physical barriers; both street circuits retain narrow protected roads, new numeric braking boards and revised surroundings. Adriatic houses and trees move beyond the safety envelope; tunnel and coastal scenery remain. High-speed keyboard steering builds more gradually; optional `BRAKE NOW` cue is display-only. RC8 retains the RC7 powertrain, eight ratios, A/Z, analog calibration, 120 Hz integration and RC6 separate pit geometry. Physics revision 3 separates RC7 bests; centerline track revision 2 and pit revision 1 are unchanged. Circuit-design revision 1 selects the new scenery, surfaces and barriers; absent metadata selects legacy scenery for old replays. See [TRACK DESIGN](TRACK_DESIGN.md), [MANUAL](MANUAL.md), [ARCHITECTURE](ARCHITECTURE.md), [TESTING](TESTING.md), [UPGRADE](UPGRADE.md). Native playtest and actual FPS pending; GitHub Actions settings untouched, both workflows manual-dispatch only. Older sections are historical.

---
## RC7 — Powertrain & Driving Dynamics

![RC7 measured Adriatic endpoints, offline game draw calls](images/92_rc7_montage.png)

RC7 resolves the RC6 automatic-gear bottleneck. Eight recalibrated ratios, 12,500 RPM upshifts, force-aware kickdown, a torque/power-limited engine, calibrated X/Z resistance and shared AI forces. At full throttle on a synthetic flat road without ERS: 294.46 km/h in Z (G7), 316.43 km/h in X (G8); X with finite ERS peaks at 349.49 km/h. 0–100 in 2.725 s, 0–200 in 4.875 s (X, no ERS). Actual Adriatic 600 m main-straight numerical test from 200 km/h reaches 300.09 km/h in eighth without ERS in CLASSIC, 297.69 in DRY. These are controlled tests, not lap times or guaranteed speeds. The new pace envelope incorporates available acceleration and braking, with a separate Brake Assist ceiling. A/Z, pit lane, analog controls and Compact HUD retained; live Full HUD adds estimated ICE/ERS power. Physics revision 2 archives revision 1 bests without deleting them. See [PHYSICS](PHYSICS.md), [MANUAL](MANUAL.md), [ARCHITECTURE](ARCHITECTURE.md), [TESTING](TESTING.md), [UPGRADE](UPGRADE.md). All earlier release sections are historical; do not use RC6 gear or speed figures as current values. Native playtest, FPS and builds remain pending. Both GitHub workflows are manual-dispatch only; repository Actions settings are untouched.

---

## RC6 — Pit Lane & Race Strategy

![RC6 real simulation and offline draw-call views](images/89_rc6_montage.png)

**New separate left-hand pit lane on all seven circuits** in DRY/WET/CHANGEABLE. CLASSIC and its record geometry are preserved. Press T to select the next tyre, B to request, enter left before the timing line, slow to 80 km/h, approach the amber player box **10** (s=120 m), stop and wait for TYRES FITTED. Follow the exit right into the main straight. Pit Assist helps brake; you steer. AI uses shared-box reservations, queue and merge checks. Both renderers, Compact HUD, TV pit shot and recorded replay work with the new layout. The existing 120 Hz force coefficients, A/Z and calibrated analog input are retained. See [Pit Lane](PIT_LANE.md), [Manual](MANUAL.md), [Architecture](ARCHITECTURE.md), [Testing](TESTING.md). Native performance and hardware acceptance remain pending. Prior release sections are historical.

---

## RC5 — Driving Control, Pit Service & HUD

![RC5 HUD, pit workflow and Power Turn](images/81_rc5_montage.png)

Default keyboard layout: arrows for driving, **A / Z** for up/down shifts (F2 auto gear OFF); Q remains an upshift alias. Settings → Keyboard layout → WASD / QZ restores the previous mapping. At under 5 km/h, hold both pedals and left/right steering for a short moving Power Turn. Release either pedal or steering to resume normal driving. The manoeuvre invalidates the lap, cannot start before green or after a terminal crash, and retains environmental/car contacts.

Pit service remains a **shared strip**, not a separate lane. Select DRY/WET/CHANGEABLE, T selects next tyres, B requests the stop. The cyan strip starts 25 m after the timing line; drive on the right, aim for the amber box near 190 m. New optional Pit stop assist (ON by default) caps forward approach speed and brakes towards the box while you steer; it never teleports or adds throttle. Stop and wait until TYRES FITTED. New compact and full HUDs prioritize the view of the road; H toggles them, F1 shows controls. FPS remains available in Compact. See [Manual](MANUAL.md), [Controls](CONTROLS.md), [Architecture](ARCHITECTURE.md), [Testing](TESTING.md). Seven-circuit headless pit approach tests passed. Real hardware/SDL validation is pending. All new illustrations are offline render outputs, not native screenshots.

---

## RC4 — Analog Driving & Controller Support

![RC4 Home and Controller Setup](images/74_rc4_montage.png)

Connect a wheel/pedals, gamepad or joystick and open **Controller Setup**. Explicit per-action calibration supports reversed axes, asymmetric steering travel, separate USB pedals, shared opposite-direction pedal axes, five optional button mappings, dead zones and steering response. Keyboard remains the default and fallback. Save & Back commits a single active multi-device configuration; Esc discards changes. Center and release controls to arm. See [Input Devices](INPUT_DEVICES.md), [Architecture](ARCHITECTURE.md), [Controls](CONTROLS.md) and [Testing](TESTING.md). Physics, AI, track geometry, renderers, RC3 optimizations and archive formats are unchanged. 117 tests passed, one native SDL test skipped. Actual physical hardware, native FPS/audio and native distribution remain pending. Previews use simulated device input and offline draw calls.

---

## RC3 — Driving Experience & Environmental Interaction

![RC3 settings and full-grid rendering](images/70_rc3_montage.png)

RC2 local feedback on Intel i5-10400/UHD 630: up to ~50 FPS at 800×600 with all cars, a substantial improvement over RC1's ~15–16 FPS at full detail (different quality; peak not sustained). RC3 retains the optimized renderers, adds optional adaptive quality (Settings, OFF by default; selected quality is a ceiling), solid environmental footprints for the player, and richer synthesized trackside TV/replay engine sound. Damage OFF still resolves physical contacts without mechanical damage. The old invisible open-circuit 14.5 m runoff impact is removed. No road-layout, tyre-force, drive-force, ERS, AI or archive format changes. Existing records remain valid; off-track contacts invalidate timed laps.

Controlled flat-road calibration explains intermittent 260 km/h behavior: Z/no boost 235.29 km/h, X/no boost 270.04, X/boost peak 336.22 (finite energy), X/brake-assist synthetic 260 target 261.82 peak. These are synthetic model tests, not real track top speeds. No arbitrary tuning. See [Architecture with eight original SVG figures](ARCHITECTURE.md), [Rebuild](REBUILD.md), [Manual](MANUAL.md), [Performance](PERFORMANCE.md), [Testing](TESTING.md), [Release gates](RELEASE_CHECKLIST.md).

111 tests passed, one SDL test skipped. Native RC3 FPS, listening tests, interactive impacts, executable/installer verification remain pending. All previews are offline outputs, not native SDL screenshots. Earlier release descriptions below are historical.

---

## RC2 — Performance & Spatial Replay Audio

![RC2 Settings and full-grid visual comparison](images/65_rc2_montage.png)

**For integrated Intel graphics and older PCs:** start at 800×600, LOW quality, AUTO 3D scale and a full 19-opponent grid. Press `,` (comma) to cycle LOW / BALANCED / HIGH / ULTRA, `.` (period) to toggle the performance monitor. `F9` remains the independent scenery switch; LOW caps even FULL scenery. `F11`, `F`, `V`, `H` and F10 exit retain their meanings. Settings also offers 100%, 75%, 50% 3D resolution; AUTO uses 75% at LOW, otherwise 100%. HUD and cockpit instrumentation stay native resolution. Team Garage retains detailed models. Default on migration is BALANCED/AUTO; existing tracks, physics, AI counts, timing and records unchanged.

Rolling and archived replay now reconstruct engine audio from recorded poses. TV listening uses the camera position and three nearest cars, distance attenuation, stereo pan and Doppler, rather than the followed car's onboard engine. M mutes, paused/seek playback flushes audio. 90 ms blocks reduce underruns at low FPS; synthesis is still driven by the main loop. No recorded original audio, commentary, full crash SFX reconstruction or acoustic simulation.

105 tests passed, one native SDL test skipped. Controlled 800×600 full-grid CPU draw-call benchmark shows large reductions at LOW/BALANCED (not actual SDL FPS). See [Performance and audio](PERFORMANCE.md), [Manual](MANUAL.md), [Controls](CONTROLS.md), [Testing](TESTING.md), [Release gates](RELEASE_CHECKLIST.md). Native builds/audio and the i5-10400 playtest remain pending. All previews are offline actual draw calls, not native SDL screenshots. The following RC1 and earlier sections are historical.

---


## v2.0.0-rc1 — Release Candidate

![Current release candidate screens](images/60_rc1_montage.png)

**Retro Graphics. Modern Racing.** Feature freeze: seven circuits, four cameras, two renderers, 20-car grids, strategy/weather, championship, garage, spectator and recorded race playback remain. All 16 liveries and original branding retained. No track or physics revision change.

RC1 hardens profile parsing and recovery, display fallback, archive validation, and native executable test reporting. No new driving shortcuts or required runtime dependencies. The source ZIP contains every document, image, test and packaging recipe. See [release gates](RELEASE_CHECKLIST.md) and [test results](TESTING.md). This is a prerelease, not a claim that native binaries have passed. Current images are staged outputs of actual game draw calls, not SDL screenshots; the new native gate produces genuine SDL captures on the target runner.

[Manual](MANUAL.md) · [Controls](CONTROLS.md) · [Branding](BRANDING.md) · [Car design](CAR_DESIGN.md) · [Architecture](ARCHITECTURE.md) · [Rebuild](REBUILD.md) · [Reference data](REFERENCE_DATA.md) · [Upgrade](UPGRADE.md). The notes below are historical.

---

## v1.9.3 — Motorsport Identity & Final Polish

![Home, garage, settings and controls](images/55_v193_montage.png)

- Home now offers Race Weekend, Team Garage, Replay Library, Settings, Controls, About/Credits and Exit. Arrow keys and Enter navigate.
- Team Garage rotates the real low-poly model: Left/Right chooses among 16 liveries, Space pauses the orbit, A previews X/Z aero, V switches rendering mode, Enter commits the livery, Esc cancels the livery selection. V changes the global renderer preference immediately.
- Settings makes all six resolutions, fullscreen, renderer, scenery detail, full/compact HUD, dynamic FOV, mute, whole-session recording and FPS visibility accessible. F11 still cycles resolution; F remains fullscreen; F12 captures a real PNG. Mute and FPS visibility persist; fullscreen intentionally starts windowed.
- Three-page contextual Controls guide via Home or F1 (Home/Setup/driving), arrows switch page, F1/Esc closes. Includes strategy/replay controls and distinguishes menu F4/F5 from driving F4/F5.
- Close cars gain additional wing, floor and helmet-stripe faces, front active-aero flap in full Solid model, five rotating rim spokes and simple dry-slip streaks. Ten fictional partner labels in Garage complement existing team palettes and emblems; no third-party logos. All four chassis variants, 16 liveries, seven tracks and existing mechanics retained.
- Physics, geometry, track/physics record revision, AI driving, championship and archive schemas unchanged. No new required dependencies.

![Ten original team identities and fictional partner labels](images/53_v193_branding_plate.png)

All new images are offline game draw-call renders or explanatory plates built from source, not native screenshots. Actual SDL playtest, native Linux/Windows executables and installer remain unverified. See [Testing](TESTING.md) and [Upgrade](UPGRADE.md).

### Documentation and reconstruction

[Manual](MANUAL.md) · [Controls](CONTROLS.md) · [Branding](BRANDING.md) · [Car design](CAR_DESIGN.md) · [Architecture](ARCHITECTURE.md) · [Rebuild](REBUILD.md) · [Reference data](REFERENCE_DATA.md) · [Development history](DEVELOPMENT_HISTORY.md). The FULL ZIP includes all of them and every image. Earlier release notes below are historical; this section takes precedence.

---

## What's New — v1.9.2 Grid Identity & Broadcast

![v1.9.2 home, tunnel, TV and archive playback](images/45_v192_montage.png)

- New home screen with custom vector WIRE GP wordmark, real 3D studio car preview and a separate Race Weekend setup. `Esc` from setup returns home. Replay Library opens local recordings; About and Exit remain available.
- Six original liveries plus ten fictional contemporary-inspired team identities, selectable with `I` in Home/Setup. Historical driver tags are preserved for championship compatibility. Three contemporary body variants (ARROW, BLADE, SCULPT) plus CLASSIC; fixed wheel envelope and unchanged physics, striped panels, rear number and geometric badges. No real sponsor logos or licensed team assets. Close solid car faces share depth sorting across body and wheels.
- Replay Library reads `.json.gz` rolling exports and `.jsonl.gz` full-session recordings created by v1.9.1 or later; playback is a separate, read-only visual scene. Maximum 18,001 frames and 256 MiB decompressed data. Saved files are not resumed races.
- TV offers trackside, elevated and kerbside shots (`]`), plus automatic focus and shot rotation (`F6` during Spectator or TV replay). `Tab` overrides automatic focus.
- Adriatic GP now has a 130 m drive-through tunnel with 7 m nominal roof clearance, sidewalls and ceiling lights; inside, rain streaks are suppressed and the background darkens. Road coordinates and physics unchanged. Promenades, lighthouses and stylized sea patches enrich the waterfront.
- Native build recipes now require the **frozen executable** to pass `--smoke-test` before uploading GitHub Actions artifacts, with SHA-256 manifests. Native runs have not been performed in the current environment (Pygame/PyInstaller unavailable).

![Original fictional team liveries and model variants](images/44_v192_team_showroom.png)

![New home screen](images/38_v192_home.png)

Images are **offline staged renders of actual game draw calls** via the optional Pillow adapter, not native SDL screenshots or generative art. Use F12 in the running game for native captures. See [Manual](MANUAL.md), [Architecture](ARCHITECTURE.md), [Rebuild specification](REBUILD.md), [Reference data](REFERENCE_DATA.md) and [Upgrade](UPGRADE.md). Sections below describe historical releases; current v1.9.2 notes supersede earlier limitations and commands.

---

## Historical baseline and previous-release details

**Retro 3D Wireframe & GP1 Solid 2026 Formula Racing Simulator**
*Historical project: Tomo Popović, with Gemini and later ChatGPT assistance.*

**WIRE GP** combines golden-era 1990s DOS 3D vector/wireframe aesthetics (inspired by *Geoff Crammond's F1GP* and *Elite*) with a switchable **DOS *Grand Prix 1* Solid Polygon Renderer (`[V]`)** and modern **2026 Formula 1-inspired mechanics** — featuring **7 Grand Prix Circuits** (including the flat high-speed **Las Vegas Night Strip** street circuit with left & right 3D catch-fences, plus 3D elevation & banking on road courses), an optional **2026 F1 Driver Cockpit Overlay** (with visible front nose tip, rotating steering wheel, shift paddles, live OLED telemetry, and dual rear-view mirrors), a **Persistent Save & 7-Round F1 Championship System**, **SAT Oriented-Box Car Contacts**, **44.1 kHz Multi-Harmonic V6 + Spatial Doppler Audio**, **Independent Brake Assist (`F3`) & Active Aero (`F4`)**, and **up to 350 kW Manual Override (`MOM`)**.

---

## What's New in v1.9.1 — Visual Polish & Usability

![WIRE GP v1.9.1 — current interface and driving views](images/37_v191_polish_montage.png)

- Adaptive setup screen with actual circuit map, length, aero-zone count and livery swatches at logical widths ≥1024 pixels. Six selectable player liveries (`I` in setup), visible rear racing numbers (00 player, 01–20 AI), decorative Adriatic stone walls, improved HUD contrast in GP1 Solid. `O` opens About/Credits.
- `F11` cycles three 4:3 and three 16:9 resolutions. `F` toggles fullscreen; `H` switches full/compact player HUD. Setup `F4` toggles speed-sensitive Chase FOV; driving `F4` still toggles active aero assistance. Setup `F5` enables a whole-session compressed pose archive; driving `F5` remains TC/ABS. `F12` captures the actual framebuffer. `U` exports the rolling replay history. Exports go to `~/.wire_gp_exports/`.
- Replay still plays the last 180 s in game; full session archives are for offline analysis, with no saved-file playback UI yet. All seven track layouts, physics, existing records, saved championships and previous controls remain compatible. No new runtime dependencies.
- Linux and Windows native build recipes, tag-triggered GitHub Actions artifact builds, Windows Inno Setup installer source. Actual native compilation/installer tests remain pending.

![Current widescreen setup with Adriatic circuit preview](images/31_v191_setup_wide.png)

**Documentation as a reconstruction specification:** [REBUILD.md](REBUILD.md) describes the algorithms, data contracts, state transitions, rendering pipeline, input, audio, strategy, replay and acceptance tests. [REFERENCE_DATA.md](REFERENCE_DATA.md) contains source-generated JSON constants, all seven exact control-point layouts, nominal lengths, palettes, physics settings and wireframe car geometry. Read together with the [Manual](MANUAL.md) and [Architecture](ARCHITECTURE.md). This supports functionally equivalent reconstruction from an empty repo, not a guarantee of exact binary/pixel reproduction.

All v1.9.1 images are real game draw-call previews with staged positions using the optional Pillow adapter, not native SDL gameplay screenshots. Use `F12` in your locally running game for real screenshots. Older image sections below are historical.

## What's New in v1.9.0 — Adriatic GP & Race Presentation

- **Adriatic GP** is a fictional coastal Montenegrin-inspired circuit (3.642 km, 729 nodes, 20-car grid) with hills, villas, cypresses, pines, marina props and a stylized waterfront. It is not a real or surveyed circuit. Original six tracks and Classic physics remain unchanged.
- **Spectator GP:** watch a standalone 20-AI race; no human competitor, no career points or personal records. TV cameras switch automatically along the track; `Tab` cycles the focus (auto leader in Spectator, player by default in normal sessions).
- **Replay:** `L` opens a rolling 180-second, 10 Hz pose history; starts near the last 15 seconds. Seek with arrows, pause with Space, change camera with `C` (Spectator stays TV), renderer with `V`. `L`/Esc returns to the unchanged live session. Replay is silent and session-local.
- **Ghost & telemetry:** valid flying laps in the current driving session provide a non-collidable best-lap ghost (`G`), last-vs-best plots (`Y`) and CSV export (`K`) in `~/.wire_gp_exports/`. No fabricated historical telemetry. Logs reset at the next session.
- Rear spray in wet conditions, occasional kerb sparks, visual wing deformation proportional to existing damage; three nearest AI audio sources, stereo panning and speed/weather noise. All original controls and optional strategy remain.
- New championships have seven rounds. In-progress and completed six-round seasons keep their original length. Existing Classic lap records remain valid.

![v1.9.0 Adriatic GP and race presentation](images/30_v190_presentation_montage.png)

![Adriatic GP actual generated layout](images/29_v190_adriatic_map.png)

Offline draw-call previews with staged poses and illustrative telemetry, not SDL screenshots. See the [illustrated manual](MANUAL.md) for controls and [testing notes](TESTING.md) for verification.

## What's New in v1.8.0 — Grand Prix Weekend & Car Detail

- Select **CLASSIC**, **DRY**, **WET** or **CHANGEABLE** under Strategy / Weather. Classic retains v1.7 physics and records. Strategy modes add fuel mass/consumption, five tyre compounds, wear, grip changes and optional pit service. Strategy lap bests are session-only.
- Select starting tyres before the session. Press `T` to choose the next compound, `B` to arm/cancel service. Enter the marked right-hand strip after the start line, slow to 80 km/h and stop at the amber box (190 m after the line). The timed service changes tyres and repairs non-terminal damage. No race refuelling. AI uses tyre/wear/weather heuristics and assigned service bays.
- Rain darkens the palette and adds streaks. Weather is deterministic by simulation time, not an external forecast. Updated low-poly body details, shared near-car meshes and compound colours in both views.
- Six layouts, all cameras, renderer styles, keyboard/wheel controls and runtime dependencies remain. New strategy features are optional; existing settings and active career data are retained.

![v1.8.0 menu, soft tyres, wet cockpit and pit request](images/22_v180_weekend_montage.png)

Offline game draw-call previews with staged poses (Pillow); not interactive SDL screenshots.

## What's New in v1.7.0 — Driving Physics & AI 2.0

- Shared force-budget model: combined longitudinal and lateral tire demand, separate asphalt/kerb/runoff grip, speed-dependent downforce, signed banking and damage effects. Player steering has a relaxed yaw response and outward slip under excessive demand.
- Electrical boost is limited by 350 kW, 5.5 kN and available energy; a 4 MJ battery regenerates during braking (up to 200 kW mechanical, 75% recovery). Hold **E / left Shift** under throttle; the actual delivered power is displayed. These are game parameters, not a complete FIA regulation model.
- Common curvature/braking speed envelope for player Brake Assist, pace notes and AI. Four AI styles and predictive traffic clearance, nearest-car following and passing commitment. AI longitudinal forces share player primitives; AI motion remains spline constrained.
- **GRIP REQ** and **ERS kW** HUD in all cameras; red means requested tire forces exceed the available grip. Improved pace panel positioning and championship round display.
- Same six track layouts, all original controls, both render styles, F9 scenery settings, audio and session modes. New physics revision archives previous same-layout lap records separately; stats, settings and championship progress remain.

![Historical v1.7.0 menu and driving HUD previews](images/17_v170_driving_montage.png)

Current images are actual game draw calls reproduced using a Pillow adapter with staged poses, not live SDL captures; FPS is not measured. See [MANUAL.md](MANUAL.md) for individual screens and [ARCHITECTURE.md](ARCHITECTURE.md) for the reduced-order model. Local interactive handling and performance acceptance remain pending.

## What's New in v1.6.0 — Track Environment & Visual Upgrade

- Six distinct procedural environments, including 3D grandstands and garage frontage, forests, pavilions, Ferris wheel, harbor marina, highland buildings and Vegas night skyline. All props are decorative, with footprint clearance against the entire circuit.
- Shared low-poly meshes in both render modes; cached near/far LOD, view culling, per-circuit color palettes, distant color blending and camera-depth sorting within rendering passes.
- Solid-mode banked shoulders, edge markings, actual start grid paint and checkered timing line, surface-projected car shadows, improved ideal-line ribbon, deferred fence/gantry pass, far-to-near rivals.
- Chase camera is slightly farther back and tilted toward the track; all three views retained. Vegas cockpit mirror colors now match the night palette.
- Press **F9** to toggle Full / Reduced scenery detail (saved in profile). Existing controls, physics, race rules, layouts and lap records remain unchanged.

![Offline raster previews of six environments](images/09_scenery_v160_preview.png)
![Offline comparison of both render styles](images/10_render_modes_v160_preview.png)

These images are generated from actual game draw calls using an optional Pillow adapter, not SDL screenshots. See [TESTING.md](TESTING.md), [KNOWN_ISSUES.md](KNOWN_ISSUES.md) and [UPGRADE.md](UPGRADE.md). The real interactive playtest is still pending. No added runtime dependencies.

## What's New in v1.5.0 — Core Stability & Race Integrity

- All six fictional layouts rebuilt as smooth closed circuits with an approximately 5 m sample interval and a straight 20-car grid. Elevation, banking, street fences and circuit identities retained; old lap records are archived separately.
- Fixed-step 120 Hz simulation independent of render FPS (250 ms catch-up cap), ordered sector checkpoints and forward-only timing-line validation.
- Flying laps, checkered-flag classification including lapped cars, terminal DNF, accelerated remaining field, six-round championship points and qualification scoped to one matching race.
- Real oriented-box SAT contact for player/AI and basic AI/AI contacts; position is reprojected after correction.
- Atomic profile writes, previous-good `.bak` file, validation and legacy migration; save failures are visible in the menu/results.
- First modular core (`wgpcore/`), regression tests and GitHub Actions on Linux and Windows.

![Reconstructed circuit layouts](images/08_circuit_layouts_v150.png)

See [CHANGELOG.md](CHANGELOG.md), [TESTING.md](TESTING.md), [UPGRADE.md](UPGRADE.md) and [KNOWN_ISSUES.md](KNOWN_ISSUES.md). Original gameplay screenshots remain historical v1.4j visual references.

## Retained v1.4j graphics and cockpit features

- **Switchable `WIREFRAME` & `GP1 SOLID` Render Modes (`[V]` Key or Setup Menu):**
  - Toggle live during driving via **`V`** (or configure **RENDER STYLE** in the Weekend Setup Menu) between classic 1990s pure 3D wireframe vector rendering (`WIREFRAME`) and DOS *Grand Prix 1* style shaded 3D polygon rendering (`GP1 SOLID`) with near-plane polygon clipping (`_clip_poly_near_z`) to reduce lower-viewport flicker.
  - **`GP1 SOLID` Chase & Track View:** Renders circuit-specific sky and terrain, including a night palette for Vegas, shaded horizon mountains, medium-grey tarmac, alternating red/white corner kerbs, speed-graded ideal racing line ribbon, solid grandstands/SAFER walls, and multi-faceted 3D F1 cars with suspension wishbones, parallel cylindrical tires with alloy rims, active `X-Mode` aero flaps, and a yellow driver helmet.
  - **`GP1 SOLID` F1 Cockpit View:** Renders the colored monocoque cowl and cockpit tub, solid front nose cone, active front wing, parallel front tires with rims, solid mirror housings with sky/tarmac reflections, and a shaded carbon/alloy butterfly steering wheel with shift paddles.
- **Persistent Render Style (`~/.wire_gp_profile.json`):** Your preferred render mode (`WIREFRAME` or `GP1 SOLID`) is saved automatically across sessions.

---

## Running from Source (`venv` + `pip`)

### 1. Linux / macOS

```bash
cd wire_gp
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
python3 wire_gp.py
```

### 2. Windows (PowerShell)

```powershell
cd wire_gp
python -m venv .venv
.venv\Scripts\activate
pip install --upgrade pip
pip install -r requirements.txt
python wire_gp.py
```

---

## Building Standalone Binaries & Linux Desktop Launcher

### Linux (Linux Mint / Ubuntu / Debian / Arch)

```bash
chmod +x build.sh install_desktop.sh uninstall_desktop.sh
./build.sh
./install_desktop.sh
```

### Windows (PowerShell)

```powershell
.\build.ps1
```

---

## Documentation & License

- **[MANUAL.md](MANUAL.md):** Illustrated Pilot's Field Manual with screenshots comparing **Wireframe** and **GP1 Solid** views (Chase Cam, F1 Cockpit, Street Circuits, and Weekend Setup), Championship rules, and full keyboard/wheel reference.
- **[CONTEXT.md](CONTEXT.md):** Technical architecture and continuity handoff, with links to the core design and test procedure.
- **[ARCHITECTURE.md](ARCHITECTURE.md)**, **[REBUILD.md](REBUILD.md)** and **[REFERENCE_DATA.md](REFERENCE_DATA.md)**: subsystem design, reconstruction steps and precise data.
- **[TESTING.md](TESTING.md)** and **[UPGRADE.md](UPGRADE.md)**: regression and Git-overlay procedures.
- Released under the [MIT License](LICENSE).

Windows installer (optional): build `dist/wire_gp.exe` on Windows, then compile `packaging/wire_gp.iss` with Inno Setup 6. The `.github/workflows/build.yml` can build Linux/Windows artifacts by explicit manual dispatch only or manual dispatch; binaries and installer have not been produced locally in this release.


Historical names, credits, setup instructions and test claims refer to the versions shown, not current release policy. See [README](README.md) and [PUBLIC_RELEASE](PUBLIC_RELEASE.md).
