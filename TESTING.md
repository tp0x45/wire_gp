# Testing v2.0.0-rc9

> RC9 public source candidate: independent display names, AI-assisted credits, MIT and distribution notices; simulation, saved profile keys and revisions unchanged from RC8. Historical names and evidence below refer to their original versions. See [README](README.md) and [PUBLIC_RELEASE](PUBLIC_RELEASE.md).

RC8 maintainer-provided Linux log: 146 tests passed (including SDL render smoke), 47.830 s; 28 isolated AI laps, 7/7 player pit routes, 20/20 simultaneous AI services, and four powertrain straight runs succeeded. This is RC8 evidence, not a native RC9 or frozen binary certification. RC9 preparation regression: 146 discovered, 145 passed, one SDL test skipped (Pygame unavailable); see [RC9 test log](validation/rc9-tests.txt) and [source review](validation/rc9-source-review.txt).


## RC8 executed verification

146 discovered, **145 passed**, zero failures, one native SDL skip. [Full transcript](validation/rc8-tests.txt). Seven new methods check unchanged centerlines and elevation, safety layout profiles and chord clearance, pit/tunnel exclusions, Adriatic prop clearances, distinct surface forces and digital response, monotonic AI target profiles, legacy profile/championship/record migration, archive design selection and numeric braking boards. Existing braking test now samples gravel rather than newly paved runoff; legacy scenery tests explicitly retain the legacy scene. All prior pit and drivetrain regressions pass.

- [RC8 AI isolated lap calibration](validation/rc8-ai-laps.json): 28 warmed second laps at 70/88/100/110% on seven circuits; exact skill and BALANCED driver, CLASSIC, no traffic. All seven are strictly ordered by skill; highest measured lateral demand/grip ratio 0.966. [RC7 baseline](validation/rc7-ai-baseline.json) uses 88/103% with identical harness. Adriatic at 88% reaches 312.38 km/h vs 266.44; lap time 71.58 vs 71.72 s. Not a human comparison. See [TRACK_DESIGN](TRACK_DESIGN.md) for complete table.
- [Adriatic powertrain regression](validation/rc8-powertrain.json): identical RC7 four-case actual 600 m numerical tests, all G8, no damage. CLASSIC no ERS 300.09 / ERS 349.31 km/h; DRY no ERS 297.69 / ERS 349.18 km/h.
- [Pit regression](validation/rc8-pit-validation.json): 7/7 player SOFT changes/exits, zero damage, 37.042–37.150 s; 20/20 simultaneous AI HARD changes/exits at Veloce, 72.1 s. Complete CHANGEABLE spectator races on [Adriatic](validation/rc8-adriatic-changeable.txt) (310.008 s) and [Monte Harbor](validation/rc8-harbor-changeable.txt) (303.150 s): both 20 finishers and 20 pit stops.
- [RC7 baseline render](validation/rc7-rc8-render-baseline.json) and [RC8 render](validation/rc8-render-benchmark.json): 21 warmed Veloce DRY LOW static full-grid frames at 800×600, instrumented fake SDL draw calls only. Compact Wireframe 9.142→8.936 ms and 1116→1097 calls; Solid 16.106→14.391 ms and 1115→1106 calls. These are scenario-specific CPU measurements, not native FPS; mid-lap runoff rendering can cost more.

```bash
python -m unittest discover -s tests -v
python tools/validate_ai.py --output /tmp/rc8-ai.json
python tools/validate_pitlane.py --output /tmp/rc8-pit.json
python tools/validate_powertrain.py --output /tmp/rc8-powertrain.json
python tools/benchmark_grid.py --circuit 7 --spectator --weather CHANGEABLE
python tools/benchmark_grid.py --circuit 4 --spectator --weather CHANGEABLE
python tools/benchmark_pit.py --frames 21 --output /tmp/rc8-render.json
```

Native SDL, sound, real controller, full-grid FPS and Linux/Windows builds remain pending. GitHub Actions were not enabled or run. Earlier release results below are historical.

