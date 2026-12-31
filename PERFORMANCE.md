# WIRE GP RC8 — Performance and spatial replay audio

> RC9 public source candidate: independent display names, AI-assisted credits, MIT and distribution notices; simulation, saved profile keys and revisions unchanged from RC8. Historical names and evidence below refer to their original versions. See [README](README.md) and [PUBLIC_RELEASE](PUBLIC_RELEASE.md).


## RC10-dev4 — visual-only CPU cache update

Camera-space vertices are reused only within one world frame and one camera tuple, and cleared even on render exceptions. Static scenery edge keys and banked road ribbon vertices are built lazily once per track (scenery cache is invalidated when pit scenery changes). LOD, culling, painter order, colors and geometry are retained. No changes to driving controls, physics revision 4, audio, HUD, render scale or adaptive quality.

Sequential headless comparison against dev3: 56 cases (7 circuits, 2 renderer modes, LOW/BALANCED, grid and 42% lap; 800×600, 12 AI, seven warmed frames per case). The arithmetic mean of case medians fell from 22.235 to 20.645 ms (7.2%); Wireframe 15.802 to 14.515 ms (8.1%), Solid 28.668 to 26.774 ms (6.6%). Neon Strip mean reductions: 17.2% Wireframe and 16.3% Solid. 34/56 cases were faster; not a uniform speedup. All 56 draw-call counts and normalized argument traces (including color, order and coordinates rounded to 8 decimals) matched. This is CPU world rendering only, not native SDL FPS or moving-race performance; AI remains staged on the grid in the midlap sample. Native performance needs target-machine measurement. Additional caches trade a small amount of memory and first-frame preparation for warm-frame savings.

Reproduce using `python tools/benchmark_render_rc10.py --root /path/to/dev3 --output /tmp/dev3-render.json --frames 7 --trace` and the same command with the dev4 root. Raw results: [render comparison](validation/rc10-dev4-render-comparison.json). Full regression: 160 tests, 159 passed, one native SDL smoke test skipped in this environment. [Test log](validation/rc10-dev4-tests.txt).

---

## RC8 performance note

Cache exact wall/ground meshes and safety arrays per circuit; LOW combines nearly straight adjacent wall chords for drawing (never collisions), and distance-culls boards/walls. Scene prop counts and roadside marker geometry reduced on open circuits. Per-AI target arrays precomputed before driving; scalar interpolation and feed-forward braking each 120 Hz step. No new runtime libraries or car polygons. On the Veloce static DRY LOW full grid, Compact Wireframe 1116→1097 operations and 9.142→8.936 ms, Solid 1115→1106 and 16.106→14.391 ms (21 warmed frames, fake draw API). This is not an FPS guarantee: additional runoff geometry can increase load in other sectors. Actual Intel UHD 630 FPS and SDL rasterization/audio remain pending. Retain 800×600 LOW/AUTO and Compact HUD on low-spec systems. Raw benchmarks and test methodology in [TESTING](TESTING.md).

---

## RC7 performance note

No new geometry, scenery meshes or runtime dependencies. New nominal pace arrays are computed at track construction, not every render frame. Player and AI add scalar gear/torque/power computations at the same 120 Hz; Full live HUD adds one text line, Compact is largely unchanged. Measured calibration and full-grid race results are numerical, not FPS. Native UHD 630 and real sound/playtest remain release gates. The static CPU draw-call comparison is in [TESTING](TESTING.md). See [PHYSICS](PHYSICS.md) for acceleration rather than rendering performance.

---

## RC6 performance note

Static meshes and signs generated once per session. Pit geometry uses distance and frustum culling; service markers only exist near an active service, and audio PCM is cached. No increase in normal car mesh complexity, physics Hz or mandatory dependencies. LOW/AUTO remains the reference. Veloce DRY staged LOW/Compact world medians: Wireframe 10.503→11.202 ms, Solid 17.084→17.663 ms versus RC5 (15 warmed frames). Additional draw calls 28 and 74 respectively. Full HUD results and raw JSON are in [Testing](TESTING.md). This is not native FPS. See [PIT_LANE](PIT_LANE.md). Native FPS, sound and interactive stability on Intel UHD 630 remain open. Earlier benchmarks are historical.

---

## RC5 update

No additional full-grid model complexity. Smaller HUD, cached small radar in Full and shorter TV/replay overlays reduce constant screen coverage. The Power Turn adds a bounded number of existing slip-effect lines only during low-speed recovery. The optional pit brake policy is player-only and evaluated per fixed step. LOW/AUTO 800×600 with 19 opponents remains the reference settings; H selects Compact. Period shows prior-frame cost and cumulative dropped wall time (the existing 250 ms catch-up cap means severe stalls can discard time; ordinary 15–60 FPS tests do not). Staged Full HUD calls: Wireframe 41→24, Solid 44→24; fake-font HUD medians Solid 0.348→0.210 ms. World medians remain similar but variable (Solid 15.26–16.22 ms). Raw JSON and method in Testing; no claim of sustained native FPS without target-PC measurements.

---

## RC4 performance note

No rendering or simulation force changes. The calibrated controller manager samples three mapped axes and up to five buttons per physical step. No additional graphics work in races; no new RC4 native FPS measurement. RC3 settings and historical benchmarks below remain the reference. Keyboard mode remains the default.


## RC3 update — local evidence and adaptive policy

