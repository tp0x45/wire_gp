# WIRE GP v2.0.0-rc9 architecture

> RC9 public source candidate: independent display names, AI-assisted credits, MIT and distribution notices; simulation, saved profile keys and revisions unchanged from RC8. Historical names and evidence below refer to their original versions. See [README](README.md) and [PUBLIC_RELEASE](PUBLIC_RELEASE.md).


## RC8 — Safety layout, competitive pace and steering

![Actual circuit plans](images/architecture/17_circuit_plans.svg)

`Track._build_circuit` still creates centerline, grade, banking and nominal/brake pace. New `wgpcore/circuit_design.py` caches immutable-in-use surface width tables, physical OBBs, exact world-space wall endpoints, prebuilt surface bands and LOW visual chord groups. `Track` constructs scenery and `StaticIndex` after this layout; `configure_pit` retains safety OBBs when adding the RC6 pit wall and filtered garage props. The safety layout excludes pit entry/exit/garage frontage and Adriatic tunnel. Street walls retain their original physical offset clamp. `FormulaCar.update` resolves legal road/kerb/pit first, then surface class (asphalt_runoff, gravel, generic runoff); existing combined-force and contact path remain. `_resolve_environment` consumes static footprints regardless of renderer or quality. `render_world` consumes the same cached bands and walls, with LOW grouping only visual. `AICar` holds its target array computed from `ai_profile`; interpolation plus bounded feed-forward braking and traffic/pit logic drive the shared force model. Digital steering gain and advisory braking warning are isolated helpers. Replays carry separate circuit-design revision; physics revision 3 archives RC7 bests without changing centerline. No new runtime dependencies.

![Adriatic physical surface cross-section](images/architecture/18_runoff_section.svg)

![AI target profiles](images/architecture/19_ai_pace.svg)

Normative algorithms, dimensions, exclusions and limitations: [TRACK_DESIGN](TRACK_DESIGN.md), [PHYSICS](PHYSICS.md), [REFERENCE_DATA](REFERENCE_DATA.md). Earlier sections explain historical versions; RC7 powertrain remains current but RC7 pace/steering/scenery descriptions are superseded.

---
## RC7 — Shared powertrain and reachable pace (normative)

`wgpcore/physics.py` owns revision 2 parameters, raw/clamped RPM, stateful `shift_gear`, nominal `automatic_gear`, effective torque, wheel-power limit, launch cap, rev taper, resistance and pace acceleration. `FormulaCar.update` and `AICar.update` use the same ratios, RPM after shift, .18 s automatic cooldown, shared launch cap, force and ERS constraints. Manual .15 s shift, reverse, steering and friction circle retained. Live Full HUD adds estimated realized ICE/ERS kW, hidden during playback because ICE power was not recorded. Shift lights match 12,500 RPM. No renderer geometry change. `Track` computes aero zones before a two-pass forward/backward reachable-pace envelope; the original braking ceiling remains separate for F3 and corner warnings. AI uses reachable pace and the same drivetrain but remains spline-constrained. Profile revision 2 migrates revision 1 records into `physics_records["revision-1"]`; track revision 2, pit revision 1 and replay formats retained. RC7 replay metadata includes physics revision. [PHYSICS.md](PHYSICS.md) is the complete current mathematical and calibration specification; older sections below are historical where they differ.

![Force curves and shift thresholds](images/architecture/14_powertrain.svg)

![Measured acceleration](images/architecture/15_acceleration.svg)

![Actual Adriatic straight and pace envelope](images/architecture/16_adriatic_pace.svg)

---

## RC6 — Alternative route, pit service and common timing

![RC6 separate pit lane design](images/architecture/12_pit_layout.svg)

`wgpcore/pitlane.py` defines a second paved ribbon by offsetting the original straight using a smoothstep transition, with one continuous static OBB wall and ten garage bays. Track.configure_pit builds meshes/props/index once in non-CLASSIC sessions; `Track.pit_contains` dispatches new or legacy surface rules. `FormulaCar.update` preserves the original force coefficients but recognises pit asphalt and limits power/speed. AI planning commits before the entry, uses separate fast/service lane targets and box reservations, then yields at rejoin; both SAT correction sites clamp AI to their current ribbon. `LapTracker` consumes the same main-track s-coordinate for both paths. Legal pit laps count but cannot be best laps. See [PIT_LANE.md](PIT_LANE.md) for exact equations, clearance, ownership and thresholds; [REFERENCE_DATA](REFERENCE_DATA.md) contains all per-circuit world vertices and collider data.

![RC6 pit state and timing](images/architecture/13_pit_state.svg)

The renderer adds cached surfaces/walls, service markers and signs before car rendering. Crew movement and tool chirps are driven by recorded service time; the TV anchor changes during service. Source archives carry optional `pit_revision` (0 legacy, 1 current); loading an older archive instantiates the legacy scene. Main course and classic record revisions remain unchanged. The following RC5 and older architecture sections describe earlier implementations, retained for historical reconstruction; the RC6 section and PIT_LANE take precedence for current pit behavior.

---

## RC5 — Recovery, pit approach and presentation

![Recovery and pit service control](images/architecture/11_recovery_pit.svg)

