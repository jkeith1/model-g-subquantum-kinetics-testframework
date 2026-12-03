# Test 27 — the creation burst, in genuine 3D, painted

TEST_26 found the supercritical corner's "particle creation" is one
synchronized, whole-domain event (0→81 components in 2D in two time
units), not a steady trickle — but that was 2D. This builds a genuine 3D
solver and reruns it, then renders the real field as a volumetric
painting rather than a plot, as asked.

## The solver

`modelg_3d.py` extends the already-validated 2D solver (TEST_16/23's
exact-FFT-diffusion + analytic ROS2 reaction step) to a third dimension —
no new physics, no imposed symmetry, same equations.

## The run

Same corner as TEST_26 (A=14, frac=1.05×B_crit=30.044, k₋₂=0.1, k5=0.9,
D_Y=12), N=32³, L=32, dt=0.002, from flat background plus only ambient
noise (1e⁻⁴), no deliberate seed, run to t=85, with field snapshots saved
every 2 time units.

## What happened — the 2D finding, confirmed and sharper in 3D

| t | components | max(pX) |
|---|---|---|
| 56 | 0 | 0.61 |
| 57 | 0 | 0.79 |
| 58 | 7 | 1.24 |
| 59 | 12 | 1.65 |
| **60** | **77** | 2.36 |
| **61** | **371** | 2.97 |
| **62** | **451** | 3.66 |
| 63 | 322 | 4.32 |
| 65 | 43 | 5.64 |
| 68 | 6 | 6.42 |
| 71 | 1 | 6.53 |
| 85 | 1 | 6.61 |

The whole 32³ volume went from 0 to **451 separate structures in four
time units** (t=58→62) — an even sharper, more dramatic version of 2D's
synchronized burst, simply because a volume has more independent
nucleation sites than an area. Then the same competitive coarsening seen
in 2D cuts it down, faster and further: 451 → 1 survivor by t≈71, stable
through t=85. **The 2D finding holds, more so, in the physically relevant
3D case.**

One detail worth flagging honestly: this corner's actual structures sit
in a **negative** field well (minimum reaches −14.3), not a positive
peak — consistent with TEST_23's pair/triple tests, which also measured
negative core values (−13.34) in this same corner. The positive values
(max ≈6.6) are the shallower halo around each well, not the core.

## The painted rendering

Published as an interactive artifact: a volumetric point-cloud scrub
through the real snapshots (t=0 to 85), styled as a painting rather than
a scientific scatter plot — deep ember for the negative wells (the real
substance of each structure), cool violet for the positive halo, additive
glow blending, a slow ambient camera drift, a scrubber/play transport
reading the actual component count and peak/well values at each frame
live. Nothing in it is invented: every point's position and color comes
directly from the simulated field; the only artistic choice is the color
mapping and the glow-sprite rendering style.

## Honest status

- **3D confirms 2D**: creation here is a single synchronized event
  followed by coarsening, not a trickle — now shown in the physically
  relevant dimensionality, not just a 2D stand-in.
- **Scope limit, stated plainly**: one run, one corner, one noise seed,
  modest resolution (32³, dx=1.0) for tractability. Not a sweep.
- **The rendering is real data, painted** — a sparse, per-frame
  magnitude-ranked subset of points (capped at 6000/frame for legibility
  and file size) rather than every grid point, so very faint early frames
  show their true faint noise and the dense burst frames stay readable
  instead of a solid cube.

## Addendum — the rows, columns, and diagonals visible in the rendering

Looking at the painted result, the settled lattice shows clear row/
column/diagonal order that persists under rotation — not noise lining up
by coincidence, a real lattice. Checked what's driving it rather than
just describing it:

- The 3D Fourier spectrum of the settled field is dominated by a narrow
  band of wavevectors, all with |k| ≈ 2.03–2.16 (wavelength ≈3 grid
  units) — a single, well-defined critical wavelength, the standard
  signature of a Turing instability's fastest-growing mode. That part is
  real, repeatable physics.
- Reran the identical setup with two different noise seeds. Both landed
  on the same wavelength, but **different specific directions**: the
  original run locked onto (9,3,−5), seed 7 onto (3,−2,10), seed 99 onto
  (2,−9,5) and (0,0,11). Orientation is nucleation-dependent — set by
  which random fluctuation got a head start — not a fixed preference of
  the medium, exactly like a real crystal grown from a supersaturated
  solution: the lattice spacing is physics, the orientation is which seed
  site won.
- One real caveat: only ~1200 of the 32,768 representable directions on
  this 32³ periodic grid land near that critical wavelength at all, and
  because the box is a periodic *cube*, those 1200 aren't spread evenly
  over all directions — the cube's own symmetry makes certain oblique and
  axis-aligned directions numerically over-represented. So the box acts a
  little like a mold with preferred facets: the wavelength and the
  seed-dependence are real, but the exact set of directions available to
  lock onto is mildly biased toward the cube's own symmetry axes, not a
  perfectly free choice of any direction in space.

## Files

- `modelg_3d.py` — the 3D solver
- `creation_3d.py` — the run + component counter
- `creation_3d_log.json` — the (t, components, max) trace
- `extract_3d_points.py` — sparsifies the raw snapshots for the painting
- the painted artifact itself contains `field_frames.json`, the full
  sparse per-frame point data
