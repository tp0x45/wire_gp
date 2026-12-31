# WIRE GP changelog

> RC9 public source candidate: independent display names, AI-assisted credits, MIT and distribution notices; simulation, saved profile keys and revisions unchanged from RC8. Historical names and evidence below refer to their original versions. See [README](README.md) and [PUBLIC_RELEASE](PUBLIC_RELEASE.md).

## v2.0.0-rc10 — Driving Feel & CPU Performance

- Moderate keyboard brake priority at saturated combined slip, bounded by the existing friction circle; analog input and automatic-only braking keep the prior law.
- Integrates accepted dev1, dev3 and dev4 changes. Physics revision 5 preserves revision 4 best laps separately.
- Source-only prerelease; manual workflow definitions retained.

## v2.0.0-rc10-dev4 — CPU rendering efficiency (development candidate)

- Reuse camera-space vertices within a single world frame; clear the cache on camera change or render exit.
- Prepare static scenery edge keys and banked track ribbon once; preserve culling, LOD, color and painter ordering.
- Retain dev3 physics revision 4, controls, audio, HUD and visual quality settings.

## v2.0.0-rc10-dev3 — Feedback cleanup (development candidate)

- Restore dev1 engine/audio mix exactly following playtest feedback.
- Compact central Chase speed/gear readout, reduced small-screen clutter, H for detailed telemetry, retained cockpit digits and F6 pace notes.
- Pause panel dimensions follow rendered text. No change to physics revision 4, controls or renderer geometry.

## v2.0.0-rc10-dev2 — Speed & Sensory Feedback (development candidate)

- Central Chase speed and gear display, larger cockpit digits, larger translucent pace notes (F6).
- Earlier progressive tire scrub and speed-dependent wind synthesis; no new dependencies.
- Physics revision 4 and RC10-dev1 controls unchanged. Dynamic FOV remains optional; renderer and track geometry unchanged.

## v2.0.0-rc10-dev1 — Driving Feel (development candidate)

- Faster keyboard turn-in and centering below 200 km/h; unchanged high-speed steering law and analog inputs.
- Faster digital pedal response; clear the released opposite pedal on explicit brake/gas transitions, retaining brake priority and low-speed power turn.
- Full HUD shows effective gas/brake and steering; clarify grip load.
- Physics revision 4 separates lap records from RC8/RC9 without discarding historical records. No change to engine, tyres, AI, circuit geometry, pit rules or renderer.

## v2.0.0-rc9 — Public Release Preparation

- Reorganised README, public notices, community policies and source audit.
- Independent visible circuit and renderer names; stable internal IDs and numerical models unchanged.
- Three current offline previews; historical images retained with provenance.
- Source-only prerelease; manual workflows retained, no automated triggers.


## v2.0.0-rc8 — Competitive AI & Circuit Design

- Ten AI skill choices (70–110%), legacy profile/championship migration, per-driver pace profile with grip-aware corner ceiling, backward braking pass, feed-forward control and improved straight ERS use. No extra AI engine power.
- Adaptive asphalt/gravel runoff and physical barrier OBBs on five open circuits; street walls preserved, all seven updated numeric distance boards and scenery. Adriatic props moved away, coastal/tunnel identity retained, pit openings excluded from new barriers.
- Progressive high-speed digital steering and advisory first-turn BRAKE NOW/distance. RC7 drivetrain, analog controls, A/Z, compact HUD, pit lane unchanged.
- Physics revision 3 archives RC7 bests; circuit-design revision 1 preserves older replay scenery via metadata. New TRACK_DESIGN, three SVGs, nine offline previews, source-derived reference and seven regression methods. Native acceptance pending; workflows manual only.

---
## v2.0.0-rc7 — Powertrain & Driving Dynamics