---

## RC7 executed verification

139 discovered, **138 passed**, zero failures, one native SDL skip. Seven new test methods cover all eight gears in unboosted X, force/power and rev bounds, gear hysteresis and kickdown, 400 m rolling acceleration, reachable pace on seven circuits, one-time record migration, and actual Adriatic main-straight test in CLASSIC/DRY without/with ERS. Existing tests remain, with expected profile revision changed to 2. [Test transcript](validation/rc7-tests.txt).

- [Flat-road calibration](validation/rc7-physics-calibration.json): actual 120 Hz player integration. X/no ERS 2.725 s to 100, 4.875 s to 200, 12.633 s to 300, peak 316.43 km/h, G8. Z/no ERS peak 294.46 km/h. X/ERS held peaks 349.49 km/h before battery depletion; 0–300 is 6.858 s, faster than the initial design target. Full numerical conditions and values in [PHYSICS](PHYSICS.md).
- [Adriatic main straight](validation/rc7-adriatic-straight.json): 600 m from initial pose −300 m / 200 km/h, actual circuit, numerical steering harness, damage enabled, no teleport after placement, automatic gearbox and aero, F3 OFF. G8 in all four cases: CLASSIC no ERS 300.09, ERS 349.31; DRY no ERS 297.69, ERS 349.18 km/h. No damage, centerline held. Not a full lap, not a braking instruction.
- [Pit validation](validation/rc7-pit-validation.json): 7/7 continuous SOFT changes and exits, no damage, ~37.0–37.2 s. Veloce 20/20 simultaneous HARD services and exits in 72.1 simulated seconds.
- Full three-lap CHANGEABLE spectator races: [Adriatic](validation/rc7-adriatic-changeable.txt) 306.433 s; [Monte Harbor](validation/rc7-harbor-changeable.txt) 293.342 s; both 20/20 finishers and 20 stops. Does not guarantee arbitrary traffic or wet tyre balance.
- [Static render comparison](validation/rc7-render-benchmark.json), Veloce DRY 800×600 LOW 20 cars, 15 warmed frames: Compact world Wireframe 9.248 ms/1116 calls, Solid 15.920 ms/1115 calls. Call counts unchanged from RC6, Full HUD 26 calls including one added power text row. RC6 historical medians 11.202/17.663 ms; different runs with noise, not evidence of native FPS improvement. No SDL, physics or audio in this benchmark.

```bash
python -m unittest discover -s tests -v
python tools/calibrate_physics.py --output /tmp/rc7-physics-local.json
python tools/validate_powertrain.py --output /tmp/rc7-powertrain-local.json
python tools/validate_pitlane.py --output /tmp/rc7-pit-local.json
python tools/benchmark_grid.py --circuit 7 --spectator --weather CHANGEABLE
python tools/benchmark_grid.py --circuit 4 --spectator --weather CHANGEABLE
python tools/benchmark_pit.py --frames 15 --output /tmp/rc7-render-local.json
```

Pygame and native binaries not available in preparation environment; native SDL test skipped. Actual manual handling, graphical FPS, audio, USB wheel/gamepad and Linux/Windows executables remain pending. Both GitHub workflow recipes now have only `workflow_dispatch`, preserving future local/optional build support without automatic push/PR/tag runs; the repository Actions settings were not changed and should stay disabled. Earlier sections below are historical.

---

## RC6 executed verification

132 discovered, 131 passed, zero failures, one native SDL skip. Seven new test methods cover all seven route geometries and clearance, continuous player-integrator entry/service/exit, shared AI box, practice reset and reservation cleanup, wall contact and limiter without request, legal timing crossing without best-lap eligibility, old/new replay geometry and both renderers/all four cameras plus deterministic PCM. See [test transcript](validation/rc6-tests.txt). Legacy strip regressions are retained explicitly in their historical fixture mode.