User reported up to ~50 FPS with all cars at 800×600 on i5-10400/UHD630 using RC2 recommended settings. This is an observed peak, not a sustained mean. RC3 does not add renderer complexity; static collision broad phase runs only near the road edge for the player. Optional Adaptive quality uses live frame-time EMA, down threshold 38 FPS, up threshold 54 FPS with hysteresis and selected profile ceiling. Set BALANCED + Adaptive ON to allow a drop to LOW; choose LOW for a fixed low-cost profile. AUTO scale remains 75% at LOW, 100% elsewhere. Governor is off by default, never adjusts physics, and does not operate in replay, garage or menus. Repeated RC2/RC3 draw-contract benchmark has identical counts in all 32 cases and median time ratio 1.037 (RC3 slightly slower in this run); actual physics/audio cost and statistical uncertainty are not captured. Benchmark JSON in validation records staged draw-contract measurements; native FPS/audio performance not measured here. The TV audio richer harmonic mix adds bounded synthesis cost, still at most 3 sources and 90 ms blocks. See [Architecture](ARCHITECTURE.md) for models and [Release gates](RELEASE_CHECKLIST.md) for testing.

---

## Target machine and workflow

RC1 playtest on Intel Core i5-10400 / UHD 630 (Mesa 25.2.8, i915, direct rendering and acceleration enabled) reported ~15–16 FPS at 800×600 full detail, ~35 with reduced details and fewer cars. CPU reached ~4.1 GHz; idle cores at 800 MHz normal. CPU/Pygame renderer is the focus, not a missing GPU driver. Aim for at least 30 sustained FPS on this full grid, ideally 45–60; actual results must be measured. Start with LOW/AUTO at 800×600, full grid, compare renderers. If needed choose 50% scale, REDUCED scenery, fewer opponents only as last resort. Do not require performance power mode permanently.

![Actual offline LOW / ULTRA views](images/65_rc2_montage.png)

## Quality settings (normative)

| Parameter | LOW | BALANCED | HIGH | ULTRA |
|---|---:|---:|---:|---:|
| Full / medium / low thresholds (m) | 10 / 18 / 65 | 18 / 32 / 115 | 40 / 75 / 180 | 75 / 250 / 300 |
| Full solid tire segments | 6 | 8 | 10 | 12 |
| Medium tire segments | 6 | 6 | 6 | 6 |
| Close rotating rim spokes | No | <15 m | <40 m | <40 m |
| Shadow cutoff (m) | 25 | 50 | 80 | 100 |
| Shadow vertices | 4 | 4 | 8 | 8 |
| Scenery reach cap (m) | 145 | 260 | 360 | 360 |
| High mesh threshold (FULL only) | never | 75 m | 105 m | 125 m |
| Wire 3D line antialiasing | Off | Off | On | On |
| Solid polygon outlines | Off | On | On | On |
| AUTO 3D scale | 75% | 100% | 100% | 100% |

All profiles keep the physics, road geometry, 120 Hz step, opponents and lap timing. F9 remains independent scenery preference (FULL may be capped by profile, REDUCED caps reach at 190m). Studio always uses full detail; long draw distance in ULTRA can be slow. Native world renders in reusable surface, nearest-neighbor upscale, cockpit instruments and HUD native resolution. AUTO 75% means 56.25% of pixels at LOW; no change to simulation. CPU geometry costs do not decrease proportionally to pixel count. Profile and scale persistent; comma cycles quality, period monitor; F10 existing exit. No new mandatory dependencies.

## Algorithm and reproduction

See REBUILD.md and REFERENCE_DATA.md for coefficients, camera/frustum and audio formulae. The source uses bounded trig and wheel-ring caches, shared camera-space vertices within close Solid cars, a fast clipping path, whole-car sphere cull, lower tessellation and inexpensive distant meshes. Shadows and scenery also obey quality. No GPU backend or multithreading. Performance monitor labels: track includes sky/ground/road; scenery includes raised geometry/signs; cars includes shadows and main meshes; simulation includes controls/timing/audio muting when paused; prior frame includes sleep and uninstrumented effects/HUD/audio/display. Replay shows zero simulation. These are wall-time groups, not exact CPU accounting.

Run `python tools/benchmark_profiles.py --output profile-benchmark-local.json` for repeatable adapter costs. `python tools/benchmark_native.py --circuit 1 --frames 90 --output native-benchmark.json` for real SDL staged rendering (does not simulate/audio). See TESTING.md and `validation/` for measured RC1/RC2 results. For real driving, turn monitor on, run a full grid for 60 seconds, note resolution/profile/camera/weather, FPS and frame time. F12 screenshots save in `~/.wire_gp_exports/`. Test in dry and rain; try Harbor and Adriatic. If still below 30 FPS at LOW, share results and consider additional profiling before stable 2.0.

## Replay audio

Audio reconstructs the motor from recorded poses, not original audio samples. During a replay, call synthesis within temporary replay state after rendering determines camera coordinates. For onboard, use recorded RPM, throttle, speed, gear and ERS power, with surrounding cars. TV suppresses constant onboard mix; compute up to three nearest source velocities and positions relative to fixed camera, pan and Doppler. Synthesis uses 90ms blocks (3969 samples at 44.1kHz), one successor queued. Pause, seek and exit flush engine audio. M toggles mute (archive local). 90ms is a deliberate compromise between buffering and response; no producer thread or guarantee against stalls >90ms. Missing telemetry in old archives is approximated. No replay collision/start SFX reconstruction, tunnel acoustic simulation, commentary or original recording. Native listening tests still required.
