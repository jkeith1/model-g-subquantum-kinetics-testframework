# Test 3 — The oscillatory tail

**This corrects a conclusion in TEST_2.** The soliton is not a bare spike on a
flat background. It has a decaying oscillatory tail, matching the structure
LaViolette and Pulver describe. I had measured the background 27 decay lengths
from the core and concluded it was flat.

---

## 1. The tail is predictable analytically

The tail shape is set by the **spatial** eigenvalues, not the temporal ones. For
the steady-state problem, perturbations about the uniform state behave as e^(λx)
with

    det(λ²D + J) = 0

Writing μ = λ², the μ are the negated eigenvalues of D⁻¹J, and λ = ±√μ. Three
cases:

| spatial eigenvalue | tail |
|---|---|
| μ real positive → λ real | monotone decay (spike type) |
| μ real negative → λ imaginary | non-decaying oscillation |
| **μ complex → λ has Re and Im** | **decaying oscillatory tail** |

The third case is LaViolette's structure: a core surrounded by a decaying
periodic field. This is cheap to evaluate and needs no PDE solve.

**Result: every point in the k₋₂ × D_Y slice is in the oscillatory case.** The
tail is oscillatory throughout, for k₋₂ from 0 to 10 and D_Y from 5 to 120.

The reason I missed it: at D_Y=50, k₋₂=0.1 the decay length is ~5.6 while the
tail wavelength is ~33, so the amplitude drops roughly 50× per oscillation. By
|x| > 200 — where I measured "background" — it is below 1e-15.

---

## 2. Measured tail vs. prediction

Parameters A=0.5, k₁=k₃=k₅=1, k₋₂=0.1, D_G=D_X=1, D_Y=50, B=0.88·B_c.
Domain L=1024, N=4096. Fit on x ∈ [55,170], core excluded.

| quantity | predicted | measured | error |
|---|---|---|---|
| decay rate Re(λ) | 0.17800 | 0.17987 | 1.0% |
| tail wavelength 2π/\|Im λ\| | 33.21 | 33.20 | **0.0%** |

Zero crossings at x = 63.5, 80.0, 96.8, 113.2, 130.0, 146.5 — evenly spaced at
16.6, exactly half the predicted wavelength.

The tail decays through nine orders of magnitude (2.27 at the core to 8e-10 at
x=127) with clean alternating sign throughout.

This is an independent, parameter-free validation of the solver: the spatial
eigenvalue calculation shares no code with the time integrator, and they agree
to within 1%.

---

## 3. Consequence for the k₋₂ result

TEST_2 flagged a caveat: "the soliton may not be LaViolette's soliton," because
the object looked like a bare spike rather than a core-plus-Turing-tail.

**That caveat is withdrawn.** The structure is of the described type. So the
k₋₂ finding in TEST_2 — that the feedback LaViolette identifies as enabling
localized structures monotonically destroys them — applies to the right class of
object, which strengthens it considerably.

---

## 4. Two new discrepancies

### 4.1 The core is a G-peak, not a G-well

LaViolette describes the mature soliton as "maintaining its own supercritical
core **G-well**." Measured core values of φ_G = G − G₀:

| k₋₂ | D_G | φ_G at core | φ_G minimum | φ_X at core | core is |
|---|---|---|---|---|---|
| 0.0 | 1 | 0.00000 | 0.00000 | 2.31269 | no G structure (Brusselator limit) |
| 0.1 | 1 | **+0.16271** | −0.01735 | 2.24182 | G-**peak** |
| 1.0 | 1 | **+1.27126** | −0.16008 | 1.64999 | G-**peak** |
| 0.0 | 10 | 0.00000 | 0.00000 | 2.31269 | no G structure |

G is *elevated* at the core with only a shallow surrounding depression, and the
elevation grows with k₋₂. I find no parameter in this region producing a core
G-well.

Caveat: sign conventions for φ_G, and whether the relevant object is the neutral
or charged soliton, need checking against the source before treating this as a
real conflict. It is flagged, not concluded.

The k₋₂ = 0 rows are a useful consistency check: φ_G ≡ 0 exactly, as it must be,
since at k₋₂ = 0 the G equation decouples and G is constant. (The script's
"G-WELL" label on those rows is a labelling bug — zero is not a well.)

### 4.2 The G perturbation appears to integrate to zero

∫φ_G dx over the domain measured as −0.0000 and −0.0001 for k₋₂ = 0.1 and 1.0.

This may follow from the equations directly. Integrating the steady G equation
over a periodic domain kills the Laplacian term, leaving

    (k₋₁ + k₂)·∫φ_G = k₋₂·∫φ_X

so ∫φ_G = 0 whenever ∫φ_X = 0.

This matters because subquantum kinetics interprets the full integral of φ_G as
modelling a particle's mass. If it vanishes identically for these solitons, that
is a structural problem for the physical interpretation — or an indication that
periodic boundaries are the wrong setting and the distant-steady-state boundary
conditions Pulver & LaViolette specify are doing essential work.

**This needs verifying before any weight is placed on it.** I have not confirmed
∫φ_X = 0 numerically, nor checked whether the result survives non-periodic
boundaries.

---

## 5. Status

Established:
- Model G supports stationary localized solitons with decaying oscillatory
  tails, of the type the theory describes
- Tail decay rate and wavelength match the analytic spatial-eigenvalue
  prediction to 1.0% and 0.0% respectively
- The k₋₂ feedback degrades these solitons monotonically; at k₋₂ = 0 the system
  reduces exactly to the Brusselator, where they are strongest

Open:
- G-peak vs G-well — check conventions in the source
- Does ∫φ_G vanish identically, and does that survive non-periodic boundaries?
- The D_G = 100, k₋₂ = 0.1 anomaly (the one cell where feedback helped, +4.5%)
- Still no access to Pulver & LaViolette's parameter set

The boundary-condition question now looks more important than it did. Two of the
three open items point at it.
