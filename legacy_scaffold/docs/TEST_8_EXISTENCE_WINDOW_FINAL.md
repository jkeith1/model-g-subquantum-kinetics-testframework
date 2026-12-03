# Test 8 — The existence window, properly measured

Twelve long runs, designed against every failure mode identified in TEST_7.
This supersedes the withdrawn table in that document.

---

## 1. Design

| choice | value | why |
|---|---|---|
| seed | flat-top, half-width 60 | **above** the critical nucleus (~55–60, TEST_1). TEST_7's seeds were 12–30 and were all sub-critical. |
| domain | L = 512, N = 2048, dx = 0.25 | 8.5× the nucleus, so the box is not the constraint |
| time step | dt = 0.01, ROS2 | stable; validated against the dispersion relation to 0.02% |
| verdict | plateau or machine zero | **never** amplitude at a fixed time. This is the error that produced four previous retractions. |
| max time | t = 2000, checked every 100 | early exit when unambiguous |
| donor | one per k₋₂, cached to disk | identical physical seed across all quench depths |

Run as a checkpointed batch (`window_batch.py`), resumable, results appended to
`WINDOW_RESULTS.json` with the full amplitude trajectory for every cell.

---

## 2. Result

Peak φ_X after quench to frac·B_c; DEAD = decayed to machine zero.

| k₋₂ | 0.70 | 0.80 | 0.88 | 0.94 |
|---|---|---|---|---|
| 0.0 | DEAD | DEAD | 2.2862 | 2.6921 |
| 0.1 | DEAD | DEAD | 2.2215 | 2.6252 |
| 1.0 | DEAD | DEAD | 1.6354 | 2.0655 |

All DEAD cells reached machine zero (1e-13 to 1e-17) by t = 100–300. All
surviving cells plateaued by t ≈ 1600–1800.

### The existence window does not depend on k₋₂

The lower edge lies between 0.80 and 0.88 of B_c for **every** k₋₂ tested, across
a factor of ten in the parameter. There is no shift.

**TEST_7's claim that k₋₂ extends the window is withdrawn and now definitively
refuted**, not merely suspect. It was an artifact of seeding below the critical
nucleus, which made small-k₋₂ cases appear to die.

### Amplitude does depend on k₋₂

| quench depth | k₋₂=0 | k₋₂=0.1 | k₋₂=1.0 | change |
|---|---|---|---|---|
| 0.88 | 2.2862 | 2.2215 | 1.6354 | −28.5% |
| 0.94 | 2.6921 | 2.6252 | 2.0655 | −23.3% |

Monotonic decline, consistent at both depths.

**This is now the only k₋₂ result in the project that has survived every
correction.** It has appeared in five independent settings: the 54-point periodic
slice (TEST_2), the supercritical Dirichlet runs, the subcritical Dirichlet runs,
TEST_7's window table, and this one. It describes amplitude — not mass, not
existence.

---

## 3. One label corrected

The k₋₂=1.0, frac=0.88 cell was reported "still-changing" at t=2000. Checking its
trajectory against the others:

| cell | late-time d(ln a)/dt |
|---|---|
| k₋₂=0, frac=0.88 | +1.079e-05 |
| k₋₂=0, frac=0.94 | +1.101e-05 |
| k₋₂=0.1, frac=0.88 | +1.334e-05 |
| k₋₂=0.1, frac=0.94 | +1.211e-05 |
| k₋₂=1.0, frac=0.94 | +1.480e-05 |
| **k₋₂=1.0, frac=0.88** | **+1.468e-05** |

It is in the same state as the cells called PLATEAU; the 0.3%-over-300-time-units
threshold simply did not trip for it. A labelling artifact, not a physical
difference. It is alive.

### None of these states is actually pinned

Every surviving cell has a small *positive* late-time rate, ~1.1–1.5e-5 per time
unit. They are not stationary localized states — they are fronts expanding very
slowly, each carrying 3 peaks at t ≈ 1800.

This is consistent with TEST_1's finding that the pinning band (where front
velocity is exactly zero) occupies a narrow range inside the bistable window, and
none of the four quench depths sampled here lands in it.

**So "the existence window" as measured here is the range where a localized
structure persists and grows, not where it is pinned.** Locating the pinning band
requires finer resolution in frac, and is the natural next measurement.

---

## 4. Status of the k₋₂ question

| claim | status |
|---|---|
| k₋₂ creates particle mass (TEST_5) | withdrawn — measured wall artifacts |
| k₋₂ extends the existence window (TEST_7) | **refuted** — nucleation artifact |
| k₋₂ reduces soliton amplitude | **holds**, five independent settings |
| k₋₂ builds a G core-and-halo structure of zero net integral (TEST_6) | holds |

Against LaViolette's statement that k₋₂ is "set sufficiently large as to produce
a feedback that allows this system to generate localized dissipative space
structures": in this parameter region, localized structures exist at k₋₂ = 0 and
over the same range of subcriticality regardless of k₋₂. The feedback is not what
permits them. What it does is build the φ_G structure around them — which, if φ_G
is the gravitational potential, is arguably the more relevant claim, and is not
what the sentence says.

---

## 5. Files

- `window_batch.py` — the batch job, checkpointed and resumable
- `WINDOW_RESULTS.json` — all 12 runs with full amplitude trajectories

---

## 6. Next

1. **Locate the pinning band.** Scan frac finely between 0.82 and 0.94 and find
   where the late-time rate crosses zero. That is where genuinely stationary
   solitons live, and no measurement so far has been inside it.
2. **Then re-measure the φ_G core-and-halo structure there**, on a pinned state
   rather than an expanding front.
3. TEST_6's open items are unchanged: confirm the mass definition at the source,
   and refine dt/dx on the subcritical isolated soliton.
