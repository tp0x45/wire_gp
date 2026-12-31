# WIRE GP RC8 — Circuit Design and Competitive AI

> RC9 public source candidate: independent display names, AI-assisted credits, MIT and distribution notices; simulation, saved profile keys and revisions unchanged from RC8. Historical names and evidence below refer to their original versions. See [README](README.md) and [PUBLIC_RELEASE](PUBLIC_RELEASE.md).


This is the normative RC8 addendum. The original fictional circuits remain intact: centerline arrays, widths, lengths, banking, elevation, aero zones and start/finish coordinates are unchanged. No claim of FIA homologation, exact real-world circuit replication or guaranteed safety is made. [ARCHITECTURE](ARCHITECTURE.md) explains system integration; [PHYSICS](PHYSICS.md) defines the force model; [PIT_LANE](PIT_LANE.md) specifies the separate pit route.

## 1. Circuit identities and profile parameters

| Circuit | Character | Nominal asphalt apron beyond kerb (m) | Gravel (m) | Nominal wall offset from center (m) |
|---|---|---:|---:|---:|
| Veloce | European high-speed permanent circuit | 3.5 | 7 | 23 |
| Ardennes | Forest and hills, trees beyond barriers | 3 | 6 | 22 |
| Pacifica | Technical circuit with distant pavilion and wheel | 5 | 6 | 24 |
| Monte Harbor | Protected street circuit, marina and hotels | 0 | 0 | 9.8 |
| Highlands | Open hills and grandstands | 4 | 7 | 24 |
| Las Vegas | Night street race, urban lighting | 0 | 0 | 9.8 |
| Adriatic | Coastal permanent race circuit, tunnel and sea | 6 | 8 | 27 |

![All seven circuit layouts](images/architecture/17_circuit_plans.svg)

The two street circuits retain the existing physical center-offset street constraint (9.1 m normally, left limit widened at pit openings) and rendered walls at roughly 9.8 m. Their barriers are not newly generated OBBs. There is no fictional gravel bed in the narrow streets. All seven receive distance boards and scenery/infrastructure changes. The five permanent/coastal circuits receive new physically indexed static barriers and adaptive asphalt/gravel strips.

## 2. Geometry and clearance algorithm

`wgpcore/circuit_design.py` owns `SafetyLayout`, generated once per fixed circuit id and cached for subsequent sessions. `Track` builds the main spline before the safety envelope, and `build_scenery` then places props. The road half width is 8.25 m and the kerb classification ends at 9.35 m. Each node and side has asphalt and gravel outer offsets. Candidate wall offset starts at the profile value; inside a curve reduce it to at most max(11.8, 0.78/|curvature|). Try five candidates between that limit and 11.8 m. Use minimum Euclidean distance to every actual centerline segment, not merely the local node. Accept a candidate if clearance ≥11.3 m. Constrain adjacent offset differences to 3 m in two smoothing passes. Construct a wall chord only if five evenly spaced chord samples have clearance ≥11.1 m. Skip invalid or degenerate chords. This may leave gaps in tight geometry; do not invent a continuous wall through a road.

World vertex for node i and offset l: `(p.x + n.x*l*cos(bank), elevation + l*sin(bank) + up, p.z + n.z*l*cos(bank))`. Exact wall endpoint pairs are retained. Each physical barrier is a 0.17 m half-width OBB with longitudinal half length equal to half chord length + 0.035 m. StaticIndex uses the existing 24 m spatial cells and SAT car contact. Player contacts retain damage toggle, invalidation, response and audio. AI is spline constrained, not a fully dynamic vehicle with independent barrier contact.

At valid nodes asphalt outer offset is min(9.35 + profile apron, wall offset − 0.5); gravel outer offset is min(asphalt outer + profile gravel, wall offset − 0.5). Bounds never fall below 9.35 m. Ground beyond the gravel uses generic runoff. All left-side new wall candidates from signed s = −235 to +260 m are excluded to leave RC6 pit entry, wall, exit and garages unobstructed, even in CLASSIC. Adriatic tunnel candidates are excluded from s = 715–875 m on both sides; existing tunnel walls remain. Pit asphalt overrides normal off-track classification. The old right-side shared pit strip is used only by legacy replays. Original timing and sector rules still apply; running off the legal track invalidates best-lap timing even on asphalt runoff.