- Recalibrate all eight gear ratios and shared torque/power, launch, rev-limiter and aero resistance; fix stale post-shift RPM. Auto hysteresis and force-aware kickdown, shared by AI.
- Compute achievable dry unboosted pace and distinct Brake Assist ceiling, remove hard-coded 315 km/h straight note. Calibrate all eight gears reachable without ERS in X-mode; actual Adriatic 600 m numerical check.
- Add live Full HUD power readout, update shift lights and diagnostic labels, retain Compact HUD/A-Z controls and RC6 pit geometry.
- Physics revision 2 archives revision 1 bests under `revision-1`, keeps stats/settings/championships. Archive formats unchanged, metadata records physics revision.
- Fix flat-road calibration fixture for RC6 pit-aware integrator; add rolling straight/actual circuit validation and tests, PHYSICS.md and 3 new editable SVGs.
- Keep native packaging recipes, manual-dispatch-only workflow. Do not enable repository Actions. Native FPS, hardware and playtest pending.

---

## v2.0.0-rc6 — Pit Lane & Race Strategy

- Separate procedural left pit route on seven tracks for strategy modes; main circuit and CLASSIC preserved.
- Physical pit wall, moved street fence, cleared props, ten numbered garages/boxes, asphalt and limiter.
- Player box 10 with existing B/T request/tyre choice, optional brake assist, actual service and repair, contextual HUD; mini map branch.
- AI alternate route, reservations, waiting/release/rejoin checks and common timing; pit laps count, not best laps.
- Service crew markers, focused-car tool sound and TV close shot; archive `pit_revision` with legacy scene selection.
- Two editable source-based diagrams, new PIT_LANE document, actual offline views, exact geometry export, validation scripts and tests. Installer verification references updated; native gates pending.

---

## v2.0.0-rc5 — Driving Control, Pit Service & HUD

- Default A/Z manual shifting; Q alias and optional legacy WASD/QZ layout.
- Low-speed Power Turn with existing collision/lap checks; tyre slip and existing procedural audio.
- Optional player pit approach braking, precise bay outline, contextual entry/stop/service/tyre messages.
- Redesigned Compact/Full corner HUD, small Full radar, shorter spectator/replay overlays, drive-limit and dropped-time diagnostics.
- No change to normal force coefficients, AI or track/replay schema. Native SDL validation pending.

## v2.0.0-rc4 — Analog Driving & Controller Support

- Explicit multi-device axis/button mapping and guided calibration in Controller Setup; keyboard default, validated persistence, neutral arming and fail-closed analog fallback.
- Adjustable dead zones and steering response; reversed/asymmetric axes and shared opposite-direction pedals supported.
- English UI, input guide, two technical SVG diagrams, four offline previews, six new tests and native smoke panel coverage. No force feedback or verified physical hardware support claims.
- Physics, renderer, tracks, archives and record revisions unchanged.

## v2.0.0-rc3 — Driving Experience & Environmental Interaction

- Static spatial hash and SAT footprints from deterministic scenery; player contact, impact sound/particles, optional damage; solid Adriatic tunnel side walls. Remove invisible open-circuit runoff impact. No change to car force model or track layout.
- Richer trackside V6-style synthesis with half-order growl, additional harmonics, saturation and filtered exhaust noise; fix shift/overrun timers; keep 90 ms chunks.
- Optional adaptive graphics quality (Settings, default OFF), profile ceiling and hysteresis, live-only. Four existing profiles and render scale retained.
- Controlled acceleration/brake calibration tool, 6 new tests (111 passed, one SDL skip), 5 new staged screenshots and 8 original architecture SVG diagrams plus generated reference data. Native target verification pending.

---

## v2.0.0-rc2 — Performance, Spatial Audio & Replay

- Four persistent graphics profiles, early frustum cull, cached trigonometric transforms/wheel rings, shared camera-space car vertices, near-clip fast path, economical distant meshes, profile-aware scenery and shadows, 3D scaling with native HUD. Comma cycles quality, period toggles monitor. F10 exit unchanged.
- Rolling and archived replay procedural audio, TV camera-based spatial mix for live and replay, 90ms PCM buffering and phase continuity fixes. Pause/seek mute queue. Old recordings remain readable.
- Seven new tests (105 passed, 1 SDL skip), controlled RC1/RC2 performance benchmarks, native benchmark tool, five offline previews and expanded reconstruction docs. No physics or track revision changes, no new runtime dependencies. Native executable/target FPS and audio acceptance pending.



## v2.0.0-rc1 — Release Candidate

