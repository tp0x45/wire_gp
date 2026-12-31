# WIRE GP v2.0.0-rc10-dev4 — CPU rendering efficiency

Development candidate. Retain dev1 controls and dev3 feedback; reduce repeated CPU geometry work without changing LOD, rendering resolution, audio, HUD or simulation. Physics revision 4 unchanged. See [Performance](PERFORMANCE.md).

---

# WIRE GP v2.0.0-rc10-dev3 — Feedback cleanup

Development candidate. Restore dev1 audio; simplify Chase HUD, preserve cockpit speed digits and F6 warnings, fix pause dialog sizing. H toggles Compact/Full HUD. Physics revision 4 unchanged.

---

# WIRE GP v2.0.0-rc10-dev2 — Speed & Sensory Feedback

Development candidate. Retains dev1 driving feel; improves HUD and procedural audio. No change to physics revision 4, renderer geometry or input calibration. F6 toggles pace notes; optional Dynamic FOV remains available in setup.

---

# WIRE GP v2.0.0-rc10-dev1 — Driving Feel

Local development candidate, not a published release. Based on public RC9. See [Driving Feel](DRIVING_FEEL.md) for scope and verification. Physics revision 4 preserves older best laps in historical records. No new dependencies, renderer or content changes.

---

# WIRE GP v2.0.0-rc9 — First Public Release

Experimental source-only prerelease of an independent GenAI-assisted retro Formula-style racing simulator. Includes seven fictional circuits, Wireframe and GP Solid CPU renderers, eight-speed powertrain, calibrated AI, separate pit lanes, multiple cameras, replay, telemetry and configurable inputs.

RC9 is the public preparation of RC8, with no change to simulation revisions: independent display names, corrected MIT attribution, AI disclosure, clearer README, community documentation, distribution notices and an automated local source audit. Existing records and replay keys remain compatible. Historical images and evidence are labelled by version.

Install Python and runtime requirements; run `python wire_gp.py`. No binary or installer is supplied. Actual FPS, audio, physical controllers and frozen builds remain subject to target testing. Experimental software provided AS IS under MIT; no professional or safety-critical use is intended. See README, LICENSE and THIRD_PARTY_NOTICES for scope.
