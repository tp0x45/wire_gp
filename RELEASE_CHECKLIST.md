# WIRE GP v2.0.0-rc9 — release acceptance gates

> RC9 public source candidate: independent display names, AI-assisted credits, MIT and distribution notices; simulation, saved profile keys and revisions unchanged from RC8. Historical names and evidence below refer to their original versions. See [README](README.md) and [PUBLIC_RELEASE](PUBLIC_RELEASE.md).


## RC8 acceptance gates

- [x] Seven unchanged centerlines; safe barrier chord sampling, pit and tunnel exclusions, deterministic scenery and surface classification.
- [x] 28 isolated AI laps, difficulty monotonic and measured peak lateral demand ratio ≤1 in tested cases; raw RC7 baseline.
- [x] RC7 straight, seven pit entries/exits and twenty-car queue, two complete CHANGEABLE grids.
- [x] Profile difficulty migration, revision-2 records archive, legacy/current replay scenes.
- [x] English technical specification, seven circuit views and generated reference/diagrams.
- [ ] Human comparison on Adriatic at 88/96/100/103%, manual braking and digital handling; check all circuits, runoff and street walls, wet traffic.
- [ ] Real native 800×600 LOW/AUTO full-grid FPS and audio, actual USB controllers, Linux/Windows binaries.
- [ ] Do not enable or trigger GitHub Actions; workflow recipes manual-dispatch only.

---
## RC7 gates

- [x] Eight usable gears without ERS in flat X test; force/power cap, rev cut, hysteresis/kickdown, launch and calibrated acceleration regressions.
- [x] Seven-circuit bounded reachable pace, separate braking ceiling, real Adriatic 600 m CLASSIC/DRY tests, all G8.
- [x] Revision 1 record migration, prior pit regressions, 20-car queue and two complete CHANGEABLE races.
- [x] English documentation and generated source reference / SVGs.
- [ ] Interactive Adriatic playtest (F2 ON, F3 OFF), without/with ERS, manual A/Z and controller; tune speed/AI balance, braking, wear, long race energy and handling as needed.
- [ ] Actual 800×600 full-grid FPS, native SDL/audio, hardware controllers, Linux/Windows builds and installer.
- [ ] No automatic GitHub workflow runs; user-disabled Actions remain disabled. Workflow recipe is manual-dispatch only; do not change repository settings or run workflows.

Earlier release gates remain applicable when unresolved.

---

## RC6 gates

- [x] Seven-circuit headless geometry clearance and continuous numerical entry/service/exit.
- [x] Simultaneous 20-car queue and two complete changeable-weather spectator races.
- [x] Separate route timing, legacy/new replay scene selection and contact regressions.
- [x] Offline preview of entry, box, service, exit and TV.
- [ ] Interactive full pit lane on all seven circuits in both renderers; safe manual merge, repeated stops, shared-box traffic and collisions.
- [ ] Native SDL tool/engine audio in replay, actual 800×600 full-grid FPS versus RC5, controller and Linux/Windows binary/installer gates.

---

## RC5 gates

- [x] A/Z, legacy WASD, low-speed rotation and reverse recovery regressions.
- [x] Headless approach, stop and change tyres on all seven circuits; no duplicate service.
- [x] 120 Hz fixed clock check at 15–60 FPS; explicit dropped time for severe stalls.
- [x] Offline Compact/Full and pit-service preview review at 800×600.
- [ ] Interactive test A/Z, Power Turn near scenery/traffic, manual and assisted pit stops on actual Linux desktop; verify release of brake and merge, repeated requests and tyre wear.
- [ ] Actual 800×600 HUD and FPS compared with RC4, replay sound, real USB hardware and both native binaries/installer. Do not mark 2.0 stable until acceptance.

---

## RC4 additional release gates

- [x] Fake-device normalization, calibration, conflict rejection, neutral arming and disconnect/reconnect regression.
- [x] Profile migration and save/cancel contract; 800×600 and widescreen panel render contracts.
- [ ] Physical wheel/pedals (including separate USB units), gamepad and joystick on Linux/Windows: axis mapping, buttons, restart persistence, hotplug and keyboard fallback. See [Input Devices](INPUT_DEVICES.md).
- [ ] Native SDL smoke with Controller Setup; recheck RC3 graphics performance and audio. Existing gates below still apply.

---

## RC3 gates

- [x] RC2 user observed up to ~50 FPS at 800×600 with 19 opponents on reference PC (peak only, not sustained or RC3).
- [x] 111 automated tests passed; static footprints, response, damage toggle, adaptive governor and PCM checked; one native SDL test skipped.
- [x] Flat-road actual integrator acceleration/brake calibration; no powertrain retuning. Architecture with eight vector figures, reference data and new screenshots updated.
- [ ] RC3 sustained FPS on i5-10400/UHD630 (LOW/AUTO and BALANCED+Adaptive, full grid), and weaker PC if available; target >=30 sustained. Compare native benchmark/RC2 under same settings, test both renderers.
- [ ] Drive into visible tree/building/wall on open track with damage ON and OFF; tunnel side-wall scrape and open portals, no phantom impacts on empty runoff; check reset and DNF.
- [ ] Listen to live and rolling/archive TV across all cameras, including pause/seek/mute; check roughness and audio underrun. No reverb promised.
- [ ] All circuits, wheel/input/audio, display/fullscreen, Linux/Windows actual binaries and installer, native screenshots. Only tag stable after acceptance.

