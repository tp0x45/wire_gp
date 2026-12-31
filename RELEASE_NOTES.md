# WIRE GP v2.0.0-rc10 — Driving Feel & CPU Performance

Experimental source-only prerelease. Based on RC9; no new runtime dependencies.

- Faster low-speed keyboard turn-in and centering; immediate release of the opposite digital pedal when switching between brake and throttle.
- Moderate keyboard braking priority in saturated corners, within the existing tyre force limit. Straight-line braking, analog controls, powertrain and AI are unchanged.
- Compact central Chase speed/gear display, larger cockpit speed digits, clearer pace notes (F6), Full/Compact HUD (H) and correctly sized pause dialog. Restores the original procedural audio mix after playtesting.
- Frame-local vertex caching and precomputed static scenery edges and road ribbons. No deliberate reduction in scene detail, resolution or LOD.
- Physics revision 5 archives previous best laps while retaining statistics, settings and championships.

See [Driving Feel](DRIVING_FEEL.md), [Performance](PERFORMANCE.md) and [Changelog](CHANGELOG.md). Install runtime requirements and run `python wire_gp.py`. No binaries are supplied. This is hobby/educational software under MIT, provided AS IS. Actual handling and FPS depend on the system and settings.
