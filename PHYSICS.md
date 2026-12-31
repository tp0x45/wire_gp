# WIRE GP RC8 — Powertrain and Driving Dynamics

**RC10 / revision 5:** moderate brake priority for explicit forward keyboard braking at saturated combined demand, within the existing friction circle. See [DRIVING_FEEL](DRIVING_FEEL.md). Other force laws and analog inputs are unchanged.

**RC10-dev1 / revision 4:** revised keyboard input filtering only. Engine, grip, drag, maximum steering angle and AI remain revision 3. See [DRIVING_FEEL](DRIVING_FEEL.md) for the current control law; previous best laps are archived under `revision-3`.

> RC9 public source candidate: independent display names, AI-assisted credits, MIT and distribution notices; simulation, saved profile keys and revisions unchanged from RC8. Historical names and evidence below refer to their original versions. See [README](README.md) and [PUBLIC_RELEASE](PUBLIC_RELEASE.md).


## RC8 physics revision 3 — surfaces, input and AI only

The RC7 drivetrain tables, engine torque, eight gear ratios, 540 kW wheel-power limit, 350 kW ERS, main-asphalt drag and base friction model below remain current. Revision 3 changes off-track surface coefficients (asphalt runoff mu 1.32/+5v resistance, gravel mu 0.52/+72v, generic runoff mu 0.70/+32v), digital steering accumulation at high speed and AI target/braking/energy policy. The old RC7 calibration results remain valid for the tested on-track straight because engine and analog integrator are unchanged; RC8 repeats actual Adriatic 600 m test. Do not infer full vehicle realism. See [TRACK_DESIGN](TRACK_DESIGN.md) for exact surface selection, geometry, AI force policy, brake advisory and measured 28 isolated laps. Archive physics revision 2 bests in `physics_records["revision-2"]`. Track revision 2, pit revision 1, circuit-design revision 1. The RC7 specification below is historical where it conflicts.

---
**RC7 historical calibration: physics revision 2; track revision 2; separate pit geometry revision 1.** This is an original reduced-order racing simulator, not a certified F1 vehicle model or wind-tunnel fit. Source of truth: `wgpcore/physics.py`, `FormulaCar.update`, `AICar.update`, `Track._compute_ideal_racing_line`, and generated [REFERENCE_DATA](REFERENCE_DATA.md). All force equations use SI units; HUD converts m/s to km/h by ×3.6. RC6 and earlier physical calibration is historical. Graphics and controls do not define the numerical model.

## 1. Problem and design choices

RC6 used a force curve proportional to gear ratio plus an additive constant, and automatic upshift at 13,400 displayed RPM including a throttle-dependent 750 RPM offset. Full-throttle G4→G5 was near 273 km/h, above the model's unboosted terminal speed (235 km/h in Z, 270 in X). RC7 replaces the force curve, ratios, shift policy and resistance coefficients together. It preserves the friction-circle method, tyre coefficients, mass, track geometry, steering integrator, weather, finite ERS store, contacts, pit service and 120 Hz step. New times are not comparable to revision 1 records. This is a design calibration motivated by playtest, not an experimentally identified real power unit.

## 2. Parameters and gear mapping

| Parameter | Value |
|---|---:|
| Base mass | 768 kg + strategy fuel when enabled |
| Wheel radius | 0.335 m |
| Wheelbase | 3.35 m |
| Final drive | 3.15 |
| Ratios G1–G8 | 4.65 / 3.48 / 2.82 / 2.35 / 2.04 / 1.82 / 1.70 / 1.56 |
| Reverse ratio | 3.20 (separate reverse force model) |
| Idle / rev ceiling | 4,200 / 14,000 RPM |
| Auto upshift / downshift | 12,500 / 8,800 RPM |
| Auto / manual shift cooldown | 0.18 / 0.15 s |
| Effective peak crank torque parameter | 465 N·m |
| ICE wheel power ceiling | 540 kW |
| Drivetrain efficiency | 0.94 |
| Launch force cap at v ≤25 m/s | 8,500 N |
| ERS storage / power / force | 4 MJ / 350 kW / 5,500 N |
| Regeneration | ≤200 kW mechanical ×0.75 |
| Quadratic resistance Z / X | 0.85 / 0.67 N/(m/s)² |

### RPM and automatic selection

```
omega_w = abs(v)/0.335
rpm_raw = omega_w * ratio[g] * 3.15 * 60/(2*pi)
rpm = clamp(rpm_raw, 4200, 14000)
```

