# Model G — Status and Next Steps

**Date:** 2026-10-05

This supersedes every earlier status document in this folder. The files
`00_START_HERE.md`, `PUBLICATION_READY_SUMMARY.md` and `PUBLICATION_CHECKLIST.md`
are retracted and should be deleted or ignored; see
`00_CORRECTION_READ_BEFORE_PUBLISHING.md`.

---

## 1. Where this started and where it is

The project began with code that was not Model G, validated by tests that could
not fail, and a "publication ready, 95% confidence" verdict that was not earned.

It now has a verified solver for the correct equations, three completed tests
with falsifiable criteria, one reproduced structure of the type the theory
describes, and one specific quantitative discrepancy with the theory's own
account of its mechanism.

---

## 2. The correction

The original code solved:

    dX/dt = D_X∇²X + A − (B+1)X + X²Y
    dY/dt = D_Y∇²Y + BX − X²Y
    dG/dt = D_G∇²G + αX − βG

Model G (Darrer & LaViolette 2020, Eqs. 9a–9c) is:

    dG/dt = D_G∇²G + k₁A − (k₋₁+k₂)G + k₋₂X
    dX/dt = D_X∇²X + k₂G − (k₋₂ + k₃B + k₅)X + k₄X²Y
    dY/dt = D_Y∇²Y + k₃BX − k₄X²Y

**The defining error:** the X equation's source `+k₂G` was deleted and replaced
with a constant `A`. In the real scheme the chain runs A → G → X → {Y,Z} → Ω,
with G *upstream*. Removing that term severs the chain, makes G a dead-end
product, and collapses the system onto the Brusselator. Every quantitative
result from before that discovery came from the wrong equations.

The reported thresholds were also the wrong formulas — B = 1+A² and
B = (1+A√(D_X/D_Y))² are two-variable Brusselator results and do not describe a
three-variable system.

---

## 3. The solver

1D, Strang splitting, diffusion exact in transform space, Heun (RK2) reaction.

| check | result |
|---|---|
| growth rate vs analytic dispersion relation (periodic) | 0.99949 at dt=0.01 |
| Euler vs Heun convergence order | confirmed 1st vs 2nd order |
| Dirichlet diffusion of sine modes | ratio 1.000000 (6 dp) |
| Dirichlet growth rate vs dispersion relation | 1.00012 |
| Dirichlet vs independent explicit FD solver | agrees |
| soliton tail wavelength vs spatial eigenvalues | 0.0% error |
| soliton tail decay rate vs spatial eigenvalues | 1.0% error |

The last two matter most: the spatial-eigenvalue calculation shares no code with
the time integrator, so their agreement is an independent check that does not
depend on a self-designed test.

---

## 4. Results

### 4.1 Subcritical regime exists

Patterns persist below the linear threshold at D_Y/D_X ≳ 35, with a bistable
window of roughly [0.7, 1.0]·B_c and a critical nucleus of ~2.5 wavelengths.
Verified by quench (hold B fixed below threshold for 3000 time units), not by
hysteresis sweep — sweeps give spurious bistability from critical slowing down.

### 4.2 Solitons exist, of the described type

Stationary single localized structure, A=0.5, k₋₂=0.1, D_G=D_X=1, D_Y=50,
B=0.88·B_c, on L=1024 (~44 wavelengths):

| property | value |
|---|---|
| peak φ_X | 2.2679, constant t=300→2500 |
| tail | decaying oscillatory, 9 orders of magnitude |
| tail wavelength | 33.20 (predicted 33.21) |
| tail decay rate | 0.1799 (predicted 0.1780) |
| background | X₀ exactly, std 7e-12 |
| converged in dt, dx | yes |

This is a core with a decaying periodic surround — the structure LaViolette and
Pulver describe.

### 4.3 The k₋₂ problem

LaViolette states that the reverse reaction rate k₋₂ is "set sufficiently large
as to produce a feedback that allows this system to generate localized
dissipative space structures."

