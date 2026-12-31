# WIRE GP — Pit Lane Geometry, Strategy and Service Architecture (RC6 geometry / RC8 integration)

> RC9 public source candidate: independent display names, AI-assisted credits, MIT and distribution notices; simulation, saved profile keys and revisions unchanged from RC8. Historical names and evidence below refer to their original versions. See [README](README.md) and [PUBLIC_RELEASE](PUBLIC_RELEASE.md).


## RC8 integration note

Pit geometry revision 1, entry/exit, limiter, player box 10 and service algorithms are unchanged. The new safety envelope excludes left-side signed −235 to +260 m and retains the existing pit wall, garage and route OBBs. New asphalt/gravel are not used for legal pit surface. Pit regression and 20-car queue pass in RC8; see [TESTING](TESTING.md). Older archive scenes retain their historical design revision.

---
## RC7 compatibility note

RC7 retains the geometry and service workflow below (pit revision 1) and changes the main drivetrain to physics revision 2. All seven continuous pit entry/service/exit tests, 20 simultaneous requests and full Adriatic/Monte Harbor CHANGEABLE spectator races were repeated. Pit limiter remains 80 km/h, no boost, service remains 2.5 s plus repair. Do not apply old RC6 road force/record statements to RC7; see [PHYSICS](PHYSICS.md).

---

RC6 uses an actual alternate paved route in **DRY, WET and CHANGEABLE** sessions. CLASSIC retains the original road and scenery. Record revision for the original road/force model is unchanged; strategy lap bests remain session-only. For user operation see [Manual](MANUAL.md); source constants and exact generated world vertices for each circuit are in [Reference Data](REFERENCE_DATA.md). This is a release candidate, not a claim of native SDL or sporting-rule certification.

![Separate pit layout](images/architecture/12_pit_layout.svg)

## 1. Coordinate model and dimensions

Let `L` be the closed main circuit length. All simulation and timing positions remain `d in [0,L)`. For the pit complex, `s = (d + L/2) % L - L/2`; the timing line is `s=0`. Positive lateral offset is right, negative is left. Entry is before the timing line and exit is after it; no shortcut to a subsequent checkpoint is introduced.

| Parameter | Value |
|---|---:|
| Entry / fully separated | −220 / −130 m |
| Merge start / end | +145 / +245 m |
| Extent along main timing axis | 465 m |
| Lane centre / half-width | −15 / 4 m |
| Fast-lane / service-lane targets | −13.2 / −17.2 m |
| Pit wall lateral offset / height / thickness | −9.6 m / 1.2 m / 0.4 m |
| Service boxes | 10, at −105 + 25*i m, i=0..9 |
| Player box | 10, s=120 m |
| Bay activation tolerance | longitudinal ±4 m, lateral ±1.1 m from −17.2 m |
| Garage centre / dimensions | −26 m / 10 × 21 × 6 m (width × depth × height) |
| Limiter target | 80 km/h (22.222 m/s) |
| Service speed | <0.8 m/s (absolute) |
| Service duration | 2.5 s + 0.045 s per damage percentage point |

`PitLane.center(d)` returns −5.5 m at entry, smoothly transitions to −15 m over 90 m, holds it for 275 m, then returns to −5.5 m over 100 m. Interpolate with `u=clamp((s-a)/(b-a),0,1)`, `smooth(u)=u²(3−2u)`. The world point is main sampled x/z + unit normal × lateral offset, with y = main elevation + lateral × sin(bank). Sample quads every 10 m (last interval clipped at end); all seven pit sections are straight in plan. Physical travel distance through the curved entry and exit is slightly longer than the signed timing-axis extent. AI retains spline-based progress integration rather than solving an independent four-wheel world-space trajectory.

## 2. Physical surface and objects

