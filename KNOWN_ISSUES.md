# Known issues / validation limitations — v2.0.0-rc9

> RC9 public source candidate: independent display names, AI-assisted credits, MIT and distribution notices; simulation, saved profile keys and revisions unchanged from RC8. Historical names and evidence below refer to their original versions. See [README](README.md) and [PUBLIC_RELEASE](PUBLIC_RELEASE.md).


## RC8 current limitations

- Isolated AI benchmarks are deterministic numerical laps, not proof of competitive balance with humans or arbitrary traffic. Spline AI still lacks world-space steering and symmetric static impacts. Higher levels converge in some tight turns because the physical corner cap is shared; wet grip and tactical effects need playtest.
- Safety barriers are approximate geometry, not continuous everywhere: clearance failures and deliberate pit/tunnel gaps are retained. Street barriers retain the previous lateral clamp. Catch fences are visual; no crash-energy/real barrier compliance or homologation simulation. Painter ordering may overlap distant objects; surface transitions follow discrete nodes.
- Brake boards mark detected bend onset, not optimal braking points; BRAKE NOW is an approximate display-only cue. No new braking power or artificial grip to compensate for late inputs. Digital high-speed feel requires human acceptance.
- Old RC7 bests archived under revision-2; not shown in current bests. Native SDL/audio, real FPS, wheel/gamepad and Linux/Windows packaging remain unverified. Earlier RC7/RC6 issue sections are historical.

---
## RC7 current limitations

- The engine is a reduced-order calibrated effective torque/power model, not an actual engine map or a clutch/gearbox transient simulation. Boosted synthetic 0–300 (6.858 s) is faster than the initial 9–12 s target; 12.633 s without boost is slightly slower. High-speed handling, braking points, tyre wear and AI balance need interactive testing before stable release.
- Nominal reachable pace assumes a dry, undamaged, unboosted reference car; it is not a safe-speed guarantee. F3 has a separate braking ceiling (max 88 m/s). Real lap speeds depend on driving, weather, wear, fuel and grade.
- Revision 1 records are archived in profile JSON, not shown in active best-lap HUD; back up before downgrade. Archive playback is visual, not resimulation.
- Full live HUD has estimated ICE/ERS power, not a complete drivetrain telemetry recorder. Older replay ICE power is deliberately not displayed.
- Native SDL, controller hardware, true FPS/audio, Linux and Windows executable/installer verification remain open. Existing pit wall/AI merge simplifications and no sporting penalties remain. Older issue sections describe the historical releases, not necessarily RC7.

---

## RC6 current limitations

Separate pit lane is now implemented in strategy modes; CLASSIC remains original. AI route/queue/merge heuristics are not proven deadlock-free under arbitrary traffic; player steers, waits and merges manually. Crew are animated low-poly markers, not detached wheels or skeletal models. No pit speed penalty, sporting rules, automatic player pit steering, or refuelling. Pit wall is physical for player; AI uses a constrained spline and car SAT, not general static contacts. Tool sound is a cached focused-car chirp, not spatially mixed. Painter ordering can show a car in front of a barrier incorrectly. Native SDL, real FPS/audio and executable gates are pending. Earlier shared-strip limitations below are historical.

---

## RC5 limitations

The pit strip is still on the racing surface; there is no dedicated lane, pit crew animation, separate AI path or pit speed penalty. Assist brakes but does not steer or apply throttle; a late entry, wrong heading, traffic or poor braking can miss the bay. Power Turn is a low-speed recovery approximation and does not model a realistic differential or tyre burnout; visual slip streaks and existing tyre audio are used. Normal handling coefficients remain unchanged. SDL FPS/audio, physical controllers and binary builds are unverified here. Compact HUD intentionally omits radar and large telemetry; H selects Full. The fixed clock discards frame time beyond 250 ms, explicitly displayed in monitor.

---

## RC4 limitations (current)

- Actual SDL joystick enumeration and hardware calibration have not been verified with physical devices; all new tests use injected fake devices. Identical GUID/name devices can change enumeration slot on reconnect. Only one active multi-device mapping, no preset library. Digital-only triggers, hats, controller menu navigation, force feedback/rumble and clutch/H-pattern not implemented.
- Keyboard default on migration; users must explicitly calibrate and enable analog mode. Check neutral, travel and buttons after replugging. Real FPS/audio, native smoke and Windows/Linux distribution remain pending. All RC3 limitations still apply.

---

## RC3 limitations (current)