Use raw RPM for shifting, clamped RPM for force and display. On each fixed step when the cooldown expires, move up one gear if RPM ≥12500 and effective throttle >.2. Move down one if predicted lower-gear RPM <12000 and current RPM <8800. Kickdown also allows downshift under throttle >.8 and current RPM <10400 if next lower gear would provide >5% greater ICE force. Compute RPM **after** the gear change; no synthetic throttle-dependent RPM offset. Reverse and manual A/Z (or paddles, F2 OFF) retain their prior guards. The cooldown prevents rapid successive shifts; it is not a modeled clutch interruption. The 12 shift LEDs and RPM colour use the new shift point. AI uses the same `shift_gear` and cooldown; `automatic_gear(v)` is a stateless nominal gear for initialization and offline pace calculation.

## 3. Engine, wheel power and launch

```
T(rpm) = 465 * max(.65, 1-.22*((rpm-10800)/6500)^2)
F_torque = T(rpm) * ratio[g] * 3.15 * .94 / .335
F_power  = 540000 * ratio[g] * 3.15 * 60 / (2*pi*max(4200,rpm)*.335)
rev_factor = clamp((14000-rpm)/500, 0, 1)
F_ICE_max = min(F_torque,F_power) * rev_factor
F_ICE = throttle * (1-brake) * F_ICE_max
F_launch = 8500 + 1400 * max(0,abs(v)-25)
F_boost_request = min(5500,350000/v,energy/(v*dt)) if v>5 else 0
F_boost = min(F_boost_request*rev_factor,max(0,F_launch-F_ICE))
F_ICE = min(F_ICE,F_launch)
F_request = F_ICE + F_boost - 16500*brake
```

The boost request is enabled by E/Left Shift or mapped input, effective throttle >.2, brake <.08, forward gear and available charge; it is inhibited in the pit. AI requests boost in eligible X zones when passing or aggressive and behind target by >3 m/s. The shared launch cap gives ICE first priority; unused requested boost is not debited. It fades out as speed rises and is an empirical clutch/launch simplification, not individual wheel-slip simulation. The rev cut also applies to boost. The applied longitudinal tyre force is reduced by the combined force budget. Player applied boost is scaled by the realized longitudinal force fraction, then energy debited as `F_boost_applied*v*dt`; AI apportions positive force beyond the capped ICE contribution to boost. Regeneration only comes from realized braking, bounded by energy capacity. Reverse uses separate legacy force logic. Pit limiter, fuel exhaustion, recovery and service still have priority. Full live non-cockpit HUD displays realized estimated ICE and ERS wheel kW; it is hidden in replay rather than showing unrecorded ICE power. The existing lap CSV schema remains unchanged.

![Wheel force, resistance and measured shift schedule](images/architecture/14_powertrain.svg)

## 4. Aero, tyres and integration

```
D = (0.67 if X else 0.85)*(1+0.28*damage)*v^2 + 220 + 8.5*v + (32*v if runoff else 0)
limit = mu*(9.81*cos(bank)+0.003*v^2*(0.74 if X else 1)*(1-0.30*damage))*tyre_factor
mu = 1.65 asphalt, 1.32 kerb, 0.70 runoff
F_long_requested = F_request / mass
F_lat_requested = v*(v/3.35*tan(steer_angle)) + 9.81*sin(bank)
scale = min(1,limit/hypot(F_long_requested,F_lat_requested))
ax,ay = scale * (F_long_requested,F_lat_requested)
a_long = ax - 9.81*sin(pitch) - sign(v)*D/mass
v_next = v + a_long*dt
```

See [REBUILD](REBUILD.md) for exact near-zero, TC/ABS, yaw, lateral drift and reverse branches. Grip and downforce are **not** increased in RC7. X mode retains a reduced downforce term and is available only in eligible zones (automatic F4 or manual Space), cancelled on braking. ERS and X are separate; neither is unlimited. Damage increases drag, and fuel, wear, wetness, steering and incline affect actual speeds. Resistance coefficients are calibrated effective values, not dimensionless Cd values. Higher acceleration can bring the driver to the next corner sooner: brake earlier when needed.

## 5. Reference speed envelope

