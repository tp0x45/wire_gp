# WIRE GP — Illustrated development history

> RC9 public source candidate: independent display names, AI-assisted credits, MIT and distribution notices; simulation, saved profile keys and revisions unchanged from RC8. Historical names and evidence below refer to their original versions. See [README](README.md) and [PUBLIC_RELEASE](PUBLIC_RELEASE.md).


## RC8 — Competitive AI & Circuit Design

![All seven circuit identities in RC8](images/101_rc8_montage.png)

Post-RC7 playtest led to ten AI levels, better straight pace and energy use, bounded corner targets, progressive digital steering and safety scenery on all tracks. Adriatic becomes a protected coastal GP environment; the existing circuit centerline, elevations and pit route are preserved. [TRACK_DESIGN](TRACK_DESIGN.md) records design and numerical benchmark details.

---
## RC7 — Powertrain & Driving Dynamics

![Measured RC7 Adriatic straight endpoints](images/92_rc7_montage.png)

User playtest on Adriatic identified a G4/255 km/h bottleneck. Revision 2 recalibrated ratios, automatic shift hysteresis/kickdown, effective torque and power, aero resistance, launch and rev taper, and reachable pace. [PHYSICS](PHYSICS.md) documents exact formulas and controlled results; the three new SVG figures are generated from source and validation data. RC6 pit geometry preserved and regressions repeated. Old Classic records remain archived separately.

---

## RC6 — Pit Lane & Race Strategy

![RC6 entry to completed tyre change and exit](images/89_rc6_montage.png)

RC6 moves strategy service from RC5's shared right-side strip into a separate left-hand road with timing, physical wall and shared AI boxes. [PIT_LANE.md](PIT_LANE.md) explains the architecture. Views are actual offline draw calls and test-driver poses, not native SDL screenshots.

---

## RC5 — Driving Control, Pit Service & HUD

![Compact, Full, pit workflow and Power Turn](images/81_rc5_montage.png)

Default A/Z, optional legacy keyboard mapping, moving low-speed recovery, optional pit braking assistance and compact corner instrumentation. The service screenshots show actual simulated state; offline previews are not native SDL screenshots.

---

## RC4 — Analog Driving & Controller Support

![Home and Controller Setup](images/74_rc4_montage.png)

The new explicit mapping/calibration system supersedes the original wheel heuristic. Offline preview uses simulated wheel/pedals. [Input guide](INPUT_DEVICES.md) and [technical architecture](ARCHITECTURE.md) include original vector diagrams.

---

## RC3 — driving experience and architecture diagrams

![RC3 full-grid settings and rendering](images/70_rc3_montage.png)

RC3 follows local RC2 feedback (peak ~50 FPS on Intel desktop). Environmental collisions, richer TV audio, optional adaptive quality and controlled physics calibration. Eight original technical diagrams now explain the architecture rather than merely show the game. See [Architecture](ARCHITECTURE.md).

---

## RC2 — performance and spatial audio

![RC2 performance profiles](images/65_rc2_montage.png)

RC2 addresses observed low FPS on Intel UHD630/i5-10400 and silent replay. Four quality profiles and 3D scale retain full-grid simulation; camera-relative procedural replay audio returns. Older plates below are historical.

---


The following plates represent the evolution from original prototype to v2.0.0-rc1. Older images are retained for context and do not describe current controls. v1.6+ previews were rendered offline, not native playtests.

| Version | Milestone | Image |
|---|---|---|
| 1.4j | Original vector/solid racing | ![Original](images/05_las_vegas_street_fences.png) |
| 1.6.0 | Circuit environments | ![Scenery](images/09_scenery_v160_preview.png) |
| 1.7.0 | Physics/AI | ![Driving](images/17_v170_driving_montage.png) |
| 1.8.0 | Strategy and weather | ![Weekend](images/22_v180_weekend_montage.png) |
| 1.9.0 | Adriatic, replay, telemetry | ![Presentation](images/30_v190_presentation_montage.png) |
| 1.9.1 | Usability and reconstruction docs | ![Polish](images/37_v191_polish_montage.png) |
| 1.9.2 | Team identity, tunnel and broadcast | ![Broadcast](images/45_v192_montage.png) |
| 1.9.3 | Garage, Settings and Controls | ![Garage](images/55_v193_montage.png) |
| 2.0.0-rc1 | Feature freeze and validation gates | ![RC1](images/60_rc1_montage.png) |

v1.5.0 repaired race integrity, track closure, saves and fixed-step timing. See [Changelog](CHANGELOG.md) for full changes and [Roadmap](ROADMAP.md) for release gates.