`wgpcore/driving_control.py` separates keyboard layout decoding and low-speed recovery. Default arrows/AZ (Q alias) avoids A steering/shift collision; `keyboard_wasd` opt-in restores old mapping. Existing normalized inputs and 120 Hz loop are retained. Power Turn branches after the terminal-crash and start gates; raw throttle and brake >=0.7, |steer|>=0.5, |speed|<=5/3.6 m/s, |lateral speed|<1.5 m/s. Fuel must remain available in strategy; active/requested pit strip excludes the manoeuvre. The forward creep target is 0.65 m/s, yaw target 1.85*steer rad/s, first-order gains 8 and 9 /s. Integrate heading, then x/z using sin/cos of heading and speed; suppress ERS, set first gear, blend RPM toward 11800 and slip toward 1. Normal collisions, timing and replay recording execute afterward. Invalidate timing during the manoeuvre. The ordinary force model and AI are not retuned. This approximation is a recovery aid, not a physical four-wheel donut solver.

`wgpcore/weekend.py` retains shared pit strip [25,235] m, lateral [4.7,8.0] m, player bay at 190 m, service radius ±4 m and stop threshold 0.8 m/s. `pit_target_speed(d) = min(80/3.6, sqrt(2*3.5*max(0,188.5-d)))`. Optional player assist applies only with armed request, forward gear/speed, inside strip, heading alignment cos(error)>0.8 and before bay end. When speed >= target-0.6, cut raw throttle/ERS and request max(manual brake, clamp((speed-target+0.8)/3,0.12,1)). No added throttle, steering, warp or AI change. Existing `tick_pit` holds the car, commits compound/wear/stops exactly once, repairs damage after completion, and invalidates the lap. Guidance states describe entry distance, wrong side, approach, stop, missed bay, service countdown and fitted tyre. Exact amber outline covers the service length; visual strip remains within the original racing surface.

HUD is a presentation-only measured-content panel layout, anchored in corners; Compact retains FPS and pit state, Full adds a cached small map, three standings and secondary telemetry. Replay and spectator overlays shrink. Diagnostic `drive_limit` reports brake assist, grip demand, pit limiter, pit assist, no fuel or Power Turn. The clock remains 120 Hz with the existing 250 ms catch-up cap; dropped excess wall time is shown in performance monitor, reset at new session. No new GPU dependency. Source parameter export includes the new policy constants. See [REBUILD](REBUILD.md) and [Testing](TESTING.md).

---

## RC4 — Unified calibrated input subsystem

![Unified input pipeline](images/architecture/09_input_pipeline.svg)

`wgpcore/input_devices.py` separates SDL enumeration (`ControllerManager`) from pure functions `steering`, `pedal`, `binding`, `sanitize`, `mapping_conflict` and `capture_axis`. The compatibility wrapper `WheelInputManager` injects `pygame.joystick`. Each binding is keyed by GUID, device name and enumeration slot, plus axis/button index. Separate devices can supply different actions. No background thread or new renderer work is introduced. The existing fixed-step loop reads the calibrated tuple `(steer, throttle, brake, aero, boost, gear_up, gear_down, camera)`. Keyboard activity overrides analog axes together; mapped and keyboard buttons retain their OR semantics. Existing driver physics is unchanged.

![Calibrated response](images/architecture/10_input_response.svg)

Pedal normalization: clamp `(raw-rest)/(full-rest)` to [0,1]; remove dead zone `d` with `max(0,(v-d)/(1-d))`. Steering uses separate measured left/right intervals about the center and applies signed `max(0,(abs(v)-d)/(1-d))**exponent` after clamping. The sign follows actual calibrated direction. Capture requires a largest axis change >=0.25; reject if a second change exceeds 80% of it. Steering requires opposite left/right movement. Same-axis gas/brake allowed only when neutral values differ by at most 0.10 and their directions oppose; steering cannot share either. Button duplicates are rejected. Required axes must be connected and valid; optional mapped buttons must also be available. Invalid mappings produce neutral analog values. Following rescan, config apply or sample failure, arm only at |steer| <=0.12 and both pedals <=0.05, with no mapped button held. Re-read the controls each physics step. Device identity is not a serial number; identical devices can swap enumeration slots. One persisted active mapping, not a preset manager.

The Home `controller` panel edits a deep-copied draft. Enter captures rest/left/right or rest/full from the selected device, or a single held button. Save validates and applies the draft to the manager and profile; Esc cancels without applying. A hotplug event resets capture and refreshes the device list. All UI is English. See [Input Devices](INPUT_DEVICES.md) and exact defaults in [REFERENCE_DATA](REFERENCE_DATA.md). The two new editable SVGs are generated by the same architecture-diagram script as RC3.

---

## RC3 — illustrated physical and rendering system specification

The diagrams below are original, editable SVGs generated by `python tools/architecture_diagrams.py`. They reproduce the explanatory concepts discussed during development; they are not screenshots or exact CAD drawings. They complement the numerical [REFERENCE_DATA](REFERENCE_DATA.md) and reconstruction algorithms in [REBUILD](REBUILD.md). Historical release sections below are retained, but current RC4 input section takes precedence over historical input descriptions.