The previous corner-only reference allowed 315 km/h on almost any straight. The track now first computes the same curvature/bank speed ceiling (max 88 m/s), then two cyclic backward passes with `v_i <= sqrt(v_next²+2*11.5*ds_i)`. Keep a copy as `brake_rec_mps` for Brake Assist and corner warnings. Start at the tightest node, traverse the loop twice; each forward pass uses nominal automatic gear, unboosted ICE, launch cap, local X eligibility, grade, drag and a 90% tyre acceleration budget. With `lat = abs(-k*v²+g*sin(bank))`, available longitudinal acceleration is `min(F_available/mass,sqrt(max(0,(.9*grip)²-lat²))) - D/mass - g*sin(slope)`. Update next node by `min(existing,sqrt(max(1,v²+2*a*ds)))`; follow each forward pass with the backward braking bound. Store result as `ideal_rec_mps`. AI pace and racing-line colors use the reachable profile; flat pace notes show its value at the lookahead. Corner notes use braking ceiling; F3 deliberately does not cap the player at the nominal unboosted acceleration curve, so boost can exceed nominal pace without premature braking. F3 still uses the geometric/braking ceiling scaled by tyre factor and caps speed on long straights. No energy-optimal racing-line solver, exact lap prediction or guarantee of safe speed. AI uses simplified spline navigation and shared longitudinal forces, not identical player steering or full symmetric damage.

![Adriatic reachable pace and braking reference](images/architecture/16_adriatic_pace.svg)

## 6. Reproducible calibration

Run `python tools/calibrate_physics.py --output physics-calibration-local.json`. Flat synthetic road, actual player integrator, 120 Hz, automatic gears, keyboard gas held, no opponents, no strategy mass or damage, 45 s. Aero true/false defines an artificial indefinitely eligible/ineligible straight. Times below measured, not target specifications; no native rendering.

| Case | 0–100 s | 0–200 s | 0–260 s | 0–300 s | Peak km/h | Highest gear |
|---|---:|---:|---:|---:|---:|---:|
| Z no ERS | 2.733 | 4.975 | 8.433 | — | 294.46 | 7 |
| X no ERS | 2.725 | 4.875 | 7.683 | 12.633 | 316.43 | 8 |
| X ERS held | 2.725 | 4.242 | 5.525 | 6.858 | 349.49 | 8 |
| X F3 synthetic 260 target | 2.725 | 4.875 | 7.683 | — | 262.20 | 6 |

The boosted acceleration to 300 is faster than the initial 9–12 s design target; unboosted is slightly slower. The 4 MJ store depletes; boosted peak is transient, not the sustainable top speed. Calibrated no-boost acceleration and usable gears are the main RC7 goals. Braking from 300 to ≤1.26 km/h: 3.833 s and 149.65 m on this synthetic road. Do not treat these as a real F1 benchmark or an instruction to brake at a certain point in the game.

![Actual acceleration curves](images/architecture/15_acceleration.svg)

| X-mode rolling start, 400 m synthetic flat road | No ERS | ERS held |
|---|---:|---:|
| 160 km/h | 284.10 km/h / G7 | 335.97 km/h / G8 |
| 200 km/h | 289.31 km/h / G7 | 340.04 km/h / G8 |

A more specific integration check is `python tools/validate_powertrain.py --output powertrain-local.json`. Actual Adriatic start/finish geometry, initial pose −300 m from timing line, initial 200 km/h, centered, numerical steering harness, auto gear/aero, F3 OFF, 600 m travel to +300 m, no teleport after initialization. Both strategies start fresh with full battery. All four results are G8; no damage, centerline maintained. This is not a full lap or user-driving test.

| Mode | No ERS | ERS held |
|---|---:|---:|
| CLASSIC | 300.09 km/h | 349.31 km/h |
| DRY | 297.69 km/h | 349.18 km/h |

Raw logs: [flat and rolling calibration](validation/rc7-physics-calibration.json), [Adriatic test](validation/rc7-adriatic-straight.json). [Testing](TESTING.md) also records pit and full-grid regressions. `python tools/powertrain_diagrams.py` regenerates the three SVGs. `python tools/preview_rc7.py` generates endpoint images using real draw methods through the optional Pillow adapter, not SDL.

## 7. Persistence and limits

Revision 1 Classic bests migrate to `physics_records["revision-1"]` once, separate from revision 2 active records. No deletion of old times, no reset of settings, career totals or valid championship state. Backup `~/.wire_gp_profile.json` before upgrade; downgrades require the backup. Existing older archives are visual pose playback, not re-simulated; their pit revision remains as recorded, RC7 exports add physics revision metadata, and archive formats are unchanged. Older bests are retained in JSON, not displayed in current best-lap panels. Existing championship may continue but times across revisions should not be compared. Native controller playtest, handling and AI balance at high speed, tyre wear in longer races, real SDL FPS/audio and Windows/Linux builds remain open release gates. Full tyre model, drivetrain transients, exact clutch control, downshift engine braking and Force Feedback remain deferred.
