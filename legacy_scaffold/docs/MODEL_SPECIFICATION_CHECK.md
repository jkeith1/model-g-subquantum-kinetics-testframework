# Model Specification Check — Against the Primary Source

**Question:** does the implemented code solve LaViolette's Model G?

**Answer: no.** It solves the two-variable Brusselator with a decorative third
field attached. The defining feedback loop of Model G is absent.

**Source:** Darrer, B. J. & LaViolette, P. A. (2020), *Explanation of Model G in
Subquantum Kinetics*, Model G Vortical Motion Group — Eqs. 8a–8e and 9a–9c.
Reproduces Section 3.2 of LaViolette (2012), *Subquantum Kinetics*, 4th ed.
https://starburstfound.org/downloads/physics/explanation-Model-G.pdf

---

## 1. The actual model

**Reaction scheme (Eqs. 8a–8e):**

```
A       ⇌  G          (k₁,  k₋₁)
G       ⇌  X          (k₂,  k₋₂)
B + X   ⇌  Y + Z      (k₃,  k₋₃)
2X + Y  ⇌  3X         (k₄,  k₋₄)
X       ⇌  Ω          (k₅,  k₋₅)
```

A and B are source substrates held constant; Z and Ω are sinks. G, X, Y are the
reaction intermediates that vary in space and time.

**PDEs (Eqs. 9a–9c), verbatim:**

```
∂G/∂t = D_G∇²G + k₁A − (k₋₁+k₂)G + k₋₂X
∂X/∂t = D_X∇²X + k₂G − (k₋₂ + k₃B + k₅)X + k₄X²Y + k₋₃ZY − k₋₄X³ + k₋₅Ω
∂Y/∂t = D_Y∇²Y + k₃BX − k₄X²Y + k₋₄X³ − k₋₃ZY
```

All reverse rates are taken ≈ 0 **except k₋₂**. LaViolette is explicit that this
one is not optional: it is "set sufficiently large as to produce a feedback that
allows this system to generate localized dissipative space structures."

---

## 2. Line-by-line comparison with what was implemented

| Equation | Implemented | Model G | Status |
|---|---|---|---|
| G | `D_G∇²G + αX − βG` | `D_G∇²G + k₁A − (k₋₁+k₂)G + k₋₂X` | close — map α↔k₋₂, β↔(k₋₁+k₂); **missing the source k₁A** |
| X | `D_X∇²X + A − (B+1)X + X²Y` | `D_X∇²X + k₂G − (k₋₂+k₃B+k₅)X + k₄X²Y` | **wrong — `+k₂G` deleted, constant `A` substituted** |
| Y | `D_Y∇²Y + BX − X²Y` | `D_Y∇²Y + k₃BX − k₄X²Y` | correct (k₃B→B, k₄→1) |

### The defining error

In the reaction scheme the chain runs **A → G → X → {Y,Z} → Ω**. G sits
*upstream* of X and is the pathway by which X is produced.

The implemented X equation deleted the `+k₂G` source and replaced it with a
constant `A`. That single substitution:

- severs the A → G → X chain,
- makes G a dead-end product rather than a precursor,
- reverses the direction of the central reaction arrow,
- and collapses the system exactly onto the Brusselator.

The G equation was then written as a downstream decay-with-source, which is why
every adversarial test found G to be inert. It was not a bug in the G equation;
it was a missing term in the X equation.

---

## 3. Corrected implementation

`model_g_corrected.py` implements Eqs. 9a–9c directly.

**Analytic homogeneous steady state** (derived, then verified against the code):

```
Y₀ = k₃B / (k₄X₀)
G₀ = (k₋₂ + k₅) X₀ / k₂
X₀ = k₁A k₂ / [ (k₋₁+k₂)(k₋₂+k₅) − k₂k₋₂ ]
```

Residuals of all three reaction terms evaluated at (G₀, X₀, Y₀): **0.000e+00**
to machine precision.

**The feedback test the old code failed.** Perturbing only the G pathway:

| k₁A | G₀ | X₀ |
|---|---|---|
| 1.0 | 2.000 | 1.000 |
| 1.2 | 2.400 | 1.200 |

dX₀/d(k₁A) = **1.000**. In the old code the equivalent derivative was exactly
zero by construction.

**Reaction Jacobian** (order G, X, Y) at k₁=k₂=k₋₂=k₃=k₄=k₅=1, k₋₁=0, A=B=1:

```
[ -1.000   1.000   0.000 ]
[  1.000  -1.000   1.000 ]    ← J[X,G] = k₂ = 1, the G→X feedback
[  0.000  -1.000  -1.000 ]
```

With J[X,G] = 0 the matrix is block lower-triangular, the (X,Y) block evolves
independently, and G is slaved. That is the old implementation, and it is why α
could not possibly matter.

---

## 4. The reported thresholds were the wrong formulas

Both thresholds used in the earlier work are **two-variable Brusselator**
results and do not describe a three-variable system:

