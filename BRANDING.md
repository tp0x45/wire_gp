# WIRE GP v2.0.0-rc9 — Branding guide

> RC9 public source candidate: independent display names, AI-assisted credits, MIT and distribution notices; simulation, saved profile keys and revisions unchanged from RC8. Historical names and evidence below refer to their original versions. See [README](README.md) and [PUBLIC_RELEASE](PUBLIC_RELEASE.md).

Public labels: GP Solid, Formula Cockpit, Highlands GP, Neon Strip GP. Historical `GP1 SOLID` remains a persisted renderer key; circuit IDs and team tags are stable. Historical captures may contain older names and credits. No official affiliation or logo licence is implied.


## RC8 note

The original fictional team and circuit identities are retained. New safety environments emphasize distinct permanent, street and coastal profiles rather than reproducing any real venue. See [TRACK_DESIGN](TRACK_DESIGN.md).

---
## RC7 branding note

Release subtitle: **Powertrain & Driving Dynamics**. Keep WIRE GP — Retro Graphics. Modern Racing., the fictional liveries, palette and logos. Technical illustrations use the existing blue/green/orange engineering style. RC7 endpoint images are measured offline renders; do not present them as native gameplay screenshots.

---

## RC6 branding note

Original team/livery identities and WIRE GP branding are unchanged. The pit complex uses neutral grey garage frontage, cyan route edges and amber player box 10 to preserve retro legibility. See [PIT_LANE.md](PIT_LANE.md).

---

RC5 retains the RC4 car meshes, team palettes and original branding without new race geometry.

RC4 keeps the visual identity unchanged. Controller Setup uses the same cyan/amber/dim palette and monospace English UI. See [Input Devices](INPUT_DEVICES.md).


## RC3 identity preservation

No new branding, liveries, colours or shapes. RC2 LOD remains; new diagrams in [Architecture](ARCHITECTURE.md) explain geometry and rendering. Garage still uses ULTRA.

---

## RC2 visual identity preservation

All fictional teams, palettes, liveries, emblems and studio geometry are retained. LOW/BALANCED use simplified on-track meshes and fewer rim/wing details with the same team colors; ULTRA and Garage retain richer detail. See [car design](CAR_DESIGN.md) and [performance](PERFORMANCE.md). Historical notes below.

---


RC1 retains the v1.9.3 design and commands unchanged. Current release validation and display fallback are documented in [MANUAL.md](MANUAL.md) and [RELEASE_CHECKLIST.md](RELEASE_CHECKLIST.md).

![Original WIRE GP home wordmark](images/46_v193_home.png)

**WIRE GP — Retro Graphics. Modern Racing.** The wordmark is drawn as custom vector strokes in `render_home`. Use the same cyan outline and dark field; do not replace it with a modern photo-real F1 logo. Runtime typography uses bold monospace SysFont at 13, 15, 20 and 32 px. The wordmark is proportional to viewport height/width. Original icons reside in `assets/`.

![Team identity plate](images/53_v193_branding_plate.png)

## Team identity and color tokens

The names and fictional partner labels below describe in-game identities, not official manufacturers, affiliations or real sponsors. Stable timing tags are historical save identifiers. Six legacy liveries retain their indices and Classic shape. Ten modern-inspired teams occupy indices 6–15 (zero-based). Use exact RGB tokens in `REFERENCE_DATA.md`; use vector_color() on dark wireframe hues.

| Tag | Team | Primary | Accent | Chassis | Partner label |
|---|---|---|---|---|---|---|
| FER | SCUDERIA ROSSA | `#E01D2F` | `#F6E7D6` | ARROW | APEX LABS |
| MCL | PAPAYA WORKS | `#FF8018` | `#272D39` | BLADE | ORBIT DATA |
| MER | SILVER CURRENT | `#BCCAD2` | `#10CFB8` | SCULPT | VECTOR WORKS |
| RBR | NIGHT HAWK | `#273D78` | `#F03B35` | ARROW | ION DRIVE |
| AST | VERDANT RACING | `#168068` | `#D3EB48` | SCULPT | COASTAL TECH |
| WIL | COBALT MOTORSPORT | `#2469E2` | `#F0F7FA` | BLADE | NOVA SYSTEMS |
| ALP | PINK PULSE | `#2A7ED5` | `#F570B5` | ARROW | PULSE LAB |
| HAA | POLAR VELOCITY | `#E5E9ED` | `#E22734` | BLADE | POLAR GRID |
| AUD | CARBON FOUR | `#A2AEB7` | `#EF3741` | SCULPT | CARBON LAB |
| RB | AZURE CORSA | `#E3EBF6` | `#2963DE` | ARROW | AZURE DYNAMICS |

Partners appear as text in Garage only. Car bodywork has original geometric color blocks, numbers and shape-linked emblems, no licensed sponsor decals. Keep the MIT project license; do not introduce third-party marks without rights review.
