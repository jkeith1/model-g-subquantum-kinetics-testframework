# Test 16 — does a 2D spot split, now that it's actually allowed to?

**Motivation.** A literature check turned up a published result: a single
localized spot in the plain Brusselator model fragments into four
daughters in 2D, which keep splitting until the domain fills with a
hexagonal lattice. Every 2D/3D/4D test this project has run (TEST_10,
TEST_11) used a radially-symmetric solver — coordinates that only let a
spot grow or shrink, never deform into two lobes. If Model G's spots do
what the plain Brusselator's do, those tests structurally could not have
shown it. This builds a genuine, unconstrained 2D Cartesian solver and
checks directly.

---

## 1. New solver, validated against the existing radial result

`modelg_2d.py`: true (x,y) grid, periodic, exact 2D-FFT diffusion, the
same validated ROS2 reaction step from `modelg_rosenbrock.py` (stacked
3×3 analytic solve), just reshaped onto a 2D array. No symmetry imposed
anywhere.

Seeded with the paper's own benchmarked 2D amplitudes (TEST_10, the
`const`-operator case: core X −13.6, core G −0.308), checked at several
resolutions against the known radial-solver value:

| N | dt | core X at t=5 | wall time |
|---|---|---|---|
| 128 | 0.0005 | −13.535 → −13.595 (converging) | slow (135s/5 units) |
| 96 | 0.001 | −13.556 | 33s/5 units |
| 64 | 0.001 | −13.614 | 14s/5 units |

Reference (radial solver, TEST_10): −13.564. N=96, dt=0.001 was used for
the actual test below — close enough to trust, fast enough to run long.

---

## 2. The benchmarked regime: no splitting

Seeded the known spot plus small random noise (σ=0.02, well above
floating-point roundoff, explicitly there to give any splitting
instability something to grow from), same parameters as the published
benchmark (a=14, b=29, g=0.1, dy=12 — i.e. the project's established,
paper-matched corner), tracked the number of distinct cores by
connected-component analysis, not just a single sampled point:

| t | cores | core X |
|---|---|---|
| 10 | 1 | −13.638 |
| 30 | 1 | −13.645 |
| 60 | 1 | −13.645 |
| 100 | 1 | −13.645 |
| 150 | 1 | −13.645 |

Flat, single core, for the entire run, noise and all. **In the specific
corner of parameter space this project has used throughout — the one that
matches the published 1D/2D benchmark — the spot does not self-replicate.**
It's a genuinely stable, radially symmetric attractor even when nothing
forces it to stay that way.

---

## 3. The plain Brusselator limit (k₋₂=0): inconclusive, not negative

Re-ran at k₋₂=0 (the literal Brusselator, the regime the published
self-replication result is actually about), same seed shape. Background
parameters weren't carefully re-matched here (k₅ was left at 1.0 rather
than recalibrated), so this run is a rough first look, not a controlled
test:

| t | min X (original spot) | max X (elsewhere in domain) |
|---|---|---|
| 10 | −12.79 | +8.33 |
| 50 | −12.96 | +8.04 |
| 120 | −12.96 | **+8.10 (slowly climbing)** |

The original spot stays put and roughly stable, but something elsewhere
in the domain is slowly, steadily growing (+8.03 → +8.10 over 70 time
units) rather than sitting flat the way the benchmarked-regime run did.
This could be the beginning of genuine new structure (consistent with the
published self-replication result), or it could be an artifact of an
improperly matched background (if the homogeneous state itself is weakly
unstable at this parameter choice, a Turing pattern would slowly grow
everywhere, unrelated to the seeded spot splitting). **This run doesn't
distinguish those two explanations and shouldn't be read as either a
confirmation or a refutation.**

---

## 4. Honest status

**Established:** this project's main working regime (the one matched to
the published 1D and 2D benchmarks) does not show self-replication over a
long run with explicit symmetry-breaking noise. The blind spot is closed
for that specific corner — the earlier radial-only tools weren't hiding
anything there.

**Not established either way:** whether Model G's plain-Brusselator limit
replicates the way the cited paper's Brusselator does. The one run here
is suggestive (something is growing) but wasn't set up carefully enough
to say what. A real answer needs: (a) the homogeneous steady state
re-verified as subcritical for the k₋₂=0 parameters actually used (not
assumed), (b) a longer run, (c) the same core-counting diagnostic used in
part 2, not just a min/max scan.

---

## 5. Files

- `modelg_2d.py` — genuine unconstrained 2D solver, validated against the
  existing radial-solver benchmark
- `replication_test.py` — seeds the known spot with symmetry-breaking
  noise, counts distinct cores over time via connected-component analysis

---

## 6. Next

1. Redo the k₋₂=0 run properly: verify subcriticality first, use the
   core-counting diagnostic, run long enough to see whether the growing
   region becomes a real second core or just saturates as background
   texture.
2. If it does replicate at k₋₂=0 but not at k₋₂=0.1 (this project's usual
   corner), that would itself be a clean, interesting result: it would
   mean the k₋₂ feedback — already shown to reduce soliton amplitude in
   every 1D test — also suppresses self-replication, consistent with
   k₋₂'s role throughout this whole project as a stabilizing drain on X.
3. The other three items from the last menu (shadow-system reduction for
   large D_G; the close-range annihilation-vs-merge threshold; a direct
   search for a drift bifurcation) are still queued, not started.
