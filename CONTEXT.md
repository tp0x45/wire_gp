# WIRE GP — Public development context (RC9)

WIRE GP is an independent GenAI-assisted software development experiment maintained by Tomo Popović. The project preserves a CPU-rendered, offline, low-spec racing simulation and detailed reconstruction documentation. It uses Python, Pygame and NumPy. RC9 changes public presentation and distribution policy, not simulation revisions. Use the current sections in [ARCHITECTURE](ARCHITECTURE.md), [PHYSICS](PHYSICS.md), [PIT_LANE](PIT_LANE.md) and [TRACK_DESIGN](TRACK_DESIGN.md) as normative. The following technical baseline is historical where it differs from current code. No private development conversation or user profile is needed to build the game.

## 1. Repository Layout
* `wire_gp.py` — Application shell, rendering, audio, player/AI physics and session orchestration (`ProfileSaveManager`, `DebrisParticle`, `WheelInputManager`, `EngineAudio`, `Track`, `AICar`, `FormulaCar`, `WireGPGame`).
* `wgpcore/` — independent geometry, race timing, SAT collision, persistence, procedural scenery, shared physics and AI tactics primitives; see [ARCHITECTURE.md](ARCHITECTURE.md).
* `tests/` — numerical regression tests, SDL-independent draw contract tests and optional real SDL rendering smoke test. `tools/benchmark_grid.py` reproduces the 19-AI headless three-lap race.
* `requirements.txt` — `pygame>=2.5.0`, `numpy>=1.24.0`.
* `build.sh` / `build.ps1` — Standalone PyInstaller packaging scripts for Linux/macOS and Windows.
* `install_desktop.sh` / `uninstall_desktop.sh` — XDG desktop launcher & icon installer for Linux.
* `MANUAL.md` / `README.md` / `CONTEXT.md` — Illustrated user manual, quickstart, and architecture guide.
* `images/` — Illustrated screenshots (`01_weekend_setup.png` through `07_gp1_solid_cockpit.png`) covering both `WIREFRAME` and `GP1 SOLID` views (historical v1.4j screenshots); `08_circuit_layouts_v150.png` is generated from the unchanged v1.5.0 numerical geometry. `09_scenery_v160_preview.png` and `10_render_modes_v160_preview.png` are offline game draw-call raster previews (Pillow adapter, not SDL screenshots).
* `~/.wire_gp_profile.json` — User save file storing per-circuit lap records, career statistics, preferences (`F2`–`F9`, `camera_mode`, `render_mode`), and active championship state (6 legacy or 7 new rounds).

## 2. 3D Coordinate System, Elevation, Banking & Street Fences
* **World Axes:** $+X$ right, $+Y$ up (elevation), $+Z$ forward.
* **Closed-loop geometry:** `wgpcore.geometry.LAYOUTS` defines seven periodic fictional layouts with a collinear start/finish seam, tangent quadratic Bézier corners and arc-length resampling. The old segment-angle catalog and closure distortion were removed.
* **3D Track Geometry (`Track._build_circuit`):**
  * `elevations[i]`: Sum of harmonic sine waves tapered by $\sin^{1.35}(\pi \cdot s / L)$ so the start/finish grid box sits level at $Y = 0$ (flat $Y = 0$ on `VEGAS`).
  * `slopes[i]`: Longitudinal pitch angle $\theta_{\text{slope}} = \arctan2(y_{i+1} - y_i, \Delta s)$.
  * `bank_angles[i]`: Lateral camber angle $\phi_{\text{bank}}$ proportional to curvature (`max_bank_deg` per circuit). Left turns ($k > 0$) raise the right track edge ($+n \cdot
\frac{W}{2}\sin\phi$).
  * **Street Fences (`has_street_fences` on `HARBOR` and `VEGAS`):** Renders continuous left and right SAFER barrier rails (`y + 1.15m`), upper catch-fence rails (`y + 2.55m`), and vertical stanchion posts every 10 m at lateral offset `±(half_w + 1.55m)` (`±9.8m`), paired with physical lateral wall clamping at `±9.1m`.
  * **Horizon Occlusion (`render_world`):** Tracks `crest_horizon_sy` from near to far segments and culls track geometry behind blind hilltop crests.
  * **3D Car Pose (`_transform_local_3d`):** Applies local roll ($\phi_{\text{bank}}$), pitch ($\theta_{\text{slope}}$), and yaw (`heading`) to both player and AI 3D models.

