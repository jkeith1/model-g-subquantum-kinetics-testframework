# Test 20 — the actual drift-bifurcation knob: still no motion

**Why this one's different from TEST_19.** The user pushed back on a real
point: the textbook soliton definition (nonlinearity exactly balancing
*dispersion*) inherently requires motion — it's a traveling-wave balance,
not a standing one. Model G has no dispersion term at all (it's reaction-
diffusion, purely dissipative), so its stable bumps are "dissipative
solitons" in the sense used by the gas-discharge/plasma-filament
literature (Purwins), where standing still is the default and motion
requires a specific instability — a drift bifurcation. TEST_19 searched
for that by varying `frac` (this project's usual knob) and found nothing.
But the literature actually ties drift bifurcations to a different
parameter: the **diffusion-length ratio** between the fast, long-range
species and the activator — here, D_Y vs D_X. That's the knob TEST_19
never touched. This test touches it.

## Method

The soliton's shape depends on D_Y, so a template built at D_Y=50 can't
just be dropped into a different D_Y and expected to still be the right
profile. Used **continuation**: step D_Y in small increments, each time
starting from the previous step's own converged profile (not regrown
from noise), let it re-settle, then run an extended unforced window with
tiny generic noise and fit a drift velocity — same diagnostic as TEST_19,
now as a function of D_Y. A, B, k1, k3, k5, k₋₂ held fixed throughout;
only D_Y moves.

## Results

**Decreasing D_Y from 50:**

| D_Y | amplitude | drift v |
|---|---|---|
| 50 (start) | 2.041 | 0 |
| 48 | 1.947 | 0 |
| 46 | 1.850 | 0 |
| 44 | 1.747 | 0 |
| 42 | 1.672 | 0 |
| 41.5 | 1.540 | 0 |
| **41.0** | **decayed** | — |

**Increasing D_Y from 50:**

| D_Y | amplitude | drift v |
|---|---|---|
| 55 | 2.258 | 0 |
| 60 | 2.458 | 0 |
| 70 | 2.820 | 0 |
| 90 | 3.437 | 0 |
| 120 | 4.194 | 0 |
| 140 | 4.623 | 0 |

Zero drift velocity, to the precision this measurement can detect, at
every single point on both sides of the baseline. The amplitude trends
are the real story instead: it climbs steadily and apparently without
bound as D_Y increases (checked out to 140, 7x D_X, with no sign of
leveling off or any other transition), and falls smoothly toward zero as
D_Y decreases, vanishing somewhere between 41.0 and 41.5.

## A genuine new boundary, with a different character than TEST_17's

TEST_17 found a *sharp* existence cutoff in D_G (soliton holds ~90% of
its amplitude right up to the edge, then collapses completely within a
span of 5). This D_Y boundary is the opposite shape: the amplitude fades
smoothly and continuously toward zero as D_Y approaches ~41 from above
(2.04 → 1.95 → 1.85 → 1.75 → 1.67 → 1.54 → 0), consistent with a standard
continuous (soft) extinction rather than a jump. Two different diffusion
constants, two different ways for the soliton to stop existing — one
abrupt, one gradual — which is itself worth knowing if anyone later tries
to build a general theory of when these structures exist at all.

## Honest status

**Still no drift bifurcation found**, now having checked the specific
knob the literature actually points to, across a wide range on both
sides of this project's baseline (D_Y from 41.5 to 140, against a
baseline of 50) — a much more serious attempt than TEST_19's frac scan,
and it still comes up empty. Combined with TEST_15 (no inertia) and
TEST_19 (no drift via frac), the honest summary is: **in the parameter
corner this entire project has used, these solitons do not travel under
any mechanism tried so far** — not a kick, not frac, not the diffusion
ratio. That's three independent negative results on the same question,
which is meaningfully stronger than one.

**What's left, if this is worth continuing**: a genuinely different
parameter corner (not a variation on this one — everything tested so far
descends from the same single starting point), or the remaining untested
knob, k₋₂ itself (the parameter that distinguishes Model G from the plain
Brusselator, never varied in any drift search). Neither is guaranteed to
find anything; this project has now spent three tests looking for
translational motion in this family of solutions and found none.

## Files

- `drift_DY_continuation.py` — continuation engine + downward sweep
- `drift_DY_up.py` — upward sweep, reusing the same engine
- `drift_DY_narrow.py` — brackets the low-D_Y extinction point