![Source-backed Adriatic cross-section](images/architecture/18_runoff_section.svg)

### Surface forces

| Surface | mu | Additional linear resistance (N per m/s) |
|---|---:|---:|
| Main asphalt / pit road | 1.65 | 0 |
| Kerb | 1.32 | 0 |
| Asphalt runoff | 1.32 | 5 |
| Gravel | 0.52 | 72 |
| Generic runoff | 0.70 | 32 |

No change to engine torque, drag Z/X on main asphalt, combined tyre-force equation or brake-force ceiling. This is a simplified terrain model, not granular tyre/soil simulation. Off-track surface is selected by the nearest spline node and signed lateral offset. Rendered bands share the same bounds; transitions are approximately one 5 m node apart.

## 3. Environment and rendering

Deterministic prop placement retains the original circuit seeds. For non-street tracks, non-infrastructure props are relocated outside a clearance of 25 m plus footprint radius; Adriatic uses 29 m plus radius. Adriatic villas, stonewalls and promenades are pushed farther (candidate offset at least 52 m plus radius). Legacy roadside marker props are suppressed on open circuits in favour of numeric braking boards. Grid grandstands move outward on permanent tracks; additional distant grandstands are attempted per circuit. Existing scene collision and pairwise footprint checks still apply, so some candidate objects are rejected. Adriatic keeps the tunnel, lighthouse, sea, villas and marina in the surrounding landscape; sea ribbon starts farther from the track on the isolated waterfront straight. Monte Harbor and Vegas retain street identity.

Solid renderer paints cached asphalt and gravel ribbons before the road and draws raised barrier faces. Wireframe uses outlines and rails. Wall height 1.05 m; optional visual catch-fence rail/post height 2.3 m. No mesh or geometry is created during normal rendering. LOW groups up to three nearly collinear wall chords for visual drawing only (0.18 m horizontal and 0.15 m vertical deviation limits); physical OBBs always remain exact. Visual distance culling is 145 m LOW, 270 m otherwise. Existing painter renderer has no depth buffer; distant scenery can overlap visually at some angles. There is no physical catch-fence mesh, detailed barrier deformation or terrain grading. Brake boards 200/150/100/50 indicate approximate distance to the start of a detected significant bend; positions sampled at the corresponding signed distance, glyphs rendered up to 135 m. They are not guaranteed optimal braking points. The old bar-shaped boards remain in circuit-design revision 0 archives.

![Actual offline RC8 circuit views](images/101_rc8_montage.png)

## 4. Competitive AI: common powertrain, different target policy

Ten difficulty selections: NOVICE 70%, ROOKIE 78%, SPORT 85%, CLUB 88%, EXPERT 92%, PRO 96%, ELITE 100%, ACE 103%, MASTER 106%, LEGEND 110%. Stable old selections migrate by index `(1,3,5,7)`; the saved championship follows the same mapping. Per-driver random skill variation remains ±2.5%. The percentage is not a literal lap-time multiplier or an engine-power multiplier.

Compute a second boosted braking envelope at track construction: 97.2 m/s for curvature <0.0025, otherwise `corner_speed(-k, bank)*1.08`; two backward passes at 11.5 m/s². Straight weight is `clamp((min(ai_limit,97.2)-55)/30,0,1)*clamp(1-abs(k)/0.0045,0,1)`. `ai_target` blends the nominal speed by `ratio=skill+(1-skill)*0.78*straight_weight+0.10*straight_weight`, bounded by a similarly blended boosted envelope, with skill clamped to 0.65–1.10. A driver-specific precomputed pace profile applies an additional raw corner ceiling (1.025 times existing conservative corner speed) and two backward passes at 8 m/s². Interpolate each step along its current node span. Apply wet/wear grip factor via its square root and stun multiplier 0.65. Feed-forward braking is the negative part of profile slope times speed, applied only to unobstructed LINE state. Longitudinal demand is `clamp(3.2*(target-v)+feedforward,-19,18)`; PIT retains the old 2.0 gain and existing service logic. Traffic planning may further lower target. Same torque, wheel power, launch limit, drag, friction circle and ERS store as player. No teleport, no engine-power bonus for high skill.