### 1. Runtime and separation of concerns

![Runtime architecture](images/architecture/01_runtime.svg)

The main loop gathers input, advances the fixed-step simulation, renders and produces procedural audio. The simulation owns race state, car pose, contacts and lap timing; the visual renderer and adaptive quality policy do not change forces or timing. Profile saves are atomic, and replay playback substitutes interpolated poses only within a scoped view. `wgpcore/environment.py` is a new pure physical geometry module; `wgpcore/performance.py` adds a bounded live quality governor. The application remains Python/Pygame/NumPy with CPU drawing (no GPU backend).

### 2. Combined tyre forces and vehicle dynamics

![Combined tyre force envelope](images/architecture/02_force_budget.svg)

`FormulaCar.update` computes requested longitudinal acceleration from engine force, boost and braking, lateral demand from steering and yaw, then passes both to `physics.combined_forces`. Scale = min(1, limit/hypot(longitudinal,lateral)); the limit depends on speed, bank, surface, damage and strategy tyre factor. A request outside the envelope creates bounded slip and slower yaw response. Grade and drag modify longitudinal acceleration. Keyboard pedals are smoothed (throttle rise rate 3.6/s, release 5.5/s), so exit speed, steering, assist and ERS all affect the observed acceleration. This is a reduced-order acceleration budget, not a Pacejka or a validated full F1 tyre model.

### 3. Aero, engine and energy

![X and Z modes and energy model](images/architecture/03_aero_ers.svg)

`physics.drag` uses 1.24 (Z) or .86 (X) for the quadratic term; X multiplies the downforce term by .74. These are simulation coefficients, not physical drag coefficients measured in a wind tunnel. X mode requires eligible straight/low brake; brake assist may reduce throttle, apply braking and cancel X. `ERS_CAPACITY=4 MJ`, peak request 350 kW, limited by force 5500 N, speed and remaining energy. Regeneration uses actual braking tire force and capped power. No RC3 parameter change. The exact flap vertices, body variant geometry and team identity are in [CAR_DESIGN](CAR_DESIGN.md) and [BRANDING](BRANDING.md).

### 4. Static environmental interaction

![Environmental contact and broad phase](images/architecture/04_environment.svg)

Track now builds deterministic `scenery_props` once and shares them between the visual mesh cache and the static spatial index. 24 m XZ hash cells contain obstacle IDs; insertion expands radius by car half-diagonal. `Obstacle` stores kind, center X/Z, foundation Y, heading, half-width and half-length. The solid kinds and exact generated positions for all seven tracks are exported in REFERENCE_DATA. Trees/pines/cypresses use their rectangular trunk footprint (12% of canopy half-width/depth), lamps use .14 m half-width/depth, markers .65 of their half extents; villas, hotels, garage, stands, towers, pavilion, stone walls, lighthouse use conservative full footprint. Sea, marina, promenade, Ferris wheel, signs and legacy trackside decorative geometry remain non-solid. Tunnel side wall segments are separate OBBs following both visible side walls between 730–860 m, 5 m sampling, .16 m half-thickness and .04 m longitudinal extension; no roof/portal collider.

For player near the road edge (abs lateral offset >=7.3m), query candidate cell; reject height difference >4 m and bounding circles before four-axis SAT. Compute projected half extents of the 1.92×5.36 m car and static rectangle on both pairs of local axes; no contact if any interval does not overlap. Minimum positive penetration selects normal away from obstacle. Resolve up to three contacts by adding (penetration+.025) times normal, then reflect incoming normal velocity with restitution .15 and multiply velocity by .88, convert world velocity back to longitudinal/lateral components. Reproject track coordinates after correction. Any contact invalidates lap. For normal closing >3 m/s and expired impact cooldown (<=.04s), impact flash .25s, sound/particles, and optional damage `(closing−3)*2.1`, capped at 100%; terminal DNF at 100%. Damage OFF still resolves collision but adds no damage. Street fence clamp unchanged; the invisible open-road 14.5m impact is removed. AI remains spline constrained and does not receive static collisions. Discrete steps, approximate height filter, no continuous collision/rigid-body solver or full terrain. The physical index is independent of quality/F9; near solid props use shared mesh source. Existing track and powertrain revision kept because layouts/valid on-track driving unchanged; off-track interaction is deliberately changed.

### 5. Presentation, LOD and adaptive quality

![LOD and internal resolution](images/architecture/05_lod_scaling.svg)

RC2 CPU optimizations are retained: early sphere cull, trig and tire ring caches, reuse of camera-space vertices, economical LOD meshes. LOW/AUTO draws a 600×450 world into 800×600 with native HUD. `AdaptiveQuality` (optional, persisted OFF by default) observes admitted live frame durations, EMA coefficient .12. Below 38 FPS for >=1.5 s and dwell >=2 s, lower one quality level; above 54 FPS for >=5 s and dwell >=6 s, raise one, bounded by selected quality ceiling and LOW floor. Ignore invalid durations (>250ms or <=0), pause/finish and replay; reset governor on new session or manual quality change. Garage remains ULTRA. This is live-only, no guarantee of target FPS; manual scale choices override automatic scale. See [PERFORMANCE](PERFORMANCE.md) for complete policy.

