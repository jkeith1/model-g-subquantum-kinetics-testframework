# Test 10 — The paper, the benchmark, and the mass question

**Source obtained:** Pulver, M. & LaViolette, P.A. (2013), *Stationary Dissipative
Solitons of Model G*, Int. J. General Systems 42(5):519–541. Author-hosted copy:
https://starburstfound.org/wp-content/uploads/2020/04/model_g.pdf

This is the first time in the project that a result has been checked against a
published one.

---

## 1. What the paper actually says

**Mass.** §4.2: *"Subquantum kinetics interprets the full integral of ϕG as
modeling a particle's gravitational mass ... positive mass being associated with
a negative ϕG potential."*

The full integral, not a core integral and not a production-rate integral. An
AI-generated answer brought into this project claimed mass is "the volume
integral of the G-etheron production-rate balance density within the particle's
core". That is not what this paper says, and no source for it has been seen. It
should not be used unless found in a primary text.

**Polarity.** The particle is an **X-well / Y-hill / G-well**. Table 1, 1D core
amplitudes: φY +0.930, φG −0.161, φX −8.36. Negative φX (positive φY) is
identified with positive charge. Negative-polarity fluctuations are said to
*fail to nucleate* from a subcritical vacuum.

**Every soliton in TEST_1–9 was a positive X-spike, which is the opposite,
antimatter polarity.** That fully explains the "G-peak, not G-well" result: it
was never a discrepancy, only the other branch.

**Parameters (eq. 17, dimensionless):** dx=1, dy=12, a=14, b=29, g=1/10, p=q=1,
s=u=w=0. Domain x ∈ [−50, 50], φ=0 at the walls (Dirichlet, eq. 14). The
project's A=0.5, D_Y=50 corner was nowhere near this.

Mapping to the project's solver (k₂=k₄=1, k₋₁=0, D_G=1):
k₁A = 14, k₃B = 29, k₋₂ = 0.1, k₅ = 0.9, D_X = 1, D_Y = 12.

---

## 2. Benchmark: their 1D particle, reproduced

Solver `modelg_rosenbrock.py` (DST-I, ROS2), Dirichlet, N=1999 (dx=0.05),
seeded with their eq. 27 gaussians, α = 3875/4096.

Homogeneous state: X₀ = 15.55556 = 140/9, Y₀ = 1.86429 = 261/140 (exact
match), max Re λ = −0.195, so subcritical as stated.

**Time-step convergence of the core values (t=20):**

| | dt=0.0005 | dt=0.00025 | Richardson (2nd order) | paper |
|---|---|---|---|---|
| φX core | −8.286 | −8.345 | **−8.365** | −8.36 |
| φY core | 0.9230 | 0.9284 | **0.930** | 0.930 |
| φG core | −0.1604 | −0.1609 | **−0.161** | −0.161 |

**Full structure at t=100, dt=0.0005:**

| | paper φY / φG / φX | ours φY / φG / φX |
|---|---|---|
| core radius | 0.724 / 0.867 / 0.642 | 0.729 / 0.871 / 0.645 |
| core integral | 0.806 / −0.167 / −6.59 | 0.798 / −0.166 / −6.51 |
| full integral | 0.281 / 8.39e-5 / 6.01e-4 | 0.278 / 1.1e-6 / −2.5e-3 |
| Turing wavelength | 3.08 | 3.10 |

Agreement to three significant figures after dt extrapolation. **The solver is
now validated against an external published result.**

Note that at dt=0.002 ROS2 damps the particle out of existence entirely (core
φX → 0 by t=20). That is cliff-notes trap 7, stability is not accuracy, and it
was nearly read as "the paper's particle doesn't exist".

---

## 3. The zero-mass theorem, in the paper's own variables

From the paper's eqs. 13 (any s, u, w, not only their chosen values): add the X
and Y equations. Every nonlinear term cancels, along with uY and sX³. For a
localized stationary solution, integrate over space; Laplacians contribute only
vanishing boundary flux:

    G:      −q ∫φG + g ∫φX = 0
    X + Y:   p ∫φG −   ∫φX = 0

Determinant = q − gp, which is **exactly the denominator of the paper's own
homogeneous steady state (eq. 11)**. Whenever the particle's background exists,
the determinant is nonzero, so

> **∫φG = ∫φX = 0 for every stationary localized particle of Model G.**

The paper's Table 1 is consistent with this:

- 1D full ∫φG = 8.39e-5 against a core of −0.167
- 2D gives 2.88e-3 against −0.710
- 3D gives 2.87e-2 against −3.17