- B_hopf = 1 + A² = 5.0 — not applicable
- B_turing = (1 + A√(D_X/D_Y))² = 2.665 — not applicable

Model G requires the 3×3 dispersion relation, eigenvalues of **J − k²D**.
Computed for the corrected system at D_G=D_X=1, D_Y=12, all kᵢ=1, A=1:

| B | max Re(λ) | k* | wavelength | mode |
|---|---|---|---|---|
| 0.5 | −0.408 | 0.250 | 25.13 | stable |
| 1.0 | −0.329 | 0.353 | 17.83 | stable |
| 1.5 | −0.182 | 0.428 | 14.70 | stable |
| 2.0 | +0.034 | 0.485 | 12.96 | finite-k |
| 3.0 | +0.643 | 0.555 | 11.32 | finite-k |
| 5.0 | +2.257 | 0.593 | 10.61 | finite-k |

Threshold: **B_c = 1.930** for this parameter set.

*These numbers apply only to the parameter choice above, which is mine, not
LaViolette's.* They are a demonstration that the correct analysis is different,
not a claim about the physical model.

---

## 5. A reframing that matters

LaViolette's text cites Turing (1952) and the Brusselator directly and builds on
them throughout. **The Turing instability is the assumed mechanism of the theory,
not a prediction that distinguishes it.** So the earlier headline — "we observed
pattern formation" — was never going to test anything specific to Subquantum
Kinetics, even if the right equations had been used. Finding a Turing instability
in a Brusselator-family system confirms Prigogine & Lefever (1968).

The claim that *is* distinctive, per Pulver & LaViolette (2013): Model G supports
**localized, self-stabilizing structures in a *subcritical* medium** — a soliton
that maintains its own locally supercritical core while the surrounding medium
stays uniform and quiet.

That is the opposite configuration from what was simulated. The old runs put the
whole medium above threshold and watched it fill with periodic stripes. The real
test holds the medium *below* threshold and asks whether a localized seed can
nucleate a structure that stops growing and stays put.

---

## 6. Soliton search: inconclusive, and why

Protocol implemented in `model_g_corrected.py` Part 6: medium at B = 0.85·B_c
(verified max Re(λ) = −0.128, genuinely subcritical), Gaussian X-seeds of
amplitude 0.05 / 0.5 / 2.0 / 5.0, width 2.0, on a 128² grid, L = 64, run to
t = 50.

Result: all seeds decayed. Peak |φ_X| fell by roughly three orders of magnitude
and the RMS radius grew steadily — diffusive spreading, no nucleation.

**This is not evidence against Model G.** Pulver & LaViolette state there is an
infinite continuum of parameter values admitting solitons and that they
investigate one particular set. My parameters are arbitrary round numbers chosen
to make the steady state clean. A null result at arbitrary parameters says
nothing.

**Blocker:** the parameter set is in Pulver & LaViolette, *Stationary Dissipative
Solitons of Model G*, Int. J. General Systems 42(5): 519–541 (2013),
doi:10.1080/03081079.2013.776313 — paywalled, and the preprint mirrors returned
429. The paper uses a dimensionless reduction with its own parameter symbols and
reports particle structure values in a table.

Obtaining that paper is the next step. Without it, any soliton search is a blind
sweep of a six-dimensional parameter space.

---

## 7. Status

| Item | Status |
|---|---|
| Implemented system is Model G | **No** — Brusselator + inert tracer |
| Location of the error | X equation: `+k₂G` replaced by constant `A` |
| Corrected equations transcribed from source | Done |
| Corrected implementation | Done, steady state verified to machine precision |
| G→X feedback present and nonzero | Verified, dX₀/d(k₁A) = 1.0 |
| Correct dispersion relation | Derived (3×3), thresholds are not the Brusselator ones |
| Published parameter set | **Not obtained** — paywalled |
| Soliton reproduction | Not attempted at correct parameters |

Every quantitative result in the earlier documents was computed from the wrong
equations and should be discarded, not corrected.

---

## 8. Next steps, in order

1. **Get Pulver & LaViolette (2013).** Institutional access, interlibrary loan,
   or email the corresponding authors (addresses are in the Darrer & LaViolette
   paper). Nothing downstream is worth doing first.
2. Transcribe their dimensionless reduction and parameter values exactly.
3. Reproduce their published 1D soliton as a benchmark. If the corrected code
   reproduces their figure, the implementation is validated against an
   independent result — which is a far stronger check than any self-designed
   test suite.
4. Only then extend: 2D, parameter sensitivity, whatever is of interest.
5. Keep the adversarial test protocol. Each test names a claim and states in
   advance what would falsify it.

A reproduction of a published Model G soliton, with the numerics independently
verified, would be a genuinely useful contribution — there appear to be very few
independent implementations. That is a real and achievable goal. It is not the
same as validating Subquantum Kinetics, and should not be described as such.