### 6. Spatial audio

![TV listener and Doppler synthesis](images/architecture/06_spatial_audio.svg)

Actual camera coordinates determine up to three nearest sources within 85m, distance attenuation, Doppler, and stereo pan. RC3 uses richer external V6 wave: harmonic weights .46/.23/.22/.14/.08 at 1/.5/2/3/4 times firing fundamental, modulation `.78+.22*cos(phase)`, tanh drive 2.1, filtered shared exhaust noise .07, gain .29 before attenuation and pan. Per-ID phase wraps at 4π to preserve subharmonics. Onboard rival mix unchanged. Shift/overrun timers decrement after PCM generation rather than before (the 75 ms shift transient was previously lost with 90 ms blocks). Audio remains main-loop fed, not guaranteed glitch-free, no tunnel reverberation or recorded audio. Actual sound quality needs listener validation.

### 7. Fixed timestep, recording and replay

![Fixed-step simulation and pose samples](images/architecture/07_fixed_step_replay.svg)

Live simulation consumes fixed 1/120 s updates independently from presentation; long wall-time stalls are capped to 250 ms. Recorder samples at 10 Hz, retains 180 s rolling history, optionally writes complete JSONL.GZ session. Replay samples adjacent records and interpolates continuous fields, preserves live state in a context manager, updates renderer and audio using recorded poses; no physics, race results or profile writes. Existing archive formats remain readable. Timeline above idealizes sample times. See REBUILD for exact formats.

### 8. Physics calibration and current interpretation

![Actual controlled acceleration curves](images/architecture/08_acceleration.svg)

Run `python tools/calibrate_physics.py --output physics-calibration.json`. These data use the actual player integrator on an idealized flat infinite road, no opponents, 120 Hz, Classic, automatic gears and full keyboard throttle for 45 s. Aero zone and brake assist target are synthetic controls, not a real circuit. See raw `validation/rc3-physics-calibration.json`. Engine power and tire coefficients remain unchanged; measured peak speed without boost can be modest. Do not infer real-world 2026 car performance from the synthetic curves.

| Configuration | 0–100 s | 0–200 s | 0–260 s | 0–300 s | Peak km/h |
|---|---:|---:|---:|---:|---:|
| Z, no boost, F3 off | 4.067 | 9.075 | — | — | 235.29 |
| X, no boost, F3 off | 4.025 | 8.125 | 16.675 | — | 270.04 |
| X, boost held, F3 off | 2.575 | 4.533 | 6.350 | 8.517 | 336.22 |
| X, no boost, synthetic F3 target 260 km/h | 4.025 | 8.125 | 16.675 | — | 261.82 |

Brake-only from 300 km/h to <=1.26 km/h: 3.692 s and 140.70 m under the same idealized assumptions. Actual corner exit, grade, wetness, compound, braking envelope, traffic and boost duration alter these figures. We will use these baselines to assess future calibration rather than silently change the physics.

---

## RC2 rendering and audio delta (retained baseline; superseded where noted above)

`wgpcore/performance.py` owns bounded trigonometric/ring caches, quality thresholds, conservative camera-space sphere culling and camera-relative audio source selection. Before generating AI meshes, project a car center and reject spheres outside near/far/frustum planes; radius 4 m. Renderer only: never skip simulation or race timing. Reuse projected camera-space vertices for close Solid face sorting and drawing, fast path for unclipped polygons, cache wire wheel edges. Quality selects tire tessellation, rim detail, simplified 3D box meshes with body/wing/tire colors and camera-facing faces, and conservative shadow/scenery/track distances. The studio uses ULTRA. `render_world` wraps `_render_world_impl`: optional reusable SDL Surface at reduced size, restore screen/size in finally, scale to target and draw cockpit overlay natively. HUD stays native. Profile settings are presentation-only. Performance timer groups are recorded by renderer; no feedback into physics.

`_scene_audio` runs after render (camera position known), inside `replay_view` for replay. Live onboard uses player engine + three nearby rivals; TV (including Spectator and archived replay) suppresses onboard mix and selects three nearest sources relative to actual camera. Doppler uses negative projected source velocity, stereo uses camera right axis. Use 90 ms PCM blocks, queue one successor; mute/pause/seek flushes engine channel. The archive view shares audio hardware but is visually isolated. No replay physics, no original waveform. No worker thread; low-FPS underruns remain possible. See [Performance specification](PERFORMANCE.md) and [Rebuild](REBUILD.md).

---


## RC1 reliability and verification delta

Simulation and track data, 120 Hz fixed step, collisions, rendering geometry, AI, weather, race classification and replay schemas remain unchanged from 1.9.3. No revision bump. `read_json` rejects nonfinite JSON floats/constants; profile loader catches numerical overflow/recursion and attempts the backup; settings save reports failures. Archive parser checks pose pair shape, finite bounded numbers, boolean start/lights types, discrete gear/index values and tyre strategy ranges. Renderer `_apply_display` tries requested mode, same resolution windowed, then previous working resolution windowed; if SDL cannot create any surface it still raises. Presentation notification timing follows frame time rather than the physics substep.

