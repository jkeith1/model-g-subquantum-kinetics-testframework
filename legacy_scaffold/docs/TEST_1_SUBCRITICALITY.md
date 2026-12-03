# Test 1 — Is Model G's bifurcation subcritical?

**The first actual test of LaViolette's math, on the correct equations.**

---

## 1. Why this is the right question

LaViolette's distinctive mathematical claim is not "Model G makes patterns."
He builds explicitly on Turing (1952) and the Brusselator, so pattern formation
is the *assumed* mechanism, not a prediction. Finding a Turing instability in a
Brusselator-family system confirms Prigogine & Lefever (1968) and nothing more.

The claim that distinguishes Model G, per Pulver & LaViolette (2013), is that it
supports **localized, self-stabilizing structures in a *subcritical* medium** —
a particle-like soliton maintaining its own locally supercritical core while the
surrounding medium stays uniform and stable.

That has a hard mathematical precondition. For a uniform state and a patterned
state to coexist — which is what a localized structure sitting in a quiet medium
requires — the pattern-forming bifurcation must be **subcritical** (backward).
Then there is a bistable window between the saddle-node of the pattern branch
and the linear threshold, and localized states live inside it (the standard
homoclinic-snaking route).

If the bifurcation is **supercritical**, pattern amplitude grows continuously
from zero above threshold, nothing exists below it, and localized solitons in a
quiet medium are impossible.

**This is decidable, and needs no fitted parameters.**

---

## 2. Method

**Equations:** LaViolette Eq. 9a–9c, 1D, periodic, with k₁=k₂=k₃=k₄=k₅=1,
k₋₁=0, and all reverse rates zero except k₋₂ (which LaViolette singles out as
essential for solitons). Free parameters: A, B, k₋₂, D_G, D_X, D_Y.

Homogeneous steady state: X₀ = A, G₀ = (k₋₂+1)A, Y₀ = B/A.

**Integrator:** Strang splitting — diffusion solved exactly in Fourier space,
Heun (RK2) for the reaction step.

**Integrator verification:** seeded a single Fourier mode at amplitude 1e-8 and
measured its growth rate against the eigenvalue of **J − k²D**:

| reaction step | dt | measured | theory | ratio |
|---|---|---|---|---|
| explicit Euler | 0.02 | 0.054212 | 0.047488 | 1.1416 |
| explicit Euler | 0.01 | 0.050859 | 0.047488 | 1.0710 |
| explicit Euler | 0.005 | 0.049176 | 0.047488 | 1.0356 |
| explicit Euler | 0.0025 | 0.048333 | 0.047488 | 1.0178 |
| **Heun** | 0.02 | 0.047392 | 0.047488 | 0.9980 |
| **Heun** | **0.01** | **0.047464** | **0.047488** | **0.99949** |
| Heun | 0.005 | 0.047482 | 0.047488 | 0.99987 |

Heun at dt=0.01 reproduces linear theory to **0.05%**, with clean first-order
convergence for Euler confirming the error source. All production runs use this.

---

## 3. A method error I made and corrected

My first attempt used an **up-then-down hysteresis sweep**, relaxing 80 time
units at each B. It appeared to show a bistable window of roughly
[0.975, 1.025]×B_c at three different k₋₂ values.

**That was wrong.** Near threshold the relaxation rate goes to zero (critical
slowing down), so 80 time units is nowhere near convergence. The UP branch was
still growing and the DOWN branch still decaying; both were transients, and my
flagging criterion was satisfied by transients. This is the same failure mode as
the earlier work in this project: measuring a transient and reporting it as a
converged state.

**The corrected test is a quench.** Saturate a pattern well above threshold,
instantaneously drop B below threshold, hold at fixed B, and watch:

| B/B_c | t=0 | t=200 | t=600 | t=1500 | t=3000 | outcome |
|---|---|---|---|---|---|---|
| 0.85 | 2.023 | 2.5e-13 | 2.5e-13 | 2.5e-13 | 2.5e-13 | dies |
| 0.95 | 2.023 | 2.3e-06 | 1.0e-12 | 1.0e-12 | 1.0e-12 | dies |
| 0.99 | 2.023 | 6.3e-03 | 1.9e-06 | 4.0e-11 | 3.9e-12 | dies |
| 1.02 | 2.023 | 4.99e-01 | 4.96e-01 | 4.96e-01 | 4.96e-01 | plateau |

(k₋₂=0.5, B_c=1.7999.) The plateau at 1.02 is *above* threshold — that is just
the supercritical branch. Everything below threshold dies to machine zero. No
bistability.

The quench is decisive where the sweep is not, because it holds the parameter
fixed long enough for the transient to resolve.

---

## 4. Result

**Twenty parameter combinations tested. All supercritical. Zero hits.**

Broad scan (saturate at 1.25·B_c, quench to 0.93·B_c, hold 400):