- [Player and queue validation](validation/rc6-pit-validation.json): all seven player test drives complete a SOFT tyre change and exit without damage, starting with 10% damage and worn tyres; a steering test controller is used only by the harness. No teleport after initial pose. Veloce simultaneous requests: all 20 AI fit HARD and exit in 82.183 simulated seconds.
- [Adriatic](validation/rc6-adriatic-changeable.txt) and [Monte Harbor](validation/rc6-harbor-changeable.txt): complete three-lap CHANGEABLE spectator races, each 20/20 classified and 20 pit stops. This does not prove freedom from deadlocks in arbitrary traffic.
- Staged Veloce DRY 800×600 LOW start grid, 19 opponents, median of 15 warmed frames, Compact HUD: Wireframe world 10.503→11.202 ms, Solid 17.084→17.663 ms (RC5→RC6). Draw operations 1088→1116 and 1041→1115 respectively. Full HUD world medians 9.205→10.100 and 17.449→17.210 ms. These are instrumented CPU calls, not native FPS; physics, audio and rasterization excluded. Raw [RC5 baseline](validation/rc6-rc5-pit-benchmark.json) and [RC6](validation/rc6-pit-benchmark.json).

```bash
python -m unittest discover -s tests -v
python tools/validate_pitlane.py --output pit-validation-local.json
python tools/benchmark_pit.py --frames 15 --output pit-benchmark-local.json
python tools/benchmark_grid.py --circuit 7 --spectator --weather CHANGEABLE
python tools/benchmark_grid.py --circuit 4 --spectator --weather CHANGEABLE
python tools/pitlane_diagrams.py
```

Native SDL, PyInstaller, physical controllers, real FPS, audio listening and interactive merge acceptance are not verified in the preparation environment. Images 83–89 are offline render outputs from numerical or staged states, not native captures. Earlier test evidence is historical.

---

## RC5 verification

Seven new regressions cover A/Z versus WASD, moving 180/360-degree recovery and release, start/DNF/speed guards, full approach and actual tyre service across all seven circuits (alternating dry/wet), pit guidance and assist opt-out, forward/reverse transition, and 120 Hz clock independence at 15/30/50/60 FPS plus explicit dropped wall-time accounting. 125 discovered, 124 passed, 1 native SDL skip in the preparation environment. See `validation/rc5-tests.txt`. New images 75–82 are generated by actual draw functions through a Pillow adapter; pit countdown and completed state come from real fixed-step service. A staged RC4/RC5 CPU draw benchmark with 19 opponents and LOW at 800×600 shows Full HUD draw calls decreasing from 41→24 in Wireframe and 44→24 in Solid. Solid world medians range 15.26–16.22 ms across the runs; this is not native FPS and excludes physics/audio/SDL. Compact adds FPS and expanded essential information (1→3 HUD calls). See `validation/rc5-rc4-hud-benchmark.json`, `validation/rc5-hud-benchmark.json`, and `tools/benchmark_hud.py`. Native input, FPS/audio, interactive traffic and Windows/Linux executable acceptance remain open.

---

## RC4 executed verification

118 discovered: 117 passed, zero failures, one native SDL skip. Six new tests exercise polarity/asymmetric steering/dead zones, capture noise and ambiguity, separate devices/neutral arming/hotplug, combined axes/conflicts, invalid-profile/record preservation, and menu calibration/save/cancel/render contracts at 800×600 and 1920×1080. Actual transcript: `validation/rc4-tests.txt`. Native smoke now includes Controller Setup. No real devices, Pygame or PyInstaller are available in the preparation environment; native hardware, SDL and executable tests are pending. Previous RC3 benchmarks are retained as historical evidence, not RC4 FPS measurements.

---

## RC3 executed verification