Measured, D_Y=50, against the k₋₂=0 baseline:

| k₋₂ | a_q | vs baseline |
|---|---|---|
| 0.00 | 2.655625 | baseline |
| 0.01 | 2.641787 | −0.52% |
| 0.10 | 2.574842 | −3.04% |
| 1.00 | 2.120579 | −20.15% |
| 3.00 | 1.162789 | −56.21% |
| 10.00 | 0.011586 | −99.56% |

Monotonic degradation at all 54 points of the k₋₂ × D_Y slice and 24 of 25 cells
of the D_G × k₋₂ sweep.

Further: **at k₋₂ = 0 the G equation loses its X term entirely**, G relaxes to a
constant, and Model G reduces algebraically to the Brusselator. Confirmed
against a separately coded Brusselator — identical to six decimal places in both
B_c and a_q at four D_Y values.

So in this region the solitons are Brusselator solitons, and Model G's
distinctive ingredient degrades them.

### 4.4 Boundary conditions change the physics

Pulver & LaViolette specify distant steady-state (Dirichlet) boundaries. All of
§4.1–4.3 used periodic.

With Dirichlet, Y is clamped at Y₀ on the boundaries, which with D_Y=50 acts as
a reservoir continuously feeding the interior. Spikes reach amplitude ~102
versus ~4.2 periodic — a 25× difference. Confirmed convergent at dt=1e-4 and
5e-5 (identical to eight digits) by the independent FD solver.

**The boundary condition is not a detail. It qualitatively changes the
solution.** The periodic results are internally correct but may not be the
physically relevant ones.

### 4.5 Two unresolved discrepancies

**G-peak, not G-well.** LaViolette describes the soliton "maintaining its own
supercritical core G-well." Measured φ_G at the core is *positive* and grows
with k₋₂ (+0.163 at k₋₂=0.1, +1.271 at k₋₂=1), with only a shallow surrounding
dip. No parameter in the region examined produced a core G-well. Sign
conventions in the source need checking before this counts as a conflict.

**∫φ_G appears to vanish.** Measured −0.0000 and −0.0001. On a periodic domain
the Laplacian integrates to zero, giving (k₋₁+k₂)∫φ_G = k₋₂∫φ_X, so ∫φ_G = 0
whenever ∫φ_X = 0. Subquantum kinetics interprets the full integral of φ_G as
the particle's mass. **∫φ_X = 0 has not been verified numerically** — this is a
lead, not a finding, and it may be an artifact of periodic boundaries.

---

## 5. Methodological errors made in this project

Recorded because the same ones keep recurring and the next person (or the next
session) will make them again otherwise.

1. **Transient read as converged state.** Twice. First in the original work;
   again in my own hysteresis sweep, which showed a clean bistable window that
   was entirely critical slowing down. Fix: hold the parameter fixed and run
   until the quantity stops changing; never infer a steady state from a sweep.
2. **Tests graded by their author in the same pass.** Criteria like "monotonic
   increase" and "above an arbitrary threshold" are satisfied by almost any
   smooth deterministic system. Fix: name the claim and state the falsifying
   observation before running.
3. **Vacuous test reported as a pass.** The reproducibility check called
   `np.random.seed()` in a model that draws no random numbers.
4. **Measuring at the wrong scale.** Declared the soliton background "flat" from
   samples 27 decay lengths out, missing the oscillatory tail entirely.
5. **Domain too small.** Produced a multi-spike state with a depleted background
   that looked like physics and was periodic-image interaction.
6. **Under-resolution read as divergence.** The Dirichlet "blow-up" was dt being
   100× too large.
7. **Arithmetic not checked.** dt_max = dx²/(4·D_max) = 6.1e-4, not the 6e-5
   repeated across the original documents — a 10× error that made "100× CFL
   violation" out of a 1.6× one.

---

## 6. Next steps

### Priority 1 — Obtain Pulver & LaViolette (2013)

