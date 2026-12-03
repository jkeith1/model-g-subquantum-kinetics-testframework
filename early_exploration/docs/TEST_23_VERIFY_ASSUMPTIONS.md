# Test 23 — actually testing the 3D map's two assumptions

The 3D map (TEST_22) extrapolated two assumptions that were never
checked: isotropy (interaction depends only on distance, not direction)
and pairwise additivity (no three-body effects). This runs the real
test, in genuine 2D, using the already-validated non-symmetric solver
(`modelg_2d.py`) and the known soliton profile from TEST_10/16.

**One honest limitation up front**: this had to run in the paper-
benchmarked corner (A=14, B=29, D_Y=12), not the corner that actually
supplies the map's numbers (A=0.5, D_Y=50, where 62.5/42/30/70 were
measured). No validated 2D soliton has ever been grown in that other
corner — building one from scratch was the costlier, riskier path (see
TEST_21 on how slow/uncertain that kind of nucleation can be). So this
tests whether the *modeling strategy* (isotropy, additivity) is sound in
a real 2D field, not whether the map's specific numbers are exactly
right. That distinction matters and is kept visible below.

## What happened first: a discovery, not the planned result

The first few separations tested (r=4, 6, 8, all at angle 0) didn't
cleanly merge, annihilate, or survive as two. They triggered a **full
self-replication cascade** — 70, 74, and 37 cores respectively by
t=120, filling the domain with a lattice. A single raw seed placed alone
was checked as a control and stayed at 1 core (confirmed not a seeding
artifact) — this is a genuine effect of the two solitons overlapping too
closely, not noise.

This directly follows up TEST_16, which found this corner's single,
*already-settled* soliton does **not** spontaneously split under small
noise. The two aren't in conflict: a converged spot sitting at a true
local minimum is stable to small perturbations, but two freshly-seeded,
unconverged, strongly-overlapping profiles are a much larger disturbance
— large enough, it turns out, to tip the medium into the same cascading
instability the plain-Brusselator literature describes. **Self-
replication is real in this corner; it just needs a bigger push than
ambient noise provides.**

## The actual isotropy/additivity test, once past that cascade zone

The cascade stopped appearing cleanly between r=8 and r=10 — at r=10
and beyond, exactly two cores survive, each sitting almost exactly where
it was seeded (no measurable restoring force out to r=20, within T=120).

**Isotropy**, tested at the cascade boundary (r=8) and just past it
(r=10, 12), comparing angle 0° against angle 45°:

| r | angle 0° | angle 45° |
|---|---|---|
| 8 | cascade (37 cores) | cascade (55 cores) |
| 10 | survives, 2 cores | survives, 2 cores |
| 12 | survives, 2 cores | survives, 2 cores |

Same outcome at every separation tested, both angles. **Isotropy holds**,
at least for this coarse (cascade vs. survive) classification — the two
angles' core amplitudes differed slightly (-13.34 to -13.36 at 0° vs.
-12.95 at 45°), which could be a genuine small directional effect of the
square grid, or simply incomplete settling in the time allowed; not
resolved either way, and small next to the clean qualitative match.

**Additivity**, tested with three solitons in an equilateral triangle,
side length 12 (the "survives, no force" separation for an isolated
pair): all three survived as distinct cores, core value -13.340 — close
to the isolated-pair value at the same separation (-13.339 at angle 0).
**Additivity holds**, at least at this one tested configuration: adding
a third body at a distance where pairs don't interact didn't change
anything a simple pairwise sum wouldn't have predicted.

## Honest status

- **Isotropy: supported** by direct 2D measurement at two separations
  and two angles, not assumed.
- **Additivity: supported** by one real three-body test, not assumed.
- **A real limitation found that the map's simple rule set doesn't
  capture**: close range isn't just "merge or annihilate" in true 2D —
  there's a third outcome (cascading self-replication) the 1D-line
  measurements never could have shown, because a 1D line has no room
  for a spot to split sideways.
- **Scope, stated plainly**: both checks used a different parameter
  corner than the one supplying the map's actual numbers. This is
  evidence the general approach is reasonable, not a re-derivation of
  62.5/42/30/70 themselves.

## Files

- `pair2d_scan.py` — places two solitons at a separation and angle,
  classifies the outcome by connected-component core count
- `pair2d_sweep.py` / `pair2d_angle45.py` — the separation and angle
  sweeps
- `triple2d_test.py` — the three-body equilateral-triangle additivity
  check