ERS on qualifying active-aero straights when target error >2 m/s, LINE/PASS, not pit, store above 10% reserve at skill≥96% or 24% at lower skill. Same force/power/energy limit; braking regens using existing model. Use boost only when needed to reach target. This addresses low top speeds at CLUB while making high-skill corner pace bounded by tyre demand rather than unrestricted multiplication. Low skill still loses time mainly through corner pace, not an artificial engine limiter. It remains a spline-constrained approximation: no independent AI steering physics, full AI static damage or proof of feasibility in all traffic/weather.

![Source-generated target curves for Adriatic](images/architecture/19_ai_pace.svg)

## 5. Measured isolated laps

| Circuit | 70% lap (s) | 88% lap (s) | 100% lap (s) | 110% lap (s) | RC7→RC8 88% peak (km/h) |
|---|---:|---:|---:|---:|---:|
| VELOCE | 57.67 | 48.30 | 44.24 | 43.19 | 264.72 → 311.00 |
| ARDENNES | 71.20 | 59.06 | 53.70 | 52.35 | 257.17 → 297.08 |
| PACIFICA | 83.34 | 68.74 | 62.31 | 60.50 | 253.36 → 291.24 |
| HARBOR | 85.28 | 70.23 | 63.90 | 62.10 | 248.91 → 284.30 |
| HIGHLANDS | 83.35 | 68.70 | 62.48 | 60.65 | 258.04 → 298.32 |
| VEGAS | 104.39 | 86.86 | 79.80 | 77.33 | 260.24 → 300.46 |
| ADRIATIC | 85.98 | 71.58 | 65.17 | 63.41 | 266.44 → 312.38 |

All 28 RC8 cases use 120 Hz, one warm-up and one measured lap with a single BALANCED AI and exact skill, CLASSIC, no traffic. Maximum observed lateral demand/grip ratio is 0.966; not a proof for arbitrary wet/traffic scenarios. At Adriatic 88%, peak speed is 312.38 km/h versus 266.44 in RC7; lap time is 71.58 versus 71.72 s. Earlier braking offsets some straight-line gain. At 100% the AI reaches 321.41 km/h and 65.18 s; at 110%, 327.72 and 63.41 s. These are numerical AI laps, not a comparison with a measured human lap. All seven tracks show monotonically shorter laps at the four tested skills. Reproduce using `python tools/validate_ai.py --output /tmp/rc8-ai.json`. [Raw RC8](validation/rc8-ai-laps.json), [RC7 baseline](validation/rc7-ai-baseline.json).

## 6. Player control and warnings

Digital steering accumulation gain is `(2.1+1.5*abs(steer_pos))*(1-0.38*clamp((abs(v)-30)/55,0,1))`. At low speed it is unchanged; at high speed it builds steering more gradually, while full-lock geometry, tyre forces, braking and analog response stay unchanged. Existing 5.2/s return-to-center remains. Pace notes look ahead `clamp(3.5*abs(v),160,320)` m, focus on first substantial turn, include distance and `BRAKE NOW` when medium/sharp turn speed is exceeded by >2 m/s and remaining distance is within `(v²-target²)/18 + 0.35*v`. This is a display-only cue, not an intervention; F3 OFF still means no automatic braking. Grip and braking are not strengthened to compensate for a late braking point.

## 7. Compatibility and reproduction

RC8 retains the RC7 powertrain, eight ratios, A/Z, analog calibration, 120 Hz integration and RC6 separate pit geometry. Physics revision 3 separates RC7 bests; centerline track revision 2 and pit revision 1 are unchanged. Circuit-design revision 1 selects the new scenery, surfaces and barriers; absent metadata selects legacy scenery for old replays. Old physics revision 2 records migrate once to `physics_records["revision-2"]`; settings, career, championship and prior archived records preserved. New replays add `circuit_revision: 1`. Legacy playback uses revision 0; native builds and real FPS remain unverified. Generate illustrations with `python tools/circuit_diagrams.py`, `python tools/preview_rc8.py` (optional Pillow), and exact reference arrays with `python tools/export_reference.py`. Source-of-truth files: `wgpcore/circuit_design.py`, `wgpcore/scenery.py`, `wgpcore/physics.py`, `wire_gp.py`, `wgpcore/environment.py`, `wgpcore/pitlane.py`.