- Feature freeze; same track and physics revisions, all 16 liveries and controls.
- Strict profile JSON parsing and overflow recovery; failed settings save notice.
- Windowed display fallback and rollback to last working resolution; frame-time notification fix.
- Archive structural and range validation.
- 20-car native smoke gate over 56 configurations, staged native capture/report support, Windows installer compile/install/smoke/uninstall CI gate, checksums.
- 98 passed, one skipped; 14 numeric start workloads and two complete spectator races; native verification pending.
- Current stage previews, documentation and release checklist refreshed.

## v1.9.3 — Motorsport Identity & Final Polish

- Team Garage with rotating Solid/Wireframe model, 16 livery preview/confirm/cancel, X/Z preview and fictional partner names.
- Settings screen, persistent mute/FPS visibility, paginated controls guide in Home/Setup and paused driving.
- Close-car front flap, wing/floor and helmet stripe details, rotating rim wedges, dry-slip streaks; no physics change.
- Source-derived branding and aero illustrations; full documentation/reconstruction data and controls guide refreshed.
- Five additional regression tests; executable smoke test covers the new panels. Native builds remain unverified.

---

## v1.9.2 — Grid Identity & Broadcast

- Home/studio with vector logo and Replay Library. Six legacy + ten modern-inspired fictional liveries, three visual morph variants, geometric emblems and combined close-car depth sort.
- Archive playback for both gzip formats, separate scene and bounded validation; TV high/kerbside presets and heuristic director.
- Adriatic 130 m drive-through tunnel and clearance-tested coast props; no track/physics changes.
- Updated controls, reconstruction data, actual draw-call previews, tests and native build executable smoke gates. Native artifacts pending.

## 1.9.1 — Visual Polish & Usability

- Adaptive setup with real circuit map, length, aero zones and livery preview; About/Credits screen. Six player liveries, rear car numbers, extra Adriatic stone walls, high-contrast Solid HUD and compact player HUD.
- Three 16:9 resolutions in addition to existing 4:3 sizes; logical-surface fullscreen with fallback, optional dynamic Chase FOV. New F/H/I/O/F12/U keys; setup F4/F5 controls FOV/session recording while live F4/F5 retain their original behavior.
- Explicit PNG screenshot capture and compressed rolling replay export; opt-in streamed full-session pose archive (no in-game archive load yet). All files outside repository, no additional runtime dependencies.
- Portable reconstruction specification REBUILD.md, generated REFERENCE_DATA.md, refreshed README/MANUAL/ARCHITECTURE/CONTEXT and seven new staged screens. Native build workflow and optional Windows installer recipe. New regression tests; native SDL and compilation still pending.
- Track revision 2, physics revision 1; existing Classic records and season lengths remain valid.

## 1.9.0 — Adriatic GP & Race Presentation

- Added original Adriatic GP as seventh circuit, closed and resampled, with coastal scenery and an actual generated map. First six layouts and Classic physics unchanged.
- New seven-round seasons; existing six-round active/completed seasons retained.
- Trackside TV, automatic camera anchors, Tab target selection, standalone 20-AI Spectator GP with no personal points/records.
- Rolling 180-second interpolated replay, live state restoration, pause/seek, session best ghost, last/best lap telemetry and CSV export.
- Spray and kerb sparks, visual aggregate-damage wing deformation, three nearby Doppler sources and speed/weather noise.
- Added presentation regressions, seventh-circuit coverage, benchmark flag and offline images 24–30; documented limitations and Git overlay workflow.

## 1.8.0 — Grand Prix Weekend & Car Detail

- Optional Classic/Dry/Wet/Changeable modes, selectable soft/medium/hard/inter/wet compounds, fuel mass/consumption and tyre wear, wet grip and adapted brake/AI speed targets.
- Marked shared service strip, player pit request/next tyre (B/T), speed limiting, timed tyre/damage service, heuristic AI stops and bays. No refuelling or separate pit road.
- Shared close-range car detail meshes (diffuser, rear light, intake, Halo, mirrors, helmet and stripes), compound-coloured wheels, rain streaks and tinted palette. Strategy HUD and enlarged setup menu.
- Profile schema 1.8; preserve classic records and existing data, exclude strategy laps from persistent records. Track and classic physics revisions unchanged.
- Added weekend module, mesh module, 11 regressions, new illustrated previews, updated benchmark and smoke coverage; all prior files retained.

