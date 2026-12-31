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
