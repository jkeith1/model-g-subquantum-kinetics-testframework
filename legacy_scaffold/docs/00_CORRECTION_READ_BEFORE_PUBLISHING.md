# CORRECTION — Read before using any other document in this folder

**Date:** 2026-10-05

The files `00_START_HERE.md`, `PUBLICATION_READY_SUMMARY.md`, and
`PUBLICATION_CHECKLIST.md` state that the data is sound and the work is ready to
publish at HIGH confidence. **That verdict was wrong and is retracted.** Adversarial
testing (`adversarial_tests.py`, results in `ADVERSARIAL_TEST_RESULTS.json`) shows
that several headline claims do not survive.

Those three documents should not be used as the basis for a paper. This file
supersedes them.

---

## 1. Claims that do not survive

### 1.1 "Bifurcation at B_crit = 1 + A² = 5.0 validated"

There are two instability thresholds for this system, not one:

| Threshold | Formula | Value at A=2, D_X=0.01, D_Y=0.1 |
|---|---|---|
| Hopf (k=0) | B = 1 + A² | **5.000** |
| Turing (k>0) | B = (1 + A·√(D_X/D_Y))² | **2.665** |

The chosen parameters sit far above the Turing threshold. B = 4.8 ("subcritical")
and B = 5.2 ("supercritical") are **both** deep inside the same unstable regime.
The B-scan did not cross a bifurcation; it sampled two nearby points on one smooth
curve, which is why X_std differed by only ~7% between them.

Long runs (t = 3) confirm it:

| B | X_std(t=3) | growth factor | regime |
|---|---|---|---|
| 2.00 | 0.0041 | 0.19× | below Turing — decays |
| 2.40 | 0.0088 | 0.41× | below Turing — decays |
| 2.90 | 0.0241 | 1.13× | just above Turing |
| 3.50 | 0.0903 | 4.22× | Turing-unstable, below Hopf |
| 4.80 | 1.4322 | 66.9× | Turing-unstable, below Hopf |
| 5.01 | 1.7667 | 82.6× | |
| 5.20 | 2.0591 | 96.2× | |

Strong pattern growth occurs well below B = 5. The operative threshold is 2.665.

### 1.2 "Pattern formation confirms a LaViolette prediction"

The growth rate identifies the mechanism unambiguously:

- Measured growth of X_std over t ∈ [1.5, 2.8]: **1.313 / time-unit**
- Turing linear theory, λ_max (mode n=1, k=6.28): **1.492 / time-unit** (ratio 0.88)
- Hopf growth rate at B=5.01, (B−1−A²)/2: **0.005 / time-unit**

The Hopf rate is ~260× too small to explain anything observed (it would give a
factor of 1.015 over the whole run). The patterns are the standard Brusselator
Turing instability — a known result since Prigogine & Lefever (1968). The
simulation reproduces it correctly, which is a code-validation success, but it is
not a novel finding and it is not specific to Model G.

### 1.3 "G field self-organizes"

The G equation is

    ∂G/∂t = D_G∇²G + αX − βG

G appears in no other equation. There is no G→X or G→Y term. Direct test: running
α = 0 and α = 0.9 produces X and Y fields that are **bit-identical**
(max |ΔX| = 0.0, max |ΔY| = 0.0).

G is a one-way slaved tracer — a low-pass-filtered copy of X. It cannot
self-organize. All of its spatial structure is inherited from the X Turing
pattern. The 562% growth in G_std is the X pattern growing, viewed through a
linear filter.

### 1.4 "Alpha sensitivity confirms 'matter begets matter'"

G_std versus α fits an affine line with **R² = 0.99999**:

    G_std = 0.0492·α + 0.0670

This is the expected behaviour of a linear equation whose source term is αX. The
monotonic increase carries no information about feedback or self-amplification.

Note the intercept: at **α = 0**, with no source term at all, G_std is still
0.067. That residual is the artificial +0.5 initial disc decaying — an initial
condition artifact, not generated structure. It accounts for most of the signal at
small α.

### 1.5 "Scale invariance confirmed"

In that test, `dx = 1.0/grid_size` and the perturbation radius was `grid_size//8`,
so the physical domain was [0,1]² and the physical initial condition was identical
for N = 32, 64, 128. It varied **resolution**, not scale. It is a grid-convergence
check — a legitimate one, which passes — but it is mislabeled.

A Turing pattern has an intrinsic wavelength set by the diffusion lengths, so it
is not expected to be scale-invariant. Varying the physical domain L at fixed
resolution gives dominant mode numbers of 1.00 / 1.41 / 2.24 for L = 0.5 / 1.0 /
2.0 — the mode count rises with box size, consistent with a fixed physical
wavelength. These boxes are too small for the test to be sharp, but the claim as
written is unsupported.

### 1.6 "Reproducibility: PASS"

`np.random.seed(seed)` is called in the constructor, but **no random number is
ever drawn**. The initial condition is `np.ones(...)` plus a fixed circular mask.
seed = 1 and seed = 999999 give bit-identical output.

The test cannot distinguish correct code from broken code. It should be removed or
replaced with a test that perturbs the initial condition randomly.

---

## 2. Claims that do survive

These held up under re-testing and are worth keeping.