*Stationary dissipative solitons of Model G*, Int. J. General Systems 42(5):
519–541, doi:10.1080/03081079.2013.776313. Paywalled; preprint mirrors returned
429. Author contacts appear in the Darrer & LaViolette PDF.

Everything else is guesswork without it. It supplies:
- the parameter set that produces their soliton
- a published figure to reproduce as an external benchmark
- the sign convention for φ_G, which settles §4.5
- their exact boundary treatment

**Reproducing someone else's published result with an independently verified
solver is worth more than any test designed in-house.** That is the lesson of
this entire project.

### Priority 2 — Fix the integrator, then do the Dirichlet convergence study

The dt limit now comes from stiffness at the spike cores, so uniform dt
refinement is the wrong fix (100× cost). Needed:
- implicit or exponential treatment of the reaction step, or adaptive dt
- then an L-convergence study at resolved dt: increase L until the answer stops
  moving. If amplitude keeps climbing with L, the boundary is driving it and
  "distant" must mean genuinely distant relative to √(D_Y·t).

Treat L as a convergence variable alongside dt and dx from now on.

### Priority 3 — Close the two open discrepancies

- Verify ∫φ_X numerically on both periodic and Dirichlet domains. If it is zero
  only under periodic BCs, §4.5 dissolves. If it is zero under both, it is a
  structural problem for the mass interpretation and worth pursuing hard.
- Re-run the D_G=100, k₋₂=0.1 cell (the single case where the feedback helped,
  +4.5%). Long-range G with weak feedback is the only unexplored direction that
  looked promising.

### Priority 4 — Re-test k₋₂ under Dirichlet boundaries

The k₋₂ result is the most interesting finding here, and it is currently
established only under periodic BCs. Given §4.4, it must be repeated with
distant steady-state boundaries before it can be relied on. The test is one
line: hold everything fixed, vary k₋₂, see which direction the soliton moves.

---

## 7. What is publishable, honestly

**Now:** a verification note. A spectral solver for Model G, benchmarked against
analytically derived temporal and spatial eigenvalues, reproducing localized
dissipative solitons with tail decay and wavelength matching linear theory to 1%
and 0% respectively. That is a sound methods contribution, and there appear to
be very few independent implementations of Model G.

**If §4.3 survives Dirichlet boundaries and their parameter set:** a specific,
quantitative, reproducible discrepancy between Model G's behaviour and its
author's stated mechanism. More interesting than a confirmation would have been.

**Not publishable:** any claim that this validates or refutes subquantum
kinetics. The work speaks to one reaction scheme in a bounded region of its
parameter space, in 1D.

---

## 8. Files

Current:
- `00_STATUS_AND_NEXT_STEPS.md` — this file
- `00_CORRECTION_READ_BEFORE_PUBLISHING.md` — retraction of the original verdict
- `MODEL_SPECIFICATION_CHECK.md` — the equation error, against the source
- `TEST_1_SUBCRITICALITY.md` — bistability, quench vs sweep
- `TEST_2_SOLITONS_AND_THE_k2r_PROBLEM.md` — solitons, slice, Brusselator control
- `TEST_3_OSCILLATORY_TAIL.md` — tail structure, spatial eigenvalues
- `soliton_probe.py`, `slice.py`, `modelg_1d_spectral.py`, `model_g_corrected.py`
- `adversarial_tests.py` — the falsification suite
- `SLICE_RESULTS.json`, `SUBCRITICALITY_TEST.json`, `ADVERSARIAL_TEST_RESULTS.json`

In `/home/claude` and worth copying out: `modelg_dirichlet.py` (DST solver,
validated, pending the convergence study).

Retracted: `00_START_HERE.md`, `PUBLICATION_READY_SUMMARY.md`,
`PUBLICATION_CHECKLIST.md`, `INVESTIGATION_SUMMARY.md`, `NEXT_STEPS.md`, and all
`validation_*` and `pattern_formation_*` outputs — all computed from the wrong
equations.
