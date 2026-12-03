# Test 26 — can Model G "continuously create" particles, as steady-state cosmology needs?

**The actual question.** LaViolette's subquantum kinetics is built to support
a steady-state alternative to the Big Bang: matter is continuously created
from the subquantum medium rather than all at once, long ago. In Model G
terms, that requires new particle-like structures to keep appearing, one
at a time, out of what is otherwise an already-formed, quiescent
background — forever, not just once.

This project already has two facts bearing directly on this, from well
before this test:
- a new soliton needs a seed **above a measured critical-nucleus size**
  (~55–60 units wide) to form in the established (subcritical) corner —
  a real activation barrier (noted as a standing trap in this project's
  own cliff notes).
- the paper corner (A=14) is **supercritical**: below B_crit=30.044
  everything decays to flat; above it, a pattern grows directly from the
  flat state (TEST_21, measured in 1D).

Those two facts, on their own, already predict the answer below. This
test runs the two checks that actually confirm it rather than leaving it
inferred.

## Test 1 — subcritical corner: does noise alone ever nucleate anything?

Ran the established corner (frac=0.85, comfortably inside the window
where real solitons exist) from the flat background plus only ambient
noise (1e-4, the same scale used throughout this project to perturb an
already-settled soliton — not an artificially large seed), no deliberate
seed, for 4000 time units, N=8000, L=2000.

**Result: zero.** The noise decayed to float round-off (5.57×10⁻¹⁷) within
the first checkpoint and stayed there, unchanged to 5 significant figures,
for the entire 4000-unit run. No peak ever formed.

| t | peaks | max(pX) |
|---|---|---|
| 200 | 0 | 5.574×10⁻¹⁷ |
| 2000 | 0 | 5.575×10⁻¹⁷ |
| 4000 | 0 | 5.572×10⁻¹⁷ |

This directly confirms the critical-nucleus barrier is large enough that
no realistic ambient fluctuation gets anywhere close to crossing it. In
this regime, Model G's background is simply inert — nothing is ever
spontaneously created from it.

## Test 2 — supercritical corner (2D): a trickle, or one global event?

Ran the paper corner's 2D solver, frac=1.05 (just above B_crit), N=160,
L=60, from flat plus the same tiny ambient noise, no seed — asking
whether new structures appear gradually, one at a time (what continuous
creation needs), or all together (a one-time phase transition, which it
doesn't).

The noise grew exactly as linear instability theory predicts — smooth
exponential growth, amplitude doubling roughly every 1–2 time units, with
**zero detected components for the first 64 time units** (nothing crosses
the detection threshold because nothing has grown large enough yet):

| t | components | max(pX) |
|---|---|---|
| 60 | 0 | 0.467 |
| 64 | 0 | 0.916 |
| **65** | **3** | 1.199 |
| **66** | **26** | 1.795 |
| **67** | **81** | 3.391 |
| 68 | 54 | 4.838 |
| 70 | 61 | 5.570 |
| 72 | 14 | 5.762 |
| 74 | 1 | 6.038 |
| 95 | 1 | 6.067 |

**The entire domain crossed from "nothing" to 81 separate components in
two time units (t=65→67)** — a synchronized, system-wide event, not a
trickle. What follows (81 → 54 → 61 → 36 → 14 → 9 → 1) is competitive
coarsening: the many simultaneously-nucleated spots merge and compete
until a single structure survives, settling to a stable amplitude (≈6.07,
consistent with TEST_21's own 1D amplitude measurements at similar frac)
by t≈80 and staying there through t=95.

## Honest status

- **Test 1 is airtight within its own scope**: a real, measured activation
  barrier makes spontaneous creation from ambient noise impossible in the
  subcritical corner, confirmed directly rather than just inferred from
  the critical-nucleus number.
- **Test 2 is clear on its central question**: when the background truly
  is unstable, Model G's own linear instability mechanism creates
  structure as one synchronized, whole-domain event, then *reduces* the
  count through coarsening — the opposite of an ongoing, one-at-a-time
  trickle into an already-settled population.
- **Taken together with TEST_25**: Model G has exactly two regimes —
  stable (nothing is ever created) and unstable (everything is created
  at once, then thins out) — with no regime found that produces a slow,
  steady drip of new isolated particles into an otherwise-already-formed,
  static background. That is the specific thing continuous-creation
  cosmology needs, and it's not what these equations do, in either regime
  tested.
- **Scope limit, stated plainly**: this tested one corner of each type,
  not an exhaustive sweep of all possible parameter corners. It's possible
  some other region of the parameter space behaves differently; nothing
  found so far in this project (24 tests across several very different
  corners) suggests one would.

## Files

- `creation_test.py` — both tests (1D subcritical, 2D supercritical)
- `creation_test_results.json` — raw (t, count, max-value) logs for both