`PitLane.contains` requires `ENTRY <= s <= EXIT`, |lat−centre| <= 4.15 m, and lat < −8.25 m (the main road's left edge). Inside, FormulaCar uses asphalt grip, not runoff. The limiter removes throttle near the cap, suppresses ERS/X-mode and progressively brakes above the target; it is not a hard instantaneous speed clamp. It applies even without a requested stop. Outside the branch normal track rules remain. The pit wall is one continuous 275 m oriented rectangle, to avoid end-face SAT contact at adjacent mesh seams; the maximum elevation variation across that straight is about 1.11 m, below the existing 4 m vertical contact gate. It uses the same indexed static obstacle solver as trees/buildings. The visible wall is tessellated in 10 m strips. Open circuits retain off-track runoff outside the pit; street circuits move the left physical clamp and visible fence outward along the branch, then restore the old bound. Right fence remains unchanged.

Scenery is generated first, filtered against sampled pit centreline plus width and conservative prop bounding radii, and replaced by ten garage frontages. Static props and collision index are rebuilt once per strategy session. No per-frame collision mesh generation. The existing player-only static SAT policy remains; AI is constrained to the relevant spline ribbon and uses the existing car-to-car SAT solver. Crew silhouettes are visual-only.

## 3. Service policy and ownership

![Pit state and timing](images/architecture/13_pit_state.svg)

Player drives in manually. `T` selects next compound; `B` arms/cancels. Slow before the entry, follow cyan lines, keep left near amber box 10, stop. Optional Pit Assist (default ON) controls raw throttle/brake only, never steering or teleportation. At aligned heading (cos error >0.8), forward gear/speed, armed request and a legal branch position, target `min(80/3.6, sqrt(2*3.5*max(0, remaining_to_box-1.5)))`; use the RC5 brake policy. Reverse remains available if the box was missed. Power Turn is disabled on the pit surface. During actual service hold speed/lat/spin/yaw at zero and apply no throttle/ERS. `Strategy.tick_pit` commits once: compound=next, wear=0, stops+=1, requested=false, serviced=true. Repairable damage cleared for player; no refuelling. Service box 10 shared with an AI in a full grid; occupied box message appears when another car is servicing. Player is responsible for not obstructing the fast lane, for looking before merging, and for safe release. No automatic steering or queue following for the player.

AI pair allocation uses zero-based roster index `k//2 % 10`. Each requested AI commits on the approach from −500 to −220 m, targets −5.5 m then `fast_lat(d+4)`, speed target <=80 km/h on branch. Near assigned box (within 35 m), request a reservation; inside 24 m target the outer service lane. If occupied, wait approximately 11 m behind the box. Reservation persists until owner is clear (past box by 8 m after service), finished, inactive/crashed, or has left the branch. Depart service lane when adjacent fast lane is clear; follow ordinary traffic gap logic adapted to same pit lane. At 145..181 m yield before overlap if main-route traffic is near the merge around s=200. AI still uses spline kinematics and simple gap checks, not a full autonomous racing driver; a missed entry waits for another lap. These heuristics were tested in the defined stress scenarios, not formally deadlock-free for arbitrary traffic.

## 4. Timing, records and replay compatibility

The common main-track progress coordinate and ordered quarter checkpoints remain the authority for classification. A legal pit passage is route-valid, including a forward timing-line crossing in the separate lane. It invalidates the timed lap for best-lap/ghost purposes; service and off-track contacts also invalidate lap timing. There is no new lap credit from changing lanes. A car may finish a race at the pit timing line; existing finish logic then freezes it and excludes it from active collisions. Main circuit lengths, base force coefficients, classic records and championships remain intact. The same 120 Hz fixed clock is retained.

New rolling/whole-session exports carry `pit_revision: 1` for the alternate route; absent or 0 uses the old right-side strip on playback. CLASSIC exports 0. Unknown pit revision rejected. Replay loader configures an isolated scene; service countdown/compound already exist in the pose data, so no breaking frame format change. Old archive interpretation is preserved, not retrofitted to the new garages. The two lanes share the same longitudinal coordinate; the archived x/z pose records actual route. Replay visuals and audio cannot modify live reservations/profile.

## 5. Rendering, HUD, sound and cost

Both CPU renderers use cached ribbon/wall/box geometry with range and camera culling. Cyan edges, painted timing stripe, 80/exit markers, numbered garage labels, highlighted player box. Full HUD map includes the branch; pit information remains in Compact. Service animation uses four short moving low-poly crew markers; higher profiles add heads and tool-arm strokes. Actual compound colour changes only when service commits. Wheels do not detach and crew are not full animated characters. While the selected TV target is servicing, the existing TV camera takes a close elevated pit shot; automatic director already scores service events. The same recorded service states support replay. Cached deterministic 0.20 s tool PCM chirp, played in phases for the focused car during the last 2.5 seconds of service; not a recorded or spatially mixed tool simulation. Mute/pause are respected. No new runtime dependencies.

![Actual TV service view](images/86_rc6_tv_service.png)

See [Performance](PERFORMANCE.md) for CPU benchmarks and [Testing](TESTING.md) for real simulation and regression results. Native FPS, user steering, high-density traffic, audio quality and executable/installer remain acceptance gates. Deferred: actual wheel removal, detailed pit crew, separate penalty engine, pit-entry/exit legality beyond existing route/contact checks, full pit priority rules and independent physical AI trajectory integration.
