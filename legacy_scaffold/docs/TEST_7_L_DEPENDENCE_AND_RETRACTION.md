# Test 7 — L dependence, and a retraction of the existence-window result

**The "k₋₂ extends the soliton existence window" result is withdrawn.** It was a
nucleation artifact. This document is mostly a record of how the error was found,
because the failure mode is the same one that has recurred throughout this
project.

---

## 1. The claim under test

Last round produced this table (periodic, L=128, quench to frac·B_c, judged at
t≈200–250):

| k₋₂ | 0.80 | 0.88 | 0.94 |
|---|---|---|---|
| 0.0 | dead | dead | 2.574 |
| 0.1 | dead | 2.108 | 2.517 |
| 0.3 | dead | 1.942 | — |
| 1.0 | dead | 1.687 | — |

Read as: k₋₂ > 0 moves the lower edge of the existence window from (0.88, 0.94)
down to (0.80, 0.88). It was flagged as provisional pending an L sweep.

---

## 2. Three confounds, found in sequence

**Confound 1 — seed-to-domain ratio.** The first L sweep held the seed envelope
fixed at width 30 while varying L from 64 to 256. At L=64 a Gaussian of width 30
covers half the box and is not a localized seed at all. "L dependence" and
"env/L" were entangled.

**Confound 2 — transients.** Fixing the seed to an identical *physical* profile
across all L gave non-monotonic results: L=48 survived at frac=0.94, L=64 died.
Non-monotonicity in a smooth problem is a tell. Near the window edge the decay is
slow, so a binary survive/die judgement at a fixed T=220 measures a transient,
not a steady state.

**Confound 3 — sub-critical nucleus.** Re-judging with long runs (t=2000) showed
*everything* dead, including cases that had shown peak φ_X = 2.37 at t=220:

| frac | t=100 | t=400 | t=900 | t=1500 | t=2000 |
|---|---|---|---|---|---|
| 0.82 | 4.41e-09 | 5.57e-17 | 5.53e-17 | 5.57e-17 | 5.53e-17 |

| L | frac | t=200 | t=700 | t=1500 | verdict |
|---|---|---|---|---|---|
| 128 | 0.88 | 1.52e-12 | −2.80e-17 | −2.80e-17 | dead |
| 128 | 0.94 | 4.80e-08 | 5.99e-16 | 5.99e-16 | dead |
| 256 | 0.88 | 8.31e-13 | −2.80e-17 | −2.80e-17 | dead |
| 256 | 0.94 | 4.78e-08 | 6.13e-16 | 6.13e-16 | dead |

The cause: the envelope width used in these sweeps (12, and earlier 30) is far
below the **critical nucleus of ~55–60** measured in TEST_1 §4. Every seed in the
L sweep was a sub-critical nucleus and was always going to decay. The apparent
"survivals" at short times were slow decay.

---

## 3. The corrected measurement

Seed above the nucleus (flat-top, half-width 60), domain 8.5× the nucleus
(L=512, N=2048, dx=0.25), dt=0.01, long run:

| k₋₂ | frac | t=100 | t=400 | t=1000 | t=1800 | verdict |
|---|---|---|---|---|---|---|
| 0.0 | 0.88 | 2.223 | 2.247 | 2.272 | 2.296 | **alive**, slowly growing, 3 peaks |

**At k₋₂ = 0 the structure survives at frac = 0.88.** The original table says it
dies there. The table is wrong.

The slow growth (1.010× per 800 time units) indicates a front creeping outward
rather than a pinned localized state — consistent with TEST_1's finding that
pinning occupies a narrow band inside the bistable window.

---

## 4. What this leaves standing

**Withdrawn:** the entire existence-window table and the claim that k₋₂ extends
the window. It measured nucleation, not existence, at a seed size below
threshold.

**Still standing:** peak amplitude declines monotonically with k₋₂. This has now
appeared in four independent settings (TEST_2's 54-point periodic slice, the
Dirichlet supercritical runs, the subcritical Dirichlet runs, and the window
table's 0.88 column: 2.108 → 1.942 → 1.687). It is the one k₋₂ result that has
survived every correction.

**Unresolved:** whether L matters at all for the existence boundary. The sweep
never produced a usable measurement, so this is still open — it was not answered,
only shown to have been asked badly.

---

## 5. The recurring failure

This is the fourth time in this project that a transient has been read as a
converged state:

1. the original work's "pattern formation confirmed"
2. my hysteresis sweep's bistable window (critical slowing down)
3. the Dirichlet "divergence with dt" (under-resolution)
4. this existence-window table

And the second time a seeding choice silently decided the outcome (the first was
the donor Y₀ mismatch in TEST_4 §5).

Two rules that would have caught all of them, and which should be applied
mechanically rather than when convenient:

- **Never judge survival at a fixed finite time.** Track the quantity until it
  plateaus or reaches machine zero. If it has not done one of those, there is no
  result yet.
- **Check the seed against the known critical nucleus before running a sweep.**
  The nucleus size was measured in TEST_1 and recorded in the project README. It
  was then ignored in a sweep whose entire content was nucleation.

The second is the more embarrassing: the number needed to design the experiment
correctly was already written down in this project's own documentation.

---

## 6. Next

1. **Redo the existence window properly.** Seed half-width ≥ 60, L ≥ 512, judged
   by plateau rather than fixed-time survival, for k₋₂ ∈ {0, 0.1, 1.0} and
   frac ∈ {0.70, 0.80, 0.88, 0.94}. This is roughly 12 long runs — a few minutes
   each, so it needs to be run as a batch job rather than interactively.
2. **Then** the L sweep, on top of a design that is known to measure existence.
3. The TEST_6 open items remain untouched: confirm the mass definition in the
   source, complete the subcritical k₋₂ core/halo scan, and refine dt/dx on the
   subcritical isolated soliton.