## 1.7.0 — Driving Physics & AI 2.0

- Shared reduced-order tire force circle, surface grip, signed bank gravity, aero/damage load, relaxed yaw and outward slip. Revised speed envelope, braking assist and pace notes.
- ERS uses bounded force and power, 4 MJ energy, braking recovery; actual power in kW and grip demand in all HUD cameras. Reverse-to-forward transition no longer discards negative speed.
- AI uses shared longitudinal force/energy primitives, closest-lead following, predictive lane clearance, four styles and pass commitment; spline pose remains.
- Separate physics record archive, preserving settings, career and championship. Track geometry unchanged; fixed six-round setup indicator and championship gap tower.
- Added physics/driver modules, 14 driving regressions, new illustrated manual and current draw-call previews; preserved all previous assets and controls.

## 1.6.0 — Track Environment & Visual Upgrade

- Added six distinct procedural scenery sets, including forests, grandstands, garage frontage, pavilions, Ferris wheel, towers, marina, street lamps and Vegas neon hotels. Placement is deterministic, clearance checked, and visual only.
- Added shared near/far meshes, lazy caching, approximate frustum/distance culling, camera-depth ordering and palette fog. F9 selects persistent Full/Reduced detail.
- Added circuit palettes, Vegas night sky and mirror colors, elevation-following shoulders, edge/grid/checkered markings, projected shadows and improved Chase framing.
- Corrected solid ideal line width orientation and moved raised fence/gantry rendering after tarmac. Rivals drawn far-to-near.
- Kept all existing physics, track geometry (revision 2), championship, records, controls and profile schema. Added six SDL-independent tests and expanded SDL smoke coverage. Updated documentation and optional offline previews.

## 1.5.0 — Core Stability & Race Integrity

### Fixed / changed
- Replaced malformed angle-sum/corrected tracks with six closed rounded layouts, uniformly resampled. New lengths and layout maps; aero zones derived from actual curvature. Existing fictional track identities, terrain and street-fence configuration retained.
- Segment projection with local continuity and global recovery; corrected distance-based braking lookahead and turn-sign placement; recompute player pose after collision.
- Persistent JSON now works; atomic same-directory replacement, previous-good backup, field validation, user-visible I/O errors, legacy records separated by track revision. Valid career/settings/championship retained.
- Forward timing line and ordered sectors, no grid/outlap credit or reverse-line exploit, no 70% first-lap position discontinuity. Off-track and reset invalidate records; severe excursions/jumps invalidate route.
- Checkered flag set by first car completing scheduled distance; lapped cars classified at next full lap. Finished cars stop participating in traffic; DNF cannot be revived in race/qualifying. Accelerated remaining field, watchdog for stalled AI, complete results pagination, six-round points awarded once.
- Qualification scoped to matching circuit/field/skill and consumed once. Two flying laps after outlap for all entrants.
- 120 Hz fixed simulation with 250 ms catch-up cap, one audio update per render frame. No renderer rewrite.
- True two-orientation SAT contact, approximate normal impulse, AI/AI contact pass.

### Added
- `wgpcore/` numerical modules; `tests/` regression and optional real SDL smoke test; Linux/Windows GitHub Actions.
- `ARCHITECTURE.md`, `ROADMAP.md`, `KNOWN_ISSUES.md`, `TESTING.md`, `UPGRADE.md`, actual circuit maps.

### Compatibility
- Retains `python wire_gp.py`, both render styles, all three cameras, controls, procedural audio, four session modes, asset paths, desktop installer, and MIT license.
- Legacy profile records are not comparable with revised track geometry; they remain in `legacy_records`. Older screenshots are labelled historical. See UPGRADE before reverting to v1.4j.

## 1.4j — Baseline
- Existing GP1 solid renderer, detailed cockpit and switchable wireframe mode; six circuits, championship, driving aids, wheel input and audio. Original archive retained separately by the maintainer.