```mermaid
flowchart LR
 Source --> Unit[Numeric and renderer tests]
 Unit --> Freeze[Native PyInstaller]
 Freeze --> SDL[Dummy SDL smoke: 7 x 2 x 4]
 SDL --> Report[JSON and PNG evidence]
 SDL --> Win[Windows installer]
 Win --> Install[Install / smoke / uninstall]
 Install --> Artifacts[Checksummed artifacts]
 SDL --> Artifacts
```

`executable_smoke_test(capture_dir=None)` uses a temporary profile, draws Home/Settings/Garage/Controls and full 20-car grids in 56 world configurations. `--capture-dir` emits PNGs and `smoke-report.json` including release, status, count, Pygame/SDL versions and duration or traceback. This is staged SDL verification, not a human playtest. `tools/benchmark_rc.py` measures 14 numerical start workloads and instrumented draw-call timing, not actual FPS. [Release checklist](RELEASE_CHECKLIST.md) defines acceptance.

---

## v1.9.3 presentation delta

`wgpcore/garage.py` contains ordered `SETTINGS`, `HELP_PAGES`, `SPONSORS`, `sponsor_for()`, `aero_flap()` and `close_detail_faces()`. It is SDL-independent. `WireGPGame` remains UI controller and renderer. No change to the numerical core modules.

```mermaid
flowchart TD
 Home --> Setup[Race Weekend]
 Home --> Garage[Team Garage]
 Home --> Settings
 Home --> Controls
 Home --> Library[Replay Library]
 Home --> About
 Setup --> Session
 Session --> LiveHelp[Paused Controls]
 Library --> Archive[Isolated playback]
 Garage -->|Enter commits livery| Profile
 Settings -->|Immediate preference save| Profile
 Garage --> Renderer[Shared car rendering]
 Session --> Renderer
 Archive --> Renderer
```

Event priority: archive first, About, home panel, Home, presentation global keys, Setup or live context. Home panels are mutually exclusive via `home_panel` (None/garage/settings/controls). F1 from Setup opens Controls without switching Home. Live controls use pause_mode=2; the fixed clock resets while paused. Arrows change help pages rather than issuing commands. Render path never advances live simulation for these panels.

Settings are indexed by the ordered data table; resolution and renderer wrap; booleans toggle. Applying resolution/fullscreen calls `_apply_display`; save settings immediately. Profile defaults add validated booleans `muted=False`, `show_fps=True`. Fullscreen remains volatile. Garage previews livery without writing it until Enter; while panel open other preference saves retain `garage_saved`. Esc restores prior selection. V is a global renderer change, not part of the livery transaction. Orbit uses frame time, angle `(angle+0.42*dt) mod 2π`, radius 8.6 m, height 3.7 m. Both line and solid projections honor studio offset. No changes to track or car state are required.

Close Solid cars add front flap geometry at both X/Z positions; Wireframe rivals render its outline. Five rim wedge polygons use phase `dist_along/0.34`, sampled only inside 40 m, visual approximation; no wheel angular state or archive schema change. Close detail faces (<75 m) are appended to existing shared mesh and sorted with Solid faces. Four dry-slip streaks for live player when speed >=20 m/s, slip >0.35, wetness <0.22; deterministic visual time. Not persistent skid marks. Profile physics revision 1 and track revision 2 retained.

![Aero comparison](images/54_v193_aero_guide.png)

See [REBUILD](REBUILD.md), [REFERENCE_DATA](REFERENCE_DATA.md) and [CAR_DESIGN](CAR_DESIGN.md) for numeric and geometric reconstruction details.

---

## v1.9.2 architecture additions

```mermaid
flowchart TD
    HOME[Home / studio preview] --> SETUP[Weekend setup]
    HOME --> LIB[Replay Library]
    SETUP --> SIM[120 Hz simulation]
    SIM --> REC[10 Hz recorder]
    REC --> DISK[JSON.GZ / JSONL.GZ]
    DISK --> VAL[Bounded validation and pose interpolation]
    LIB --> VAL
    VAL --> VIEW[Isolated visual scene]
    SIM --> LIVE[Live scene]
    VIEW --> RENDER[Shared two renderers]
    LIVE --> RENDER
    ID[identity.py / shape and branding] --> RENDER
    TUN[tunnel.py / static arch mesh] --> RENDER
    DIR[director.py / focus and camera] --> RENDER
```

