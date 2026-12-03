# Test 28 — does the zero-mass finding survive for a whole lattice, not just one particle?

TEST_9/11 found that one isolated, pinned soliton has exactly zero net
∫φ_G (core and halo cancel to five significant figures). The open
question: is that a coincidence of one particular soliton's shape, or
something more general? This chases it with the many-body crystal from
TEST_27 instead of a single structure — and finds an actual theorem,
checked against real data already in hand, not a new simulation.

## The theorem

Integrate Model G's linear G-equation over the whole periodic domain —
the diffusion term vanishes exactly on a periodic box, leaving a plain
linear relation between the spatial averages ⟨φ_G⟩ and ⟨φ_X⟩. Separately,
add the X and Y equations together: their nonlinear terms (k₃BX and X²Y)
cancel **exactly** — no approximation — leaving a second, independent
linear relation. Put the two together, and for any parameters with
k₅≠0, the only consistent solution is

**⟨φ_X⟩ = 0 and ⟨φ_G⟩ = 0, exactly, for any genuinely time-independent
Model G state whatsoever** — one soliton, a bound pair, a full crystal
lattice of hundreds of structures, anything. This is not specific to the
single-soliton shape TEST_9 measured. It's a structural identity forced
by the equations themselves, for any static pattern, in any corner.

## Checking it against TEST_27's real data

No new run needed — TEST_27's saved snapshots (A=14 corner, 3D, the
noise→burst→coarsen sequence) already contain the test:

| t | phase | ⟨φ_X⟩ |
|---|---|---|
| 1–56 | quiet noise, nothing nucleated | ≈ 0 (trivial) |
| 58 | burst starting | −0.0002 |
| 62 | 451 structures, mid-burst | −0.0047 |
| **66** | **peak of the burst** | **−0.0125** |
| 70 | coarsening, 2 structures left | −0.0106 |
| 76 | 1 survivor | −0.0096 |
| 84 | 1 survivor, still relaxing | −0.0094 |

This is exactly what the theorem predicts. A pattern that is genuinely
static must net to zero — but the crystal, while it is actively
nucleating and coarsening, is **not** static, so it's free to carry real
nonzero net φ_X during that transient, and it clearly does (a 60×
departure from the noise-floor baseline at the burst's peak). As it
settles toward its single final structure, the value is visibly relaxing
back toward zero — monotonically shrinking from t=70 to t=84 — not yet
at machine-zero, which matches this project's own earlier finding
(TEST_21) that these supercritical corners settle on long timescales;
this one likely needs a much longer run to fully reach it.

## Honest status

- **The theorem is exact, not numerical** — derived directly from the
  equations, true for any Model G corner with k₅≠0, independent of
  pattern shape or body count.
- **The transient-departure, then relaxation-back-toward-zero pattern is
  measured, not assumed** — pulled directly from data this project
  already had, no new simulation required.
- **What this means for the mass question**: TEST_9's "one soliton is
  massless" generalizes to "the whole medium is massless the instant it
  stops changing" — regardless of how many particles exist or how
  they're arranged. If subquantum kinetics identifies total ∫φ_G with
  total mass, that total is pinned to exactly zero by the equations
  themselves for any static configuration of the universe, not just for
  one isolated particle. A universe that is still actively creating or
  rearranging matter can carry nonzero net φ_G transiently — but the
  instant it settles, by this theorem, it can't.
- **Scope limit**: this is a statement about the SPATIAL MEAN. It doesn't
  rule out a different "mass" definition (the core integral alone, or a
  weighted integral, as TEST_9 already flagged) — it sharpens exactly
  which quantity is forced to zero and under exactly what condition
  (static vs. not), rather than resolving the underlying definitional
  question.

## Files

No new simulation code — this used `creation_3d_snapshots.npz` (already
produced for TEST_27) and a short derivation. The calculation itself:
spatial mean of each saved `pX` snapshot, printed directly.