These are 0.05%–1% numerical residuals of an identically-zero quantity, not
small negative masses. Our 2D run drives the same number to 2.6e-12.

The same argument applies to time averages. Integrate d/dt∫φ over one period:
the result is zero for anything rigidly translating, rigidly rotating, or
time-periodic. Spiral or rotational modes therefore cannot rescue the mass
either. **That last step is analytic and has not been simulated.**

---

## 4. The paper's negative-mass result is an operator artifact

Knowing the full integral comes out (near) zero, §4.2 proposes that core
broadening could make it negative, and tests this by substituting

    ∇² → δ(r)∇²,   δ(r) = 1 + exp(−4r²/9)

δ(r)∇²φ is **not a divergence**. Its integral is −∫∇δ·∇φ ≠ 0, so the operator
creates and destroys G locally and the theorem's key step fails. A physical
variable-diffusivity law is ∇·(δ∇φ), which is a divergence and conserves the
species.

Tested with an **independently written** explicit finite-difference radial
solver (`delta2d.py`, conservative discretisation, shares no code with the
spectral solver). 2D circularly symmetric, R=50, dr=0.1, t=100, all stationary
by t=75:

| operator | core φX | core φG | core ∫φG | core radius r₀ | **full ∫φG** |
|---|---|---|---|---|---|
| constant ∇² | −13.564 | −0.3079 | −0.718 | 1.40 | **+2.6e-12** |
| paper's δ(r)∇² | −13.753 | −0.3185 | −1.365 | 1.80 | **−0.4919** |
| flux form ∇·(δ∇) | −12.937 | −0.2725 | −1.013 | 1.70 | **+4.7e-11** |
| *paper, 2D* | *−13.6* | *−0.308* | *−0.710* | *1.37* | *2.88e-3* |
| *paper, 2Dδ* | *−13.8* | *−0.320* | *−1.44* | *1.87* | *−0.480* |

Three findings:

1. **Both of the paper's 2D cases reproduce.** Core values are within about 1%,
   and the negative full integral matches at −0.492 against −0.480.
2. **With a genuine variable diffusivity the core broadens just as intended**
   (r₀ 1.40 → 1.70, core integral −0.72 → −1.01), **and the full integral is
   still zero.**
3. Therefore the paper's negative mass comes from the δ(r)∇² operator failing to
   conserve G. It does not come from core broadening. The paper's own
   hypothesis is refuted by its own test.

In 1D, both broadened variants lose the particle entirely, and it decays to
zero by t=40. That is consistent with the paper reporting the δ case only in 2D.

---

## 5. Where this leaves subquantum kinetics' mass identification

Within Model G as published, with any species-conserving diffusion:

- a stationary, uniformly moving, rotating, or time-periodic particle has zero
  full ∫φG
- under the paper's stated identification (mass = full ∫φG), Model G particles
  are therefore massless
- the only negative-mass result in the paper relies on an operator that
  violates conservation of G

Routes still open, none established:

- **a different mass definition**, for example a core integral, or the G flux
  through a defined core surface (equivalently, the core-integrated net G
  production rate). These are nonzero. But φG is screened, with length
  √(D_G/q) = 1 here, so any such flux depends on where the surface is drawn.
  Real gravitational flux does not.
- **boundary fluxes**: a particle that is not isolated, fed or drained at a
  finite boundary
- **non-conservative G sources** added deliberately to the theory, made explicit
  rather than entering through the diffusion operator

Each would be a change to the theory as stated in this paper, not a reading of
it.

**This is a statement about one reaction scheme's mathematics, not a refutation
of subquantum kinetics as a whole.** It is, however, a specific, exact, and
checkable one, and it is now backed by an external benchmark.

---

## 6. Files

- `benchmark_pl2013.py`: 1D benchmark (paper parameters, eq. 27 IC, Table 1
  measurements)
- `delta_operator_test.py`: independent 1D explicit FD solver, three operators
- `delta2d.py`: independent 2D radial explicit FD solver, three operators

---

## 7. Next

1. **Write the theorem and the δ-operator result as a short note.** It is exact,
   short, checkable against the published paper's own tables, and the most
   substantive result of the project.
2. **Email the authors** (matt@blue-science.org, plaviolette@starburstfound.org)
   with the theorem and the ∇·(δ∇) comparison. Ask whether a later mass
   definition supersedes §4.2.
3. Optional: check the 3D Table 1 values with a spherical version of
   `delta2d.py` (one-line change, n−1 = 2), and simulate a rotating or moving
   state to confirm the time-average argument numerically.