---

## RC2 status and target acceptance

- [x] 105 tests pass; one native SDL skip. Full-grid profiles tested across all seven circuits, four cameras and two renderers. Recorded audio parameters and stereo PCM validated numerically.
- [x] RC1 vs RC2 staged CPU draw-contract benchmark. Source-level improvements measured; no claim of target FPS.
- [ ] On i5-10400/UHD630, test actual 800×600 and 1280×720 full-grid LOW/AUTO, BALANCED and ULTRA, both renderers. Target ≥30 sustained FPS, preferably 45–60 in LOW; no guarantee. Repeat on weaker CPU if available. Use comma, period, screenshot F12 and native benchmark. Test 75/50/100% render scale, cockpit HUD and display fallback.
- [ ] Rolling replay and pre-RC2 archive in each camera, audible pass-by TV Doppler/pan, M mute, Space pause, seek and return; assess 90ms audio latency/underruns on slow hardware. Check both live Spectator and archive.
- [ ] Actual Linux/Windows SDL, binaries, installer and all prior release gates. Stable tag only after real acceptance. RC1 status below historical.

---


RC1 is a source prerelease. Stable 2.0 requires target-system evidence. Mark each gate after actual execution; record machine, OS, renderer, resolution and result. Do not confuse simulated or staged results with interactive verification.

## Completed in preparation environment

- [x] All existing regressions and six new reliability tests: 98 passed, one SDL test skipped.
- [x] 14 full-grid numeric start workloads, all circuits, CLASSIC/WET; finite state and instrumented draw-call tests.
- [x] Three-lap Adriatic CHANGEABLE and Monte Harbor WET spectator races (20/20 finish each).
- [x] Source documentation, reference data and RC1 staged preview refreshed; previous files preserved.

## Native and interactive acceptance (pending)

- [ ] CI Linux and Windows suites with actual Pygame: zero failures and no skipped SDL test.
- [ ] Linux and Windows frozen executables: exit 0, native `smoke-report.json` PASS, 56 world cases, correct version and 11 PNGs (four panels + seven circuits). Verify SHA-256.
- [ ] Windows installer compiles; install/launch/uninstall on a clean VM/runner. Check Start Menu shortcut and docs. Linux local desktop install/launch/uninstall on test account. Verify binary on target distro; Linux build is not necessarily portable across older glibc versions.
- [ ] Seven circuits, both rendering modes, all four cameras; inspect near clipping, tunnel entrance/exit, shadows, HUD contrast and start grid. Try all six resolutions and F fullscreen/windowed; no crash or stuck keys.
- [ ] With 19 opponents at 1280×720, record actual displayed FPS for 60 s of racing in each renderer and both F9 levels. Suggested target 60 FPS; sustained below 30 FPS is a tuning issue, not an automatic failure on all hardware. If slow, compare 800×600 and fewer opponents. Check perceived input response and simulation timing.
- [ ] Keyboard and physical wheel/pedals, manual/auto gears, ERS, aero, assists, reset, pause/help, restart, DNF and finishes. Verify audio/mute and opponent panning.
- [ ] CLASSIC records persist; Practice, qualifying and GP transition; complete championship/resume; old six-round profile preserved. Test in a disposable profile, not on precious records.
- [ ] DRY/WET/CHANGEABLE strategy, pit entry, stopping at box, tyre selection/service/exit, wet grip, AI traffic and fuel. Test full grid on street circuits.
- [ ] F5 whole-session archive, U rolling export, Replay Library loading/seek, TV/F6, spectator, Ghost, Y telemetry, K CSV. Confirm profile unchanged by playback.
- [ ] F12 native screenshots for README/Manual and real playtest evidence. Verify all Markdown links and `tools/export_reference.py` output.
- [ ] No critical or high-priority unresolved defects. For defects found use RC2, repeat affected and full regression tests; stable tag only after sign-off.

## Reporting a defect

Record version, OS, Python/Pygame if source, graphics mode, resolution, camera, circuit, weather, AI count, reproduction steps, observed and expected behavior, FPS where applicable. Include native screenshot or console traceback. Back up `~/.wire_gp_profile.json` and avoid sharing personal filesystem data unnecessarily.

Native validation from `--smoke-test` uses dummy drivers and staged grid poses. It does not test human inputs, sound output, real window management or graphical performance. CI artifacts are not an automatic GitHub Release. See [TESTING.md](TESTING.md) and [UPGRADE.md](UPGRADE.md).