112 discovered: 111 passed, 0 failed, 1 SDL skip. Six new tests cover negative-cell spatial index and rotated OBB, trunk/non-solid selection, clear centerline on all 7 circuits and 52 tunnel wall footprints, velocity response, actual player environment collision and Damage ON/OFF with lap invalidation, adaptive hysteresis and PCM/shift timer. All previous RC2 tests remain. `validation/rc3-tests.txt` is the actual test transcript. `validation/rc3-physics-calibration.json` records the 4 controlled speed curves and brake distance from actual integrator; see Architecture. No change to FormulaCar update coefficients. Staged CPU draw benchmark `validation/rc3-profile-benchmark.json` uses same tool and scene methodology as RC2; not native SDL FPS. Repeated RC2 and RC3 draw benchmark sequentially in the same environment: all 32 draw-call counts identical; median RC3/RC2 frame-time ratio 1.037. Veloce Chase LOW: Wireframe 8.74 → 9.47 ms, Solid 14.46 → 14.88 ms. Small timing regression/noise remains possible; these runs omit physics, audio and SDL. Raw baseline in `validation/rc3-rc2-repeat-benchmark.json`. No native Pygame or PyInstaller available. Actual environment impact feel, audio timbre, adaptive quality on weaker PCs and binaries remain release gates.

---

## RC2 executed verification

106 discovered: 105 passed, 0 failures, 1 SDL test skipped. Seven new regressions cover frustum/LOD, persistent settings and records, all 224 full-grid track/camera/renderer/quality contracts, camera-relative Doppler/pan, recorded RPM/throttle and pause mute, external stereo PCM, and scaling/cockpit restoration with mock surfaces. Existing PCM length assertion updated for 90 ms. All prior simulation tests retained. Native smoke additionally checks 75% scene scaling (56 existing world cases still retained).

Controlled 800×600 staged 20-car start grid (19 AI + player), median of 9 warmed frames, instrumented DrawRecorder, **no SDL rasterization, no physics/audio, no internal scaling in adapter**. Full RC1 baseline vs RC2 quality profiles; different quality intentionally means less detail. Not target FPS.

| Circuit | Camera | Renderer | RC1 Full (ms) | RC2 Low | Balanced | High | Ultra |
|---|---|---|---:|---:|---:|---:|---:|
| VELOCE | CHASE | WIREFRAME | 34.86 | 8.87 | 13.61 | 23.50 | 31.28 |
| VELOCE | CHASE | GP1 SOLID | 52.49 | 14.84 | 21.96 | 31.41 | 40.51 |
| VELOCE | TV | WIREFRAME | 37.73 | 9.17 | 14.67 | 24.35 | 34.26 |
| VELOCE | TV | GP1 SOLID | 57.25 | 17.34 | 26.24 | 37.05 | 45.48 |
| ADRIATIC | CHASE | WIREFRAME | 35.78 | 8.94 | 13.41 | 24.28 | 32.01 |
| ADRIATIC | CHASE | GP1 SOLID | 53.59 | 16.23 | 24.42 | 34.07 | 41.91 |
| ADRIATIC | TV | WIREFRAME | 36.81 | 9.55 | 16.13 | 25.47 | 33.61 |
| ADRIATIC | TV | GP1 SOLID | 60.75 | 18.45 | 29.21 | 40.11 | 48.02 |

Raw data: [RC1](validation/rc1-profile-benchmark.json), [RC2](validation/rc2-profile-benchmark.json). Reproduce against an extracted previous tree with `python tools/benchmark_profiles.py --root /path/to/rc1/wire_gp --output rc1-local.json` and against current source with `python tools/benchmark_profiles.py --output rc2-local.json`. Actual native staged-frame test: `python tools/benchmark_native.py --circuit 1 --frames 90 --output native-benchmark.json`. This draws real Pygame surfaces, HUD and display flip, excludes simulation/audio; use actual playtest for end-to-end FPS. See [Performance](PERFORMANCE.md). RC1 numeric results below remain historical.

---


## RC1 verification results (preparation environment)