- `identity.py`: stable historical tags map to ten fictional name/primary/accent/shape tuples. `presentation.LIVERIES` appends these to the first six preserved indices. `shape_point` changes nose width, sidepod shoulder, engine cover and wing span in local coordinates only; wheel transforms and collision envelope remain unmodified. `brand_faces` and `emblem_edges` supply geometric marks, no licensed artwork. Solid cars within 75 m queue body, wheel and detail polygons, then painter-sort by mean camera-space depth before clipping. Far cars retain cheaper path. Wireframe uses the same body morph but unmodified wheel transforms; dark vector colors are lifted toward a peak of 180 (58% of peak difference added per channel) for legibility. This is not a Z-buffer.
- `director.py`: three fixed-track shot presets defined by spacing/lookahead/lateral offset/height/side; nearest score combines proximity, pit service, impact and speed. On each four-second interval update focus and shot; `Tab` or `]` disables automatic direction. Camera within Adriatic tunnel uses an interior anchor. Director state is visual only. F6 is context-scoped to Spectator and TV replay.
- `tunnel.py`: 730–860 m covered interval, cross-section at 5 m increments follows sampled track position, normal and height. Half-width = road width/2 + 2.5 m; outer vertical wall to 5.4 m and roof to 7 m; open portals. Lighting strips every 15 m. Near clipping and approximate depth ordering draw the mesh before cars; camera-inside test darkens scene and suppresses rain streaks. No collision, no grip or track revision change. `scenery.py` adds clearance-tested promenade, lighthouse and seawater props.
- `archive.py`: validate recognized gzip JSON/JSONL format, circuit, roster, monotonic timestamp, numeric finite pose fields and tyre values. 256 MiB decoded cap and 18,001-frame cap. `Playback` stores ordered timestamps and uses binary search with shortest-angle interpolation. The UI shallow-copies controller configuration but constructs a separate Track, FormulaCar, AICar roster and replay state. Only visual draw calls run, with `replay_view` restoration; never call `start_session`, simulation update or profile save on the clone. Restore player livery from metadata or fallback VECTOR. Older archived paint/geometry cannot be faithfully reproduced. No historical standings, audio or physics re-simulation.
- Home state is separate from Weekend Setup and archive selection. Global display keys route through the real controller, not the archive clone. CLI `--version` prints release; `--smoke-test` creates isolated temp profile, SDL dummy video/audio, home and all four camera/two renderer draws on Adriatic and exits; build workflow invokes frozen binary after PyInstaller then computes SHA-256.

![Current home and archive rendering](images/45_v192_montage.png)

Track revision 2, physics revision 1; profile schema label 1.9.2; original championship tags and six legacy livery indices are unchanged. Historical architecture below is superseded by these additions.

---

## Historical baseline and previous-release details

## Current v1.9.1 design contract

This document is the architecture overview; [REBUILD.md](REBUILD.md) is the implementation specification and [REFERENCE_DATA.md](REFERENCE_DATA.md) the portable exact data set generated from source. Read all three with [MANUAL.md](MANUAL.md) to reconstruct the game from an empty repository. For behavioral fidelity use the regression tests and reference code; no promise of pixel-identical reconstruction from prose alone.

```mermaid
flowchart TD
    Input[Keyboard / wheel / menu] --> Loop[WireGPGame.run]
    Loop --> Clock[FixedClock 120 Hz]
    Clock --> Step[_simulate_step]
    Geometry[Track / periodic geometry] --> Step
    Step --> Player[FormulaCar / physics]
    Step --> AI[AICar / driver tactics]
    Player --> Contact[SAT contacts]
    AI --> Contact
    Contact --> Timing[LapTracker / classification]
    Timing --> Profile[ProfileSaveManager / atomic JSON]
    Step --> Recorder[Recorder / LapLog]
    Recorder --> Archive[Optional gzip archive / CSV]
    Loop --> Render[render_world / HUD / cameras]
    Geometry --> Render
    Scenery[Scenery / meshes] --> Render
    Recorder --> Replay[Read-only replay_view]
    Replay --> Render
    Loop --> Audio[EngineAudio / 44.1 kHz PCM]
```

`wgpcore/presentation.py` owns six player liveries, six logical resolutions, focal length, circuit map fitting and vector number geometry; no SDL or physical effects. `WireGPGame._presentation_key` dispatches global F/F11/F12/H and context-specific I/O/F4/F5/F9 (setup) and U (session). Profile stores these choices under settings; schema 1.9.1, unchanged track_revision=2 and physics_revision=1. Fullscreen is transient; SDL SCALED+FULLSCREEN uses the selected logical surface with windowed fallback. `f=.96*height` retains old vertical framing at 4:3 and expands horizontal FOV at 16:9. Optional Chase widening factor 1-.08*min(1,abs(v)/95); projection, clipping, horizon and solid/line primitives share it. A fixed rear number plate is cosmetic and drawn only within 55 m behind the car. No collision geometry change. Adriatic stone walls reuse clearance-tested scenery props.

`Recorder` keeps 1801 frames at 10 Hz in RAM. New `start_archive` streams session JSONL into gzip (no full session retained in memory); `close_archive` finalizes at finish, restart, menu or normal exit. `export` writes a rolling JSON/gzip snapshot via temp file + replace. Both formats serialize dataclasses explicitly, converting NumPy scalar values. Session archive is opt-in and can consume disk; interrupted gzip may be incomplete. No archive reader or playback UI. Screenshot F12 uses `pygame.image.save` on the current framebuffer. See REBUILD §8 for formats. `tools/preview_polish.py` generates the staged images below from actual draw calls via Pillow.

![Current v1.9.1 menu and rendering outputs (offline)](images/37_v191_polish_montage.png)

Sections on prior versions below describe the historical evolution. Current behavior above takes precedence for presentation and archives.

## Modules and boundaries

`wire_gp.py` remains the executable and holds the existing renderers, input, audio, HUD, car physics, profile business rules and race/session orchestration. New `wgpcore/` modules are importable without SDL:

