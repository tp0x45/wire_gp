# RC10 — Combined braking and driving feel

Final RC10 adds a moderate brake allocation correction to the dev1 controls described below. During explicit forward keyboard braking, after the ordinary friction-circle allocation, move longitudinal acceleration 35% of the way toward the requested braking capped by available grip, weighted by the filtered pedal. Limit lateral acceleration to the remaining circular force budget. Unsaturated forces, pure straight-line braking, analog input, automatic-only braking and reverse retain their previous behavior. TC/ABS penalties remain applied afterward. This does not make excessive corner entry speed safe: extra braking trades some lateral force for deceleration.

Physics revision 5 archives revision 4 best laps, keeping earlier archived records and progress. See `tests/test_rc10_corner_braking.py` for the numerical regression scenarios. The following dev1 description is historical where it conflicts.

Controlled one-second test (120 Hz, Neon Strip track object, dry flat asphalt, no collisions, SOFT tyres at 34% wear, 37.1 kg fuel, TC/ABS ON, Brake Assist OFF; initially settled full brake and full steering). The proportional reference is obtained by substituting the previous allocator in the same integrator. Values are final speed in km/h, not full-lap telemetry.

| Initial speed | Dev4 brake + turn | RC10 brake + turn | Straight braking (both) |
|---:|---:|---:|---:|
| 80 | 40.11 | 31.31 | 20.29 |
| 100 | 68.73 | 55.18 | 36.77 |
| 128 | 101.65 | 84.28 | 58.38 |
| 170 | 144.16 | 124.36 | 91.08 |
| 200 | 172.28 | 152.42 | 116.26 |


# RC10-dev1 — Driving feel

Scope: first local development iteration on public RC9. Only keyboard response, Full HUD input diagnostics and version/record metadata change. This candidate is not a release. No change to tyre wear, maximum wheel angle, friction circle, powertrain, AI, track/pit geometry, render pipeline, analog input calibration, or 120 Hz fixed clock.

## Digital control law

- Throttle rise/release: 8/12 s⁻¹ (RC9 3.6/5.5); brake rise/release: 6/16 s⁻¹ (RC9 4.2/6.5).
- When exactly one pedal is pressed, clear the released opposite pedal immediately. When both are deliberately pressed, brake takes priority in ordinary driving. The existing low-speed power-turn guard still uses the raw keys. Automatic brake and pit assistance remain independent.
- Steering gain increases by up to 65% at speeds through 126 km/h, then fades smoothly to the original RC9 law at 200 km/h. Neutral centering rate increases from 5.2 to 10 s⁻¹ in the same region; the linear share of the steering curve changes from 0.45 to 0.65. Full steering angle and force limits are unchanged.
- Full HUD (non-cockpit, live): effective GAS/BRAKE percentages and signed steering position; GRIP LOAD describes force demand, not tyre grip remaining. No new key binding.

## Records and local evaluation

Physics revision 4 keeps lap timing comparisons separate from revision 3. The existing profile migration archives old best laps under `physics_records/revision-3`; stats/settings and championships are retained. Use an isolated HOME when evaluating so the active RC9 profile is untouched. A new record set is expected, not lost data.

Run `python -m unittest discover -s tests -v` and `python tools/public_release_audit.py`. Native SDL FPS and subjective handling must be evaluated on the target computer. No performance improvement is claimed by this change. Do not enable GitHub Actions or publish a new release until local acceptance.

## Numerical evidence

See [comparison JSON](validation/rc10-driving-feel.json) and [regression summary](validation/rc10-tests.txt). Reproduce with `python tools/validate_driving_feel.py`; use `--source` with an isolated RC9 source checkout to reproduce the baseline. These are controlled numeric tests, not full laps or real-time FPS measurements.