| D_G | k₋₂ | B_c | amp saturated | amp after quench | verdict |
|---|---|---|---|---|---|
| 0.1 | 0.5 | 1.6786 | 1.909 | 3.4e-12 | supercritical |
| 0.1 | 2.0 | 1.7307 | 1.835 | 2.3e-06 | supercritical |
| 0.1 | 8.0 | 1.9195 | 1.632 | 6.8e-03 | supercritical |
| 1.0 | 0.5 | 1.7999 | 1.885 | 6.0e-13 | supercritical |
| 1.0 | 2.0 | 2.1713 | 1.680 | 7.8e-11 | supercritical |
| 1.0 | 8.0 | 3.3443 | 1.401 | 5.1e-06 | supercritical |
| 10 | 0.5 | 2.1390 | 2.420 | 3.6e-13 | supercritical |
| 10 | 2.0 | 3.5712 | 3.246 | 2.8e-13 | supercritical |
| 10 | 8.0 | 9.2496 | 5.454 | 6.8e-14 | supercritical |
| 100 | 0.5 | 2.2732 | 2.317 | 1.2e-13 | supercritical |
| 100 | 2.0 | 3.8049 | 2.852 | 1.8e-14 | supercritical |
| 100 | 8.0 | 9.1163 | — | — | diverged |

Targeted follow-up on the one suggestive corner (D_G=0.1, k₋₂=8 decayed only to
6.8e-3), with hold extended to 1200:

| D_G | k₋₂ | A | B_c | amp saturated | after quench | verdict |
|---|---|---|---|---|---|---|
| 0.10 | 8 | 1.0 | 1.9195 | 1.632 | 4.6e-07 | supercritical |
| 0.10 | 20 | 1.0 | 2.2417 | 0.0317 | 1.6e-05 | supercritical |
| 0.03 | 8 | 1.0 | 1.7456 | 1.631 | 1.5e-06 | supercritical |
| 0.03 | 20 | 1.0 | 1.8624 | 0.0201 | 3.8e-05 | supercritical |
| 0.10 | 8 | 0.5 | 1.4237 | 1.403 | 3.8e-06 | supercritical |
| 0.10 | 8 | 2.0 | 3.1235 | 2.828 | 9.2e-09 | supercritical |
| 0.30 | 20 | 1.0 | 3.0732 | 0.118 | 3.4e-06 | supercritical |
| 0.01 | 20 | 1.0 | 1.7323 | 0.0176 | 4.1e-05 | supercritical |

The 6.8e-3 was slow decay, not a plateau. With a longer hold it falls to 4.6e-7.

**Incidental finding:** raising k₋₂ does not help — it *suppresses* patterns.
Saturated amplitude collapses from ~1.6 at k₋₂=8 to ~0.02–0.03 at k₋₂=20. This
is worth noting because LaViolette identifies k₋₂ as the feedback that enables
localized structures. In this slice of parameter space, large k₋₂ kills pattern
formation rather than enabling it.

---

## 5. What this does and does not establish

**Does:** Within the searched region — 1D, periodic boundaries, k₁=k₂=k₃=k₄=k₅=1,
D_X=1, D_Y=12, and the A / k₋₂ / D_G values above — Model G's bifurcation is
uniformly supercritical, so it does not support localized solitons there. This
is a real negative result with a validated integrator behind it.

**Does not:** refute LaViolette. Pulver & LaViolette state there is a continuum
of parameter sets admitting solitons, and they investigate one particular set.
Twenty points is a thin sample of a space with at least eight free parameters.

**Known limitations, stated plainly:**

1. All kinetic constants except k₋₂ were pinned at 1. That is a large, arbitrary
   restriction and the most likely place a soliton regime hides.
2. The D_Y/D_X ratio was fixed at 12 throughout.
3. 1D only. Localized 2D spots can arise by routes that 1D subcriticality does
   not capture.
4. Periodic boundaries on L=64–128. Pulver & LaViolette specify **distant
   steady-state boundary conditions**, which is a different setup and may matter
   for whether a localized state is admissible.
5. The uniform↔patterned bistability tested here is the standard route to
   localized states, but not provably the only one.

---

## 6. Deliverable

`soliton_probe.py` — the probe, reusable. `probe(A, k_2r, D_G, D_X, D_Y)`
returns (B_c, saturated amplitude, amplitude after quench). Any value above
~1e-2 in the third slot is a subcritical hit worth investigating.

Each probe costs a few seconds, so this will sweep thousands of parameter
combinations overnight. That is the honest way to search: a wide automated scan
with a decisive per-point criterion, rather than hand-picked runs.

---

## 7. Next

1. **Widen the scan.** Release k₁, k₃, k₅ and the D_Y/D_X ratio. A few thousand
   points is cheap. Either a subcritical region exists in Model G or it doesn't,
   and that is worth knowing either way.
2. **Get Pulver & LaViolette (2013)** for their parameter set and check it
   directly against the probe. Int. J. General Systems 42(5):519–541,
   doi:10.1080/03081079.2013.776313.
3. **Switch to their boundary conditions** (distant steady-state rather than
   periodic) before concluding anything negative.
4. If a subcritical region turns up, seed a localized state inside the bistable
   window and test persistence — that is the actual soliton.

Either outcome is a result. A located soliton regime, independently reproduced,
would be a genuine contribution. A well-mapped demonstration that none exists in
a large region of parameter space is also publishable and more useful than
anything produced in this project so far.