- 99 discovered, 98 passed, 0 failed, 1 skipped: optional real SDL test. Six added regression tests cover corrupt profile fallback, extreme integer fallback, malformed archives, failed display rollback, failed settings saves, native smoke failure report without SDL. Existing tests retained.
- `tools/benchmark_rc.py`: 14 cases (seven circuits × CLASSIC/WET), 20 AI, 240 steps per case at 120 Hz; finite final positions and speeds. Measured 1466.5–2184.2 simulated steps/s (median 2018.95) on preparation host; does not include real rendering/audio/input. 56 draw-contract cases across detail and rendering styles; median per case 24.56–70.69 ms including instrumented validation, not native FPS. Raw [benchmark data](rc-benchmark.json).
- Full races: Adriatic CHANGEABLE, 20/20 finish, 18 pit stops; Monte Harbor WET, 20/20 finish, no pit stops. Three laps each. Raw logs in [Adriatic](validation/adriatic-changeable.txt) and [Harbor](validation/harbor-wet.txt).
- Real SDL dependency installation failed; native builds and installer not executed. No claim of real desktop gameplay.

```bash
python -m unittest discover -s tests -v
python tools/benchmark_rc.py --output rc-benchmark-local.json
python tools/benchmark_grid.py --circuit 7 --spectator --weather CHANGEABLE
python wire_gp.py --smoke-test --capture-dir dist/source-smoke
./build.sh
./dist/wire_gp --smoke-test --capture-dir dist/native-smoke
```

On Windows, build.ps1 runs frozen smoke. On clean Windows with Inno Setup 6, run `./packaging/verify_windows.ps1` to compile, install, smoke and uninstall. GitHub tag workflow produces native evidence and SHA256SUMS. [Release checklist](RELEASE_CHECKLIST.md) distinguishes pending local tests from executed tests.

---

## Additional v1.9.3 acceptance tests

`python -m unittest discover -s tests -v`: five new tests in `test_garage.py` cover all settings, persistence/record preservation, garage cancel/confirm, page navigation, and source geometry/branding. The renderer-contract test iterates all 16 liveries in both render modes at 800×600 and 1920×1080. Current expected count: 93 tests total, 92 pass and one SDL test skips if Pygame is absent. Native smoke now renders Home, Settings, Garage and Controls before race renders. The preview script uses optional Pillow, not a runtime dependency.

Local checklist: run F11 through six resolutions and F fullscreen; select garage livery then cancel and verify old livery, confirm another and restart; check three controls pages at 800×600; check X/Z preview, close wheels, F12 PNG, real gameplay and audio. Run `--smoke-test` on each frozen executable, not just Python. CI configured, not run here.

---

## v1.9.2 additional tests

`python -m unittest discover -s tests -v` includes `test_final_polish.py`: distinct morphs and stable tags, preserved wheel envelope, both archive formats round-tripped from actual Recorder data, isolation of archived visual scene and profile bytes, invalid inputs, director score/shot positions, tunnel geometry/prop clearance, home and tunnel render contract. `python tools/preview_final_polish.py` regenerates staged renders (optional Pillow).

Native smoke test: `python wire_gp.py --smoke-test` or run `./dist/wire_gp --smoke-test` on Linux; PowerShell `Start-Process -FilePath (Resolve-Path 'dist/wire_gp.exe') -ArgumentList '--smoke-test' -Wait -PassThru` then inspect ExitCode. This constructs a temporary profile with dummy video/audio, draws Home and all camera/render combinations on Adriatic, and exits. Tag workflow runs on actual OS before artifacts upload, generates SHA-256 manifests. Not performed here: Pygame and PyInstaller cannot be installed in this environment. Test real fullscreen, input, audio, screenshots, long archives and FPS locally; smoke is not a playtest.

Suggested acceptance: Home at 800x600 and 1920x1080; cycle all liveries; create F5 archive, exit race to Setup, Esc to Home, open library, seek and switch shots; compare profile before/after playback; drive through tunnel in dry and wet; observe roof and lighting at entry/exit and TV high angle; F6 while Spectator/TV replay vs normal driving; verify both native binaries and install separately.

