# WIRE GP v2.0.0-rc9 — Car design and visual engineering

> RC9 public source candidate: independent display names, AI-assisted credits, MIT and distribution notices; simulation, saved profile keys and revisions unchanged from RC8. Historical names and evidence below refer to their original versions. See [README](README.md) and [PUBLIC_RELEASE](PUBLIC_RELEASE.md).


## RC8 note

No chassis, wheel, livery or engine model changes from RC7. New circuit scenery and surface design are documented in [TRACK_DESIGN](TRACK_DESIGN.md); digital steering/AI target updates do not alter the visual vehicle mesh.

---
## RC7 car design note

All existing chassis, wing geometry, helmet, rims and fictional team identities remain. Only powertrain and cockpit tachometer behavior change: raw RPM follows the selected gear and wheel speed, 4,200–14,000 display range, flash at the 12,500 shift point. Gears now reflect useful speed ranges; see [PHYSICS](PHYSICS.md) and the force/shift chart. This is not a change of mesh dimensions or tyre geometry.

---

## RC6 car design note

No new ordinary racing car faces, dimensions or force coefficients. Tyre compound state changes at service commit; low-poly crew/tool markers are separate presentation geometry, not car collision shapes. See [PIT_LANE.md](PIT_LANE.md).

---

RC5 retains the RC4 car meshes, team palettes and original branding without new race geometry.

RC4 changes input calibration only. All car meshes, wheel dimensions, aero geometry and visual LOD remain unchanged. See [Input Devices](INPUT_DEVICES.md).


## RC3 geometry vs physical footprint

No chassis or powertrain geometry change. Player uses fixed physical 1.92×5.36 m OBB for solid scenery contact, independent of livery or LOD. [Architecture](ARCHITECTURE.md) explains force budget, collision and aero. Existing exact car mesh data retained.

---

## RC2 car LOD

The four existing body variants remain. Close model selection thresholds depend on quality: LOW 10/18/65m, BALANCED 18/32/115m, HIGH 40/75/180m, ULTRA 75/250/300m. Below the first threshold use full model (6/8/10/12 tire segments); LOD1 keeps base body + six-segment tires; LOD2/3 use inexpensive camera-facing 3D cuboids retaining tapered nose proportions, body/wing colors and four wheels. LOD2 adds cockpit, LOD3 omits it. Wireframe LOD2/3 use existing shared simplified edges. Close studio model always ULTRA. This is presentation-only, fixed physical dimensions/contacts preserved. See [performance spec](PERFORMANCE.md) for actual parameters; old mesh descriptions below still define full geometry.

---


RC1 retains the v1.9.3 design and commands unchanged. Current release validation and display fallback are documented in [MANUAL.md](MANUAL.md) and [RELEASE_CHECKLIST.md](RELEASE_CHECKLIST.md).

![Team showroom](images/53_v193_branding_plate.png)

The game uses local metres: x lateral, y up, z forward. Fixed wheel centers x=±0.78, z=+1.50/−1.60, y=0.34; cylindrical tyre radius 0.34, rim radius 0.17, half-width 0.18, 12 segments. All four variants preserve the original physics and collision envelope. The solid body and wireframe share the same transformation and shape morphs, but not every primitive is identical. `REFERENCE_DATA.md` contains actual wire mesh vertices and additional face examples; `REBUILD.md` explains the renderer. The code remains the definitive source of exact Solid primitive geometry.

| Shape | Nose x multiplier | Sidepod x multiplier | Engine cover y multiplier | Wing x multiplier |
|---|---|---|---|---|
| CLASSIC | 1 | 1 | 1 | 1 |
| ARROW | .78 | .91 | 1.02 | .94 |
| BLADE | 1.12 | .86 | .92 | 1 |
| SCULPT | .92 | 1.04 | 1.13 | .88 |

Apply only the region masks in identity.py / REBUILD; not global scaling. Components: floor and sidepods, tapered nose, multi-element front wing, rear wing and diffuser, suspension links, Halo, helmet/visor, mirrors, airbox, rain light, tyres and rims, numbered rear plate. Modern shapes receive extra accent stripe on helmet, wing and floor-edge plates; `close_detail_faces` gives exact sample coordinates. No different performance per team.

![X/Z comparison from the actual renderer](images/54_v193_aero_guide.png)

Front flap changes y/z from .22/2.28 to .16/2.34 in X mode. Rear upper flap y/z changes .91/−2.33 to .83/−2.36. Garage A previews both states; simulation rules unchanged. Motion is discrete. Near Solid wheels display five spinning wedges, angle distance/.34, and the existing steering orientation. The rendered model is intentionally low-poly with approximate painter sorting. See [Branding](BRANDING.md) for exact colors, [Architecture](ARCHITECTURE.md) for projection, [Manual](MANUAL.md) for controls.
