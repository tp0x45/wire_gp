# WIRE GP roadmap

> RC9 public source candidate: independent display names, AI-assisted credits, MIT and distribution notices; simulation, saved profile keys and revisions unchanged from RC8. Historical names and evidence below refer to their original versions. See [README](README.md) and [PUBLIC_RELEASE](PUBLIC_RELEASE.md).


| Version | Focus | Status |
|---|---|---|
| 1.4j | Original baseline | Archived |
| 1.5.0 | Core stability, closed tracks, timing, SAT, save and tests | Implemented; local graphical playtest pending |
| 1.6.0 | Track/visual upgrade: procedural scenery, shadows, palettes, improved rendering order, circuit identity | Implemented; local graphical playtest pending |
| 1.7.0 | Driving physics and AI: combined tire budget, ERS energy model, shared longitudinal primitives, tactics | Implemented; local handling validation pending |
| 1.8.0 | Grand Prix weekend: marked pit strip, service, tire/fuel strategy, weather, car detail | Implemented; local graphical playtest pending |
| 1.9.0 | Adriatic GP, replay, ghost, telemetry, TV, spectator, audio and visual effects | Implemented; local graphical playtest pending |
| 1.9.1 | Visual polish, usability, archive exports, reconstruction docs, build recipes | Implemented; native playtest/build pending |
| 1.9.2 | Grid identity, Home, archive library, broadcast, tunnel, native smoke gates | Implemented; native playtest/build pending |
| 1.9.3 | Motorsport identity, Garage, Settings, Controls, documentation and visual polish | Implemented; native acceptance pending |
| 2.0.0-rc1 | Feature freeze, reliability regressions, numeric profiling, native verification gates | Source candidate prepared; native/playtest pending |
| 2.0.0-rc2 | CPU performance profiles, scale, profiler, spatial replay audio | Implemented; target FPS/audio validation pending |
| 2.0.0-rc3 | Environmental contact, richer TV audio, adaptive quality, calibration, illustrated architecture | Source candidate prepared; local acceptance pending |
| 2.0.0-rc4 | Calibrated multi-device analog driving and documentation | Source candidate; physical device acceptance pending |
| 2.0.0-rc5 | A/Z, low-speed recovery, pit workflow and HUD | Source candidate; local acceptance pending |
| 2.0.0-rc6 | Separate pit lane, AI strategy, replay compatibility, design diagrams | Source candidate; native acceptance pending |
| 2.0.0-rc7 | Shared powertrain revision 2, eight gears, reachable pace and calibration | Source candidate; interactive handling and native acceptance pending |
| 2.0.0-rc8 | Competitive AI, circuit safety profiles, braking cues and steering | Source candidate; native handling, FPS and competitive balance pending |
| 2.0.0-rc9 | First public release | Published source-only prerelease |
| 2.0.0-rc10 | Driving feel and CPU performance | Source-only prerelease; bounded digital corner braking |
| 2.0.0-rc10-dev4 | CPU rendering efficiency | Development candidate; static and frame-local visual caches |
| 2.0.0-rc10-dev3 | Feedback cleanup | Development candidate; audio rollback and small-screen HUD |
| 2.0.0-rc10-dev2 | Speed & sensory feedback | Local development candidate; HUD and audio |
| 2.0.0-rc10-dev1 | Driving feel | Local development candidate; keyboard response and HUD |
| 2.0.0 | Stable modular retro racing simulator, packaged Linux/Windows releases | Planned |

Before 2.0.0 (release gate): RC8 interactive high-speed handling and braking/AI balance, calibrated gear progression; playtest all seven tracks in both render modes and four cameras, tune handling/traffic, verify replay and telemetry, profile restore and real wheel/audio behavior, verify build artifacts.

Deferred to post-2.0: optional hardware-accelerated OpenGL renderer, controller rumble and true force feedback after hardware tests. Deferred: full Z-buffer/terrain rendering, graphical track editor, physical tunnel walls/terrain, richer historical broadcast data and detailed detachable-wheel crew animation and sporting penalties. The six existing layouts and their revision are unchanged in v1.9.0; Adriatic is appended.

Deferred from 1.7.0: full dynamic bicycle/four-wheel model, individual slip ratios and temperatures, fully autonomous world-space AI, symmetric AI damage and realism presets.

See [Release checklist](RELEASE_CHECKLIST.md) for mandatory gates before stable release.

## Post-2.0 sequence (proposed, not implemented)

| Version | Focus |
|---|---|
| 2.1 | Optional OpenGL backend, CPU fallback, audio optimisation |
| 2.2 | Calibrated tyre/vehicle dynamics, component damage and verified Force Feedback |
| 2.3 | Richer pit crew, race rules, penalties and safety car |
| 2.4 | More circuits, editor and custom liveries |
| 2.5 | Optional LAN multiplayer |

Keep the low-spec CPU renderer and English illustrated reconstruction documentation throughout.
