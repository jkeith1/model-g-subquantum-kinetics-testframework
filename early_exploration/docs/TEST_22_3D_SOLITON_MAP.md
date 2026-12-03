# Test 22 — a 3D map, built honestly as an extrapolation

**What was asked:** take the fact that these solitons sit at fixed
positions and that this project has a way to measure that position, and
build a 3D map of many of them using this framework.

**What this actually is, stated plainly up front:** not a new PDE run.
Every other test in this project measured real Model G behavior by
solving the equations. A true 3D run with many interacting solitons
would be far more expensive than anything run so far (TEST_16's single
2D solver already took ~33s per 5 time units at modest resolution; many
solitons in true 3D, long enough to reach equilibrium, is a different
order of cost entirely). So this builds a map from the **rules already
measured** — on a 1D line, pairwise — extended to 3D and to many bodies
under two explicit, stated assumptions:

1. **Isotropy** — the interaction depends only on separation distance,
   not direction. Plausible (nothing in the equations is directional),
   never independently checked in a true 2D/3D field.
2. **Pairwise additivity** — the force on each soliton is just the sum
   of its interactions with every other one, no three-body effects.
   Also never checked; a real three-soliton PDE run could show this
   is wrong.

## The rules actually used, and where each one came from

| Rule | Value | Source |
|---|---|---|
| Stable pair separation | 62.5 | TEST_12 |
| No detectable force past | ~70 | TEST_12 |
| Merge below | 42 | TEST_18 |
| Annihilate below | 30 | TEST_18 |
| Dynamics | overdamped (no inertia) | TEST_15 |

The overdamped dynamics is the one piece that isn't a free choice: TEST_15
directly showed these solitons have no momentum, so modeling many of them
with Newtonian (F=ma) dynamics would contradict the project's own finding.
Overdamped relaxation (velocity proportional to force) is what that
result actually implies for an N-body extension.

The spring stiffness and mobility constant are **not** measured — chosen
only to make the relaxation numerically stable and legible. Only the
equilibrium location (62.5), the cutoff range (~70), and the two
merge/annihilate thresholds come from real measurements.

## What it shows

Starting 40 solitons at random positions in a 300×300×300 box and
relaxing: 11 were lost (merged or annihilated) in the first ~100 steps,
then the system settled into a stable configuration of 29, with no
further events for the rest of the run. Several nearest-neighbor pairs
landed exactly at the measured 62.5 equilibrium separation — the
extrapolated rule reproducing its own input, as it should, but confirming
the proxy is at least internally consistent before trusting anything
about its 3D structure.

## Delivered as an interactive artifact

Built as a rotatable 3D scene rather than a static image: drag to orbit,
scroll to zoom, hover any soliton for its position and merge history, and
re-scatter/re-run the relaxation live to watch mergers and annihilations
happen. The legend panel in the artifact itself repeats the assumptions
above — it's part of the page, not just this document, so anyone looking
at the map sees the caveat with it.

## Honest status

This is a visualization of what the **measured rules predict** if taken
at face value into 3D and many bodies — not a new finding about Model G
itself. If anyone wants to know whether this map is actually right (not
just internally consistent), the real next step is the expensive one:
run an actual 3-or-more-soliton 3D PDE simulation and check whether the
isotropy and pairwise-additivity assumptions hold. This map doesn't
replace that — it's a sketch of what such a run would probably look
like if those two assumptions turn out to be fine.

## Files

- `nbody_3d.py` — the Python version of the same extrapolated relaxation
  (used to validate the behavior before building the interactive page)
- the published artifact contains the full interactive version, in
  JavaScript, with the identical rules