- Environment: player-only static OBBs, discrete 120 Hz contact, approximate height filter and conservative building foundations; not mesh-exact. Tree trunks, not canopy. Water/marina/promenade/Ferris wheel/signs and separate legacy visual props remain non-solid; tunnel walls solid, roof non-solid. No continuous collision detection or full terrain. Rare deep overlaps/corner contacts may require recovery. Street fence clamp retained.
- The previous open-road invisible 14.5 m barrier is removed. Off-track behavior changes, not valid-lap powertrain. AI remains spline constrained. Existing replay format unchanged, crash sounds are not recorded/reconstructed as events.
- Adaptive quality is optional live-only and capped by selected quality; no guarantee of stable FPS, no GPU backend. RC2 peak ~50 FPS local on reference PC, RC3 target hardware measurements pending.
- External synth richer but still approximate, no dedicated audio thread, no tunnel reverb or exact gear/impact audio for all archive sources; low-FPS audio underruns remain possible. Native SDL and installer gates pending.
- Earlier statements about entirely decorative props, invisible runoff barrier, adaptive quality deferred, or silent replay are historical and superseded.

---

## RC2 current limitations

- Native Pygame and PyInstaller unavailable; new scale path tested with a mock Surface and included in native smoke, but actual SDL scale/FPS, playback audio, binaries and installer still require target validation. Headless benchmark gains do not guarantee FPS on i5-10400 or weaker systems.
- LOW intentionally reduces distant car geometry, shadows, scenery and road draw range; visible LOD transitions and nearest-neighbor pixelation possible. ULTRA remains costly. GPU rendering, adaptive frame-budget quality and NumPy batch projection are deferred; no external runtime dependencies added.
- Replay now reconstructs audio; older files may lack some telemetry. No original sound track, complete crash/kerb replay SFX, commentary or tunnel reverberation. 90ms main-loop PCM chunks reduce gaps but do not eliminate underruns at very low FPS. Audio latency may increase; no independent audio worker.
- Local replay and native verification pending. Historical RC1 and older limitations below are retained for context; silent replay statements are superseded.

---


## RC1 release blockers and limitations

- Native Pygame/SDL and PyInstaller were unavailable; real SDL smoke, actual desktop FPS, audio, fullscreen, wheel input and native executable/installer verification are **pending**, not passed. CI includes staged capture/report gates and Windows installer verification; no workflow has run in preparation environment.
- Numeric benchmark measures 20 AI cars for two simulated seconds, not complete race performance or rendering FPS. DrawRecorder adds validation overhead and does not rasterize. Two full three-lap spectator races completed, but not human handling or all weather scenarios.
- Current screenshots are staged offline renders. Use F12 for interactive native captures and `--capture-dir` for staged native SDL captures. A display backend failing every mode still cannot be recovered by the fallback. Profile recovery cannot restore data when both copies are unusable; manual backup is recommended.
- No new physics, track, AI or visual features in RC1. All v1.9.3 limitations still apply. Installer test script must be run only on clean/disposable Windows environments; it installs/uninstalls using the production AppId.

---

## Current release limits

- Pygame/SDL and PyInstaller unavailable here; native executables, audio, real FPS, fullscreen and wheel input not verified. Existing CI gate must pass; installer remains a separate local test.
- Four visual chassis morphs remain subtle rather than fully independent mesh designs. Partner names are shown in Garage, not text decals on car surfaces. Helmet stripe shares team accent, not independently selectable helmets.
- Active Aero is an immediate two-state mesh switch, not continuously interpolated motion. Spoke rotation is distance-based and may jump at lap wrap; not actual wheel dynamics. Dry-slip streaks are transient, no persistent skid marks. No new audio ambience/reverb, automatic LOD or camera smoothing; earlier tunnel, spectator and effects behavior retained.
- All new screens use offline draw-call previews, not native screenshots. No actual playtest yet. v2.0 release candidate should fix locally observed problems and verify platform build artifacts.

---

## Current release limits (supersede historical notes)

- Native SDL/Pygame, PyInstaller and Windows executable/installer are not available in this environment. CI build/smoke steps are configured but not executed here. Real FPS, sound, display, physical wheel, installer and interactive input require external/local verification.
- Team identities are original, contemporary-inspired palettes and three subtle visual body morphs; not exact 2026 replicas or manufacturer models, no real sponsor logos. Stable historical timing tags remain. Same physics and wheel/collision envelope. Painter sorting is approximate, especially at close intersecting geometry.
- Adriatic tunnel is drive-through visual geometry with open portals and lighting, camera-local shelter effect. No barrier collisions, separate tunnel grip, physical terrain/sea or reverb; physics and track revision unchanged. Coastal water patches are decorative; no exact coastline.
- Archive library reads both existing formats, caps decoded bytes to 256 MiB and frames to 18,001, parses into memory, may pause during large loads. Invalid/truncated recordings may be rejected. Full sessions longer than cap can still be exported/analysed offline. Approximate archive audio (RC2), no event timeline, historical standings, resume or exact old liveries; rolling history still 180 seconds. No user profile writes by archive renderer; global display preference changes are normal profile operations.
- Director is a heuristic with 4-second focus changes; no semantic overtaking detection, cinematic spline motion or exact recorded collision history. F6 auto director is available in Spectator or TV replay; normal driving F6 remains pace notes.

---

## Historical baseline and previous-release details