---

## Historical baseline and previous-release details

From repository root with the existing virtual environment activated:

```bash
python -m pip install -r requirements.txt
python -m compileall -q wire_gp.py wgpcore tests
python -m unittest discover -s tests -v
```

The pure numeric/session tests need NumPy but not Pygame; the real SDL dummy-video smoke test needs Pygame. It renders all 7 circuits × 2 styles × 4 cameras × 2 scenery settings, plus menu, HUD, results and help. No test writes to the user's real profile. GitHub Actions runs the suite on Ubuntu and Windows with Pygame installed.

## Release preparation verification

- 62 numerical, headless and renderer contract tests passed in the preparation environment. One real SDL smoke test is skipped because Pygame was unavailable. Syntax compilation and ZIP integrity also checked.
- Actual AI driving through a complete lap on each circuit, actual 20-car fixed-step start for two simulated seconds, a complete three-lap championship round with three AI finishers after early player DNF, and synthetic boundary cases for checkpoints, invalid laps, reverse crossings, finish order, checkered/lapped cars, DNF, qualification and championship.
- Six track centerlines have no proper segment self-crossings; sampled remote centerline separation exceeds 33 m; grid is straight for 227 m; projection round-trip and valid aero zones tested. These are numerical checks, not guarantees of every possible contact or gameplay condition.
- Profile round-trip, malformed fields, backup recovery, simulated write failure, legacy migration and all six championship rounds tested.

- Six visual tests: deterministic RNG isolation, all-circuit footprint clearance and prop separation, circuit identity/night palette, finite bounded mesh vertices and LODs, same-physics record compatibility with saved detail preference, render draw-call contract across 72 start-grid cases plus six mid-lap cases. The draw recorder checks finite coordinates and colors; it is not SDL.
- Optional offline raster previews: install Pillow separately (`python -m pip install Pillow`) and run `python tools/preview_scenery.py` and `python tools/preview_driving.py` from repository root. This developer utility uses real render functions with a substitute draw backend; Pillow is not a game dependency.

- Fourteen v1.7.0 regressions: friction circle, surface/aero/damage effects, signed banking, exact boost/regen energy limits, actual player deployment and recovery, combined braking/steering and runoff, reverse transition, finite stress sequence, braking envelope, wrapped traffic gaps and stopped leaders, safe passing/commitment, AI acceleration bounds and one-time physics archive.
- Additional deterministic full-grid scenario: Veloce, 19 AI, Club, three laps, early player DNF, fixed 120 Hz; all 19 AI completed and classified (headless). Reproduce using `python tools/benchmark_grid.py`. This is not a human-driven race or real FPS test.
- Current images 11–14 and 17 include menu and HUD. Images 15–16 show current environments/modes. The scripts stage poses and use actual drawing functions through Pillow; FPS is unavailable.

- v1.8.0 adds 11 regressions: compound ranking and wear, fuel consumption/bounds, weather timeline, service location/speed/time and one-shot guard, pit geometry across six circuits, integrated player service and limiter, actual AI pit approach, Classic record migration, finite detail faces, wet render contract in six style/camera combinations. SDL smoke also covers strategy mode when available.
- Reproduce current illustrated menu/Chase/wet Cockpit/pit/Halo/service previews using `python tools/preview_weekend.py` (optional Pillow). Historical generators write historical filenames using current engine, so do not overwrite historical images accidentally.
- Changing-weather full field: Veloce, Club, 3 laps, early player DNF, seed 17. All 19 AI classified as finishers; 18 AI pit stops; 212.458 simulated seconds (not wall-clock time). Reproduce with `python tools/benchmark_grid.py --weather CHANGEABLE --ai 19`.

## Manual acceptance checklist

