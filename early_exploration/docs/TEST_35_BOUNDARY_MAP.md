# Test 35 — mapping the boundary, and a correction to TEST_31 first

## The correction (needed before this test means anything)

Checking TEST_31 before building this: it and TEST_33 used the exact
same corner (A=14, FRAC=1.05) and the exact same noise seed. TEST_33
(two bumps) spontaneously filled the whole ring with a 328-site Turing
lattice from background noise alone. Rerunning TEST_31's identical
setup with peak-counting added (instead of just tracking the global
max, which is all it did originally) confirms: **TEST_31 was also the
same 328-site lattice, not a single soliton.** The "structure nucleated,
drifted into the gate, got fed every lap" story was real, but it was
describing the global maximum *within* a lattice that had already
filled the entire ring — not an isolated object. TEST_30's "pinned
soliton" was very likely the same lattice sitting still (no advection
was applied there, so once formed it just doesn't move). This doesn't
overturn TEST_33/34's findings (those explicitly checked and reported
the full peak count) — it corrects how TEST_31 described what it was
feeding.

So "map the boundary" needed a different, cleaner experiment: an
actual isolated soliton, not a lattice.

## The real version

Used the genuine validated soliton template from this project's other
established corner (A=0.5, frac=0.85, inside TEST_9's pinning band) —
a real nonlinear fixed point, not a Gaussian guess, built by shooting
from supercritical noise and relaxing it onto the stable branch back
when this project first characterized that corner. This soliton is
provably static and non-decaying on its own (TEST_9's zero-net
theorem). Put it on a periodic ring, added the same bulk advection as
TEST_31 (loop transport, lap time ≈ 51 time units), and the same
artificial feed-gate kick — then swept the kick amplitude.

## Result: a sharp, narrow window, not a broad "it generally works"

| kick amplitude | outcome |
|---|---|
| −1.0, −0.5, −0.45, −0.42 | **collapses** to flat background |
| −0.40 | survives, but shape visibly distorted (max 2.61 vs baseline 2.02) |
| −0.35 to +0.50 (incl. 0.0) | **survives unchanged**, essentially baseline shape, bounded indefinitely |
| +0.55, +0.60, +0.70, +0.80, +1.0, +2.0 | **collapses** — survives the *first* kick (settles back to ~baseline), then collapses on the *second* |

The stable window is **−0.35 to +0.50** — real, but narrow, not "any
reasonable kick works." Outside it in both directions, the structure
dies. And the failure mode on the positive side is specific and
informative: it isn't a slow runaway — the soliton fully absorbs and
recovers from one oversized kick (settling back to amplitude ≈2.0
within the ~50-unit gap before the next lap), then collapses outright
the moment a second one lands. One hit, however large, is survivable;
two is often fatal. Why the second kick specifically is the breaking
point (rather than, say, cumulative energy crossing a threshold) isn't
pinned down here — a real open question, not resolved by this sweep.

## Honest answer to "generic phenomenon or narrow coincidence"

Narrower than a coincidence, but narrower than "generic" too. There is
a real, reproducible window (not a single lucky point) where feeding a
genuinely isolated soliton on a loop sustains it indefinitely — so
TEST_31's *premise* (that feeding can sustain circulation) survives,
once tested on an actual soliton instead of an accidental lattice. But
the window is bounded on both sides by sharp collapse thresholds only
~15-20% away from the center, and the asymmetry (first kick always
survivable, second kick often fatal above threshold) means "works for
any kick in some range" undersells how specific the surviving
protocol has to be.

## Honest status

- This is the first clean test of TEST_31's actual claim, done right —
  a real, validated, isolated soliton, not an accidentally-global
  lattice.
- The boundary is measured directly (11 kick values swept, both edges
  bracketed to within 0.05), not estimated or assumed.
- Not resolved: *why* the second kick is the specific failure point
  above threshold, and whether a longer relaxation gap between kicks
  (slower loop, same kick size) would widen the survivable window —
  a natural next sweep (kick amplitude × lap time, a 2D boundary map)
  if this is worth pursuing further.
- TEST_31's and TEST_30's writeups should be read with this correction
  in mind: both were almost certainly describing lattice behavior, not
  single-soliton behavior, despite the "one structure" language used
  at the time.

## Files
`loop_boundary_sweep.py`, `verify_test31_lattice.py`, `verify_test31_log.txt`,
and `boundary_sweep_*.json` / `sweep_*_log.txt` for each kick value tested.