- No real Pygame dependency was available in the release preparation environment; GUI, physical wheel, sound output, measured FPS and PyInstaller binaries have not been locally verified. The optional SDL dummy-video smoke test and CI are supplied but CI has not run in this environment.
- Reconstructed layouts retain fictional themes, not exact shapes of prior tracks; braking/AI difficulty and banking require human playtesting. Old screenshots illustrate visual style only; v1.6.0–v1.9.1 images use an offline adapter, not real SDL.
- Simulation is fixed-step, but there is no rendering interpolation. Deliberate catch-up cap drops wall time beyond 250 ms; sustained overload can slow simulation. Accelerated field completion is bounded and actual speedup depends on machine performance.
- Discrete SAT contact and one AI pair pass can still allow tunneling or residual overlaps at high speeds/dense traffic. AI stays spline constrained, no symmetric damage or full rigid-body physics.
- Route checks use projection, quarter checkpoints and continuity, not a full track boundary polygon or FIA penalty model. Small off-track excursions invalidate records; severe excursions invalidate lap completion. Garage frontage is decorative. The operational service strip shares the main straight; a separate pit branch and pit crew are deferred. R reset is retained in Classic and strategy Practice, not strategy races/qualifying.
- Simplified race rules: no safety car, time penalties, blue flags or FIA percentage-based classification. Unfinished AI is marked DNF by a generous watchdog if the field stalls; user can leave/restart before final classification but the round then does not count. Finished cars are hidden from active traffic.
- Profile backup is one previous parseable version, not a full journal; concurrent game instances are unsupported. Manually back up profile before version upgrades/downgrades.
- Full dynamic bicycle/four-wheel tire dynamics, load transfer, temperature and detailed wear calibration, symmetric AI physics/damage, unified depth renderer and multi-source audio remain future work. The v1.7.0 shared force budget and signed banking are reduced-order and have not been calibrated against real car telemetry. ERS is game-inspired rather than a complete FIA implementation. AI traffic is heuristic, uses sequential observations and may still block or overlap in dense traffic.
- Existing single-file renderer and gameplay classes are intentionally retained. Only the first core modularization is complete.

- New procedural props have no physical collision geometry; off-track vehicles may pass through them. A simple terrain skirt follows the road; no full terrain mesh, tunnel occlusion, dynamic lighting or Z-buffer. Painter ordering can still produce overlap artifacts at crests and tight curves.
- F9 reduces scenic draw workload but real FPS is unmeasured. v1.7.0 driving previews include the HUD but omit real SDL antialiasing; staged poses are not playtest captures. Environment-only previews omit HUD. Chase camera framing has changed intentionally and requires driving feedback. No new track or visual track editor in this release.

- Strategy mode uses a simplified grip/wear/fuel model and deterministic weather, not FIA tyre allocation, wet racing line, hydroplaning or penalties. AI service has no full queue/reservation system; congestion is possible. No mandatory pit stop or race refuelling; no separate strategy record table yet. Wet physics/AI and human pit entry need local playtesting. Additional car details are still approximate painter-sorted meshes, not new collision shapes.

## v1.9.0 limits

- Interactive replay retains only the most recent 180 s at 10 Hz; v1.9.1 can archive full session poses, but no disk playback UI, sound, debris replay or historical standings. Pose interpolation is not a physics resimulation. Ghost and lap traces are session-local; invalid laps do not replace valid logs. CSV is explicit, not automatic.
- TV cameras use heuristic fixed anchors and limited painter sorting; target/occlusion and camera cuts need interactive review. Spectator auto target is leading active car, not an event-based TV director. Spectator uses existing AI heuristics; no career stats/points.
- Adriatic GP is a fictional layout; stylized coastal scenery/water is decorative. No real geographic terrain, tunnels, water collisions or physically separate pit lane. Wing deformation is based on aggregate player damage, not separate component damage. No skidmark persistence.
- Three-rival audio mixing and speed/weather noise are numerically tested, not auditioned in this environment. Actual SDL FPS, audio, wheel and native Linux/Windows builds remain unverified.


## v1.9.1 limits

- Native SDL fullscreen/scaling and real screenshot capture are not verified in this environment. High resolutions may reduce FPS; choose F11/F9 or compact HUD. Offline images are staged captures from real draw functions, not native SDL.
- Six liveries share the same basic physical and visual chassis geometry; number plates and colours are cosmetic. Adriatic stone walls are decorative; tunnels and real coastal terrain remain deferred.
- Whole-session archive is opt-in, unbounded on disk until end of session; abnormal termination may leave truncated gzip. In-game playback is limited to the 180-second RAM buffer; archive import and approximate replay audio added subsequently, no saved-race resume or complete event history. U exports only the retained interval. Recording may add I/O workload.
- CI build recipe and Inno Setup source supplied but not executed here. No compiled artifacts bundled. Documented reconstruction targets functional equivalence; exact mesh pixels/audio or binary recreation require source and test data.