- Strategy: select WET with WET tyres and compare with SOFT; confirm grip, fuel and wear HUD, B/T controls, entry at 80 km/h, stationary amber-box service, tyre change and damage repair, return to track. Try CHANGEABLE with 19 rivals and confirm congestion behaviour. Confirm Classic lap records persist, strategy laps do not overwrite them, and strategy R is practice-only.

- Launch, select all seven tracks; verify 20-car grid alignment and map. Drive one lap each, including tight Harbor corners. Try both renderers and all four cameras at every resolution; toggle F9 and confirm persistence. Compare FPS in Ardennes and Vegas with 19 opponents. Check near-plane clipping, start grid, shadows, skyline and mirrors; look for artifacts in banked corners.
- Check keyboard, analog steering/pedals, manual gears, F2–F8, aero, ERS, mute, audio, mirrors and pause/help. Test low FPS; compare physics pacing and feel.
- Practice: outlap, valid lap, offtrack and R reset. Qualify two flying laps then Enter to same-track GP; change track/field and confirm stale qualification is not reused.
- Race: clean finish, lapped player/AI, terminal DNF, early DNF fast-forward, 0 AI solo and full field. Verify results pages and championship points; exit/relaunch and continue championship.
- Compare brake assist, TC/ABS on/off, cornering, kerb/runoff, ERS boost/regen, AI passing and four difficulty settings. Check save profile and `.bak` with separate temporary/test account. Verify prior record archive and retained stats; test reset confirmation only against disposable profile.
- Build standalone binaries on target OS; Linux desktop installer/uninstaller; Windows EXE launch. Verify real sound and wheel on physical hardware.

The GUI, measured real-time FPS, sound, wheel and native build remain unverified in the preparation environment; do not treat the numerical pass as a completed playtest.

## v1.9.0 presentation verification

All seven layouts are tested for closure, separation, projection, grid, aero and pit geometry. Rendering contract expanded to four camera modes. `test_presentation.py` covers new/old season lengths, replay bounds/interpolation/restoration including exceptions, valid lap integration, ghost and CSV, rejection of incomplete lap traces, spectator countdown/grid/results/no personal stats, TV and replay draw contract, visual damage, rival selection and stereo PCM synthesis via mocked backend.

```bash
python -m unittest discover -s tests -v
python tools/benchmark_grid.py --circuit 7 --spectator --weather CHANGEABLE
python tools/preview_presentation.py  # optional Pillow, staged poses; synthetic graph samples
```

The recorded Adriatic CHANGEABLE spectator benchmark completed all 20 AI, three laps, 18 pit stops, ~300.267 simulated seconds (not wall-clock time). No user profiles touched. SDL dummy test is skipped without Pygame; local interactive acceptance must include all four cameras, replay controls, valid lap telemetry/ghost, CSV location, spectator behavior and both renderer styles, then build and listen to audio.


## v1.9.1 verification

`tests/test_polish.py` checks preference persistence without record migration, six resolutions, focal scale, all seven map bounds, liveries and number geometry, Adriatic walls, rolling and full archive parsing and lifecycle, contextual keys, About draw dispatch, compact/full renderer contracts. Current run: 82 discovered, 81 passed, 1 skipped (native SDL unavailable). Existing physics and race logic tests retained. No user profile touched.

```bash
python -m compileall -q wire_gp.py wgpcore tests tools
python -m unittest discover -s tests -v
python tools/export_reference.py
python -m pip install Pillow  # only needed for previews
python tools/preview_polish.py
```

Local acceptance (not yet run): check all six F11 resolutions, fullscreen F and fallback, menu selection/map with active six/seven-round championship, I changes livery in both modes, H full/compact, F4/F5 setup and unchanged live aids, F12 PNG opens correctly, U JSON decompresses, F5 recording spans full race and closes on normal quit, L RAM playback does not affect live state. Run all seven tracks in both modes and four cameras, listen to audio, check physical wheel. Verify GitHub Actions native build matrix; on Windows compile packaging/wire_gp.iss with Inno Setup 6 after building EXE. Do not tag production-ready 2.0 until actual target-system acceptance.