| Module | Responsibility |
|---|---|
| `geometry.py` | Fictional metre-coordinate control polygons, tangent quadratic corner rounding, arc-length resampling, segment projection, curvature-gated aero intervals |
| `racing.py` | `LapTracker`, `LapEvent`, `classify`, `FixedClock` |
| `collision.py` | 2D rectangle SAT contact normal and penetration |
| `persistence.py` | JSON read, atomic write and previous-good backup |
| `physics.py` | Shared tire budget, drag, transmission, ERS energy and curvature speed targets |
| `driver.py` | Signed circular traffic gaps, predictive lane clearance and tactical states |
| `scenery.py` | Deterministic, circuit-specific static props, footprint checks, cached mesh LOD inputs and atmosphere palettes |

The main loop polls input and runs `FixedClock.consume(raw_dt)` fixed 1/120 s steps, calling `_simulate_step` for each. At most 250 ms wall time is admitted per frame; long stalls drop excess time deliberately. Rendering and procedural audio update once per display frame. Camera smoothing runs at physics rate; render interpolation is deferred. After the player finishes or retires, remaining AI time is accelerated (up to eight times requested simulation steps, with 48-step/frame bound).

## Geometry

`Track` samples the rounded closed curve every ~5 m and builds tangents, normals, cumulative arc length, signed curvature, elevation, slope, banking, ideal line, braking targets and scenery. Start/finish is collinear with adjoining segments and the final 227 m grid is straight. Projection uses nearest segment within a local window and global recovery when far away. Aero zones require low curvature and margins before turns. Course maps are synthetic designs, not FIA circuit replicas. Track lengths are horizontal centerline distances.

## Visual environment (v1.6.0)

`build_scenery(track)` uses a private seeded RNG and tests conservative bounding circles against all circuit segments and previously accepted props. Historically geometry was display-only; RC3 shares solid footprints as specified above. `Track._visual_scene` starts empty and caches both world-space mesh LODs lazily on the first render. Each frame filters props by distance and approximate camera frustum; faces are camera-depth sorted. Full: ~360 m, fine meshes within 125 m; Reduced: ~190 m, coarse meshes, small props omitted beyond 90 m. Wireframe deduplicates mesh edges. GP1 Solid uses clipped flat-shaded polygons with distant palette blending.

Rendering passes: sky/ground and horizon; shoulder strips then sorted road, markings and kerbs; scenery; raised fence/gantry and signs; road-projected shadows; sorted AI, player, debris and cockpit overlay/HUD. This is approximate painter sorting within passes, not a global Z-buffer. Track geometry, physical boundaries and gameplay RNG remain unchanged. Chase camera uses 8.5 m offset, 2.45 m height and pitch `-car.pitch + 0.10` in camera coordinates. Halo/Cockpit retain previous poses. F9 changes `settings.scenery_detail` without bumping track revision or save schema.

## v1.9.0 presentation and Adriatic geometry

`wgpcore/replay.py` provides bounded 10 Hz `Recorder`, interpolated `Frame` pose sampling, `replay_view` context manager and `LapLog`. Replay substitutes only visual fields and restores live poses, strategy references, camera and weather in a `finally` block. No timing, standings, profile writes or physics occur during playback. Recorder is a 180 s rolling RAM buffer; v1.9.1 adds disk exports as described above. LapLog captures valid flying laps only, max 30 min per trace, stores current/latest/best, supports time-indexed ghost and CSV. `WireGPGame` uses existing 120 Hz timebase for sampling and freezes accumulator in replay/telemetry. Ghost is renderer-only.

Spectator GP allocates all 20 grid slots to AI, leaves an inactive hidden player proxy for legacy API compatibility, excludes it from traffic and classification, and skips personal record/career updates. Uses the same checkered flag logic and a field watchdog. TV camera uses fixed anchors spaced 100 m along the loop, aiming at the selected car; renders a wider span in both directions. Automatic target in Spectator is the leading active AI, with manual Tab override. Replay uses recorded poses rather than live ranking.

Adriatic is appended to the catalog and `LAYOUTS`; track revision 2 remains because the first six geometry arrays are unchanged. The new PALETTES entry, villa/cypress meshes, marina props and stylized waterfront were originally decorative; RC3 gives specified solid props physical footprints. New seasons use seven rounds; profile migration preserves six-round season boundaries. `car_detail.damaged_point` modifies wing vertices visually only; no new damage state. Audio uses three nearest rivals (separate phase per ID) plus speed/weather noise; existing audio synthesis remains real-time. Actual SDL/audio output requires local testing.

![Adriatic generated layout](images/29_v190_adriatic_map.png)
![Presentation pipeline outputs (offline)](images/30_v190_presentation_montage.png)

## v1.8.0 weekend model and detail rendering

`wgpcore/weekend.py` holds the deterministic wetness function, compound lookup, wet/dry grip interpolation, bounded wear and fuel consumption, and `Strategy` state. `FormulaCar` and `AICar` apply compound/wear grip multiplier and extra fuel mass in the common force calculations; speed targets scale with sqrt(grip multiplier). Classic mode bypasses strategy. Session time drives weather at 120 Hz. No new runtime libraries.