## 3. Switchable Render Pipeline (`WIREFRAME` vs. `GP1 SOLID`)
* **Render Mode State (`render_mode_idx`):** `0 = WIREFRAME`, `1 = GP1 SOLID`, toggled live via `V` or in the Weekend Setup Menu and persisted under `"render_mode"` in `~/.wire_gp_profile.json`.
* **Near-Plane Polygon Clipping (`_cam_space_pt`, `_clip_poly_near_z`, `_project_cam_pt`):**
  * Transforms polygon vertices into camera space `(rx, ry, z1)`, clips edges against `near_z = 0.75` using Sutherland–Hodgman clipping so foreground road/car quads never pop or spike when crossing near the camera, and clamps projected screen coordinates to `[-4000.0, 4000.0]` before calling `pygame.draw.polygon`.
* **Back-to-Front Track & Environment Rendering (`GP1 SOLID`):**
  * Uses circuit-specific palettes and Vegas star field, banked shoulder strips, camera-depth sorted tarmac and kerbs, corrected ideal line width along normals, grid and edge markings. Cached procedural meshes are rendered in a separate depth-sorted scenery pass; fences/gantry after road, then shadows and depth-sorted rivals. See ARCHITECTURE.md.
* **3D Solid F1 Car & Parallel Cylindrical Wheels (`_render_gp1_car_solid`, `_render_gp1_solid_wheels`):**
  * Renders shaded floor plank, sidepods, nose cone, roll-hoop airbox, front/rear wings with active `X-Mode` flap, yellow player helmet (`HELMET_COLOR`), upper/lower suspension wishbone links connecting chassis to wheel hubs, and 12-segment cylindrical tires (`rubber_tread = (22, 24, 28)`, `rubber_side = (76, 84, 96)`, `rim_col = (195, 220, 235)`) using dot-product sidewall selection (`cam_dot_right`) so front wheels remain strictly parallel and flicker-free across Chase, Halo, and Cockpit cameras.

## 4. Physics, OBB Collisions, 44.1 kHz Audio & Driving Aids (`F2`–`F8`)
* **Grade & Camber Physics (`FormulaCar.update`):** Longitudinal gravity force $F_{\text{grade}} = -m g \sin(\text{pitch})$; v1.7.0 replaces the unsigned banking bonus with signed lateral gravity and a combined tire-force budget.
* **Oriented Bounding Box (`OBB`) Collisions:** SAT tests both vehicles’ axes with 5.36 m × 1.92 m rectangles; minimum translation and approximate normal impulse. AI/AI contacts use a bounded spline-constrained pass. This is discrete, not continuous collision detection.
* **44.1 kHz Multi-Harmonic V6 Audio (`EngineAudio`):** Synthesizes 6-cylinder firing harmonics, turbocharger spool inertia, overrun crackle, pneumatic shift transients, MGU-K whine, and stereo-panned Doppler opponent audio.
* **Independent Driving Aids & Damage (`F2`–`F8`):**
  * `F2`: `assist_auto_gear` (`ON`/`OFF`)
  * `F3`: `assist_brake` (`ON`/`OFF`)
  * `F4`: `assist_auto_aero` (`AUTO`/`MANUAL`)
  * `F5`: `assist_tc_abs` (`ON`/`OFF`)
  * `F6`: `assist_pace_notes` (`ON`/`OFF`)
  * `F7`: `assist_racing_line` (`ON`/`OFF`)
  * `F8`: `crash_mode_enabled` (`ON`/`OFF`)

## 5. v1.5.0 Timing and Persistence

`WireGPGame._simulate_step` advances physics without drawing; `FixedClock` accumulates frame time at 120 Hz. `LapTracker` tracks signed grid progress, ordered quarter checkpoints, forward crossings and lap validity. `_update_race_timing` determines flag and classification; final cars are removed from active traffic. Profile schema 1.7, track revision 2, physics revision 1, legacy record archive, atomic replacement and previous-good backup. See [ARCHITECTURE.md](ARCHITECTURE.md), [UPGRADE.md](UPGRADE.md), [TESTING.md](TESTING.md) and [ROADMAP.md](ROADMAP.md).

## 6. v1.6.0 visual-only changes

`wgpcore/scenery.py` owns seeded prop placement and meshes. `WireGPGame._render_scenery`, `_render_car_shadow` and `_road_decoration` are isolated display helpers. F9 toggles saved `scenery_detail`. `tools/preview_scenery.py` optionally generates offline Pillow previews. No layout or physics change; track revision remains 2. Future improvements: unified depth/terrain renderer, true pit lane, more detailed meshes and performance profiling.


See [HISTORICAL_RELEASES](HISTORICAL_RELEASES.md) for detailed milestones and [REBUILD](REBUILD.md) for reconstruction.