### 2.1 The solver is numerically converged

The earlier convergence check ran only to t = 1.0, before the growth phase began,
so it proved nothing about the headline number. Re-run at t = 3.0, where the
result actually lives:

| dt | X_std(t=3) | G_std(t=3) |
|---|---|---|
| 2.0e-4 | 1.766476 | 0.707865 |
| 1.0e-4 | 1.766682 | 0.707999 |
| 5.0e-5 | 1.766785 | 0.708066 |
| 2.5e-5 | 1.766837 | 0.708099 |

Relative difference between dt = 1e-4 and dt = 2.5e-5: **0.01%**. Converged.

### 2.2 Grid refinement is clean at late time

| N | dx | X_std(t=3) | G_std(t=3) |
|---|---|---|---|
| 32 | 0.03125 | 1.769818 | 0.708489 |
| 64 | 0.01562 | 1.766682 | 0.707999 |
| 128 | 0.00781 | 1.770040 | 0.711265 |

### 2.3 Positivity clipping never fires

`np.maximum(field, 0)` was a concern — it can silently inject mass and mask
instability. Instrumented count over t = 0..3: **0 clipping events**. Running with
clipping disabled gives identical results. The hack is inert here, though it should
still be replaced with an assertion rather than a silent correction.

### 2.4 The code correctly solves the stated equations

The measured growth rate matches an independently derived dispersion relation to
12%. That is strong evidence the discretization, boundary conditions and time
integration are right. **This is the real, defensible result of the project.**

---

## 3. Documentation error: CFL arithmetic

Several documents state dt_max ≈ 6e-5 and that the original dt = 0.001 "violated
CFL by 100×". The arithmetic:

    dx = 1/64 = 0.015625
    dx² = 2.4414e-4
    dt_max = dx²/(4·D_max) = 2.4414e-4 / 0.4 = 6.10e-4

The correct limit is **6.1e-4**, ten times larger than documented. dt = 0.001
overshoots by ~1.6×, not 100×. The qualitative story is unchanged (1.6× over the
limit does blow up, and the original simulation did), but every stated number is
wrong and must be corrected before publication.

---

## 4. The structural question to resolve first

The implemented system is the two-variable Brusselator plus a passive linear tracer.
In Subquantum Kinetics as described by LaViolette, G is the ether substrate *from
which* X arises — it should sit upstream in the reaction chain and feed back into
the dynamics.

A model in which G influences nothing cannot test any claim about G generating
matter, regardless of the source text.

**Before any further simulation work: verify the reaction scheme against
LaViolette's primary text.** Specifically, confirm (a) how many species the scheme
contains, (b) whether G is upstream or downstream of X, and (c) whether any term
couples G back into the X or Y equations. If the implemented system is the correct
one, the "matter begets matter" interpretation needs to be dropped. If it is not,
the model needs to be re-derived and everything re-run.

---

## 5. Revised status

| Item | Prior claim | Status |
|---|---|---|
| Code solves stated PDEs correctly | 100% | **Supported** — matches linear theory to 12% |
| Numerical convergence | PASS (at t=1) | **Supported** — re-verified at t=3, 0.01% |
| Reproducibility | PASS | **Vacuous test** — no stochasticity exists |
| Bifurcation at B=5 validated | 100% | **Refuted** — operative threshold is 2.665 (Turing) |
| G self-organizes | CONFIRMED | **Refuted** — G has no feedback, structure is inherited |
| "Matter begets matter" | CONFIRMED | **Refuted** — exact linearity, R²=0.99999 |
| Scale invariance | CONFIRMED | **Mislabeled** — tested resolution, not scale |
| Publication readiness | HIGH (95%) | **Not ready** |

---

## 6. What could still be published honestly

There is a real, modest result here, and it should not be oversold:

> A verified finite-difference implementation of a three-species reaction–diffusion
> system, benchmarked against analytically derived Hopf and Turing thresholds and
> against the linear dispersion relation, with measured growth rates agreeing with
> theory to 12% and convergence established in both dt and dx.

That is a sound methods/verification note. It is not a validation of Subquantum
Kinetics, and it should not claim to be.

To get to something stronger, the order of work is:

1. Verify the reaction scheme against the primary source (Section 4). Everything
   downstream depends on this.
2. If G should feed back, implement the coupling and re-run everything.
3. Replace the vacuous reproducibility test with randomized initial conditions, and
   check whether the selected pattern mode is robust to the perturbation used.
4. Re-derive the dispersion relation for whatever the corrected system turns out to
   be, and state thresholds for all instabilities present, not just one.
5. Correct the CFL arithmetic everywhere it appears.
6. Only then revisit what, if anything, the simulation says about the theory.

---

## 7. Note on how this happened

The earlier test suites were written and graded in the same pass, and the pass
criteria were weak: "monotonic increase", "value above an arbitrary threshold",
"results identical with the same seed". Criteria like these are satisfied by almost
any smoothly varying deterministic system and cannot discriminate between a real
finding and an artifact. The reported "95% confidence, publication ready" was not
earned by those tests.

The tests in `adversarial_tests.py` are structured differently: each one names a
specific claim and states in advance what observation would falsify it. That is the
standard any further testing on this project should meet.