Pit strip occupies the existing right side of the straight, longitudinal s=25–235 m, lateral 4.7–8 m, player box s=190 m. No additional road topology; geometry/projection/timing are unchanged. AI bays are 75+22*k metres (k=0..4). A requested car must be in the strip, within ±4 m of its box and below 0.8 m/s for service; service takes 2.5 s plus 0.045 s per damage percentage point, with a one-shot latch. Player service immobilizes the car, invalidates the timed lap but leaves checkpoints intact. AI pit planning is heuristic and uses target speed and lane plus same-lane traffic checks. Fuel is not replenished in a race.

`wgpcore/car_detail.py` supplies local-space low-poly detail faces (rear diffuser/light, intake, accents, mirrors, Halo and helmet). Close cars use depth-sorted details in both render styles; the GP1 sidewalls have coloured rings and wire wheels use compound colours. Rain uses deterministic screen-space streaks and palette tint. No new physical collision shape.

![Weekend render and HUD overview](images/22_v180_weekend_montage.png)


## Driving model (v1.7.0)

The fixed-step player model uses a reduced-order combined-force envelope, not a dynamic two-axle tire model. All quantities in `wgpcore/physics.py` use SI units. Tire acceleration budget is `mu*(g*cos(bank) + 0.003*v²*aero_factor*damage_factor)`, with `mu=1.65` asphalt, `1.32` kerb, `0.70` runoff. The gravity component along lateral +X is `-g*sin(bank)`. Requested longitudinal/lateral accelerations are projected onto a friction circle; excess demand gives a relaxed yaw response and bounded outward slip, with additional sliding-grip penalty when TC/ABS is disabled. This is not a Pacejka or suspension model. F3 and AI use the same backward braking envelope (11.5 m/s² design deceleration) with signed bank-adjusted curvature targets. Pace notes use the apex envelope value.

ERS: energy capacity 4 MJ; requested boost force `min(5500 N, 350000 W / v, E/(v*dt))` for v > 5 m/s. Applied boost is scaled by realized tire force; `E_next = clip(E - F_boost*v*dt + 0.75*min(200000 W, F_brake*v)*dt, 0, 4 MJ)`. Regeneration is limited to actual braking tire force; player gear/boost logic remains separate from aero assist. HUD `GRIP REQ` is demand / available budget, capped at 300% for display, not a measured tire coefficient; ERS kW is delivered power. Existing 120 Hz clock unchanged.

AI: `traffic_plan` returns LINE, FOLLOW, HOLD or PASS, using circular signed gaps, nearest lead, speed-dependent headway, candidate-lane clearance ahead/behind and up to 1.5 s pass commitment. Four styles alter headway; aggressive drivers also deploy boost on suitable straights. Lateral tracking is limited to 3.6 m/s and AI shares longitudinal drive, drag, grip and energy primitives, but remains spline constrained. It does not yet share the player's yaw/slip state or damage model. Observation tuples are sampled on each AI update, so sequential update order can still bias dense traffic. No RL or external model dependency.

![Current driving and menu previews](images/17_v170_driving_montage.png)

Offline draw-call captures with staged poses, not SDL or measured performance. See TESTING for reproduction.

## Timing / classification

Grid position begins negative; first forward line crossing arms timing. Practice and qualifying start on an outlap. Quarter checkpoints must be crossed in order. Reverse movement does not count, jumps above the per-step plausibility limit invalidate the route, and severe lateral excursions invalidate route completion. Lesser excursions beyond track half-width + 0.75 m invalidate the timed lap; reset invalidates the lap record. A full traversed but invalid-time lap still contributes race distance. Crossing timestamps are linearly interpolated within a physics step.

The first racer completing the scheduled distance sets the checkered flag. Other active racers finish on their next completed lap; classify finishers by laps completed then finish timestamp, active cars by progress, DNF last. Qualifying instead ranks best valid times and completes after two route-complete flying laps. Terminal player DNF cannot rejoin outside Practice. A watchdog prevents indefinitely stalled AI after the player is inactive. Leaving before results abandons the current session. Results show all entrants in pages. Championship points persist once on final classification.

## Collision model

SAT evaluates four candidate axes; a normal and minimum translation resolve overlapping rectangles. Player/AI and AI/AI impulses are approximate, constrained to the AI spline; AI shares longitudinal force primitives but not the player lateral pose or damage model. One bounded AI pair pass per step. No swept collision detection, solver iterations or full rigid body dynamics yet.

## Profile

`~/.wire_gp_profile.json`: schema `version: 1.7`, `track_revision: 2`, `physics_revision: 1`, `physics_records`, `records`, `legacy_records`, `stats`, `settings`, `championship`. Older records are migrated once into `legacy_records` because geometry changed. Same-layout pre-v1.7 times migrate once into `physics_records["v1.5-v1.6"]`; valid active championship data remains. Incompatible championship structures are stored as `legacy_championship`. Writes replace the target atomically and save a previous parseable version as `.bak`. Exceptions are logged and exposed in the UI. No user data is included in release ZIP.

## Next boundaries

Separate `Track`, `FormulaCar`, `AICar`, renderer, audio and `RaceDirector` from application shell incrementally. Preserve public launcher and UI controls; use headless regression tests before larger visual/physics changes.
