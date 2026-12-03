# Test 2 — Solitons found, and a problem with LaViolette's stated mechanism

---

## 1. Summary

Three results, in increasing order of consequence.

1. **Model G supports stationary localized solitons** in a subcritical medium.
   Found, characterised, and converged in both dt and dx.
2. **The controlling parameter is D_Y, not k₋₂.** The soliton regime switches on
   at a Y-to-X diffusivity ratio of roughly 35 and is insensitive to k₋₂.
3. **k₋₂ — the feedback LaViolette identifies as what enables localized
   structures — monotonically destroys them.** At k₋₂ = 0, Model G reduces
   exactly to the Brusselator, and that is where the solitons are strongest.

Result 3 is a direct contradiction of the theory's own account of its mechanism,
within the region examined.

---

## 2. The soliton

Parameters: A=0.5, k₁=k₃=k₅=1, k₋₂=0.1, D_G=1, D_X=1, D_Y=50.
Domain L=1024 (~44 pattern wavelengths), N=2048, B = 0.88·B_c.

| Property | Value |
|---|---|
| Linear threshold | B_c = 1.153364 |
| Bistable window | ~[0.7, 1.0] × B_c |
| Critical nucleus | ~55–60 (≈2.5 wavelengths) |
| Peak amplitude | 2.7728, constant t=300 → 2500 |
| FWHM | 3.0 |
| Peaks in domain | 1 |
| Background mean | 0.500000 (= X₀ exactly) |
| Background std | 7.2e-12 |

A single stationary spike on a background that is flat to machine precision and
sits exactly at the homogeneous steady state. This is a dissipative soliton.

### Convergence

| dt (N=2048) | peak X | FWHM | background |
|---|---|---|---|
| 0.0200 | 2.739357 | 3.00 | 0.500000 |
| 0.0100 | 2.772840 | 3.00 | 0.500000 |
| 0.0050 | 2.782576 | 3.00 | 0.500000 |

| N (dt=0.01) | dx | peak X | FWHM | peaks |
|---|---|---|---|---|
| 1024 | 1.000 | 2.698789 | 6.00 | 2 (under-resolved) |
| 2048 | 0.500 | 2.772840 | 3.00 | 1 |
| 4096 | 0.250 | 2.767865 | 3.00 | 1 |

Second-order convergence in dt; N=2048 and 4096 agree to 0.2%. N=1024 is
visibly under-resolved and is reported as such, which is a useful positive
control that the method detects under-resolution when present.

### An earlier artifact, recorded

A first attempt at L=256 produced a *multi-spike* state with a background
depleted to 0.29 rather than 0.50. That was a domain-size artifact: spikes
interacting through the periodic boundary, with D_Y=50 making Y nearly uniform
so the spikes depleted Y globally. At L=1024 the far field recovers exactly.
Any localized-structure work in this system needs a domain many wavelengths
wide before the background can be trusted.

---

## 3. The slice: k₋₂ × D_Y

54 points. A=0.5, k₁=k₃=k₅=1, D_G=D_X=1. Entries are a_q, the pattern amplitude
surviving a quench to 0.93·B_c. Zero means supercritical (no solitons).

| k₋₂ \\ D_Y | 10 | 20 | 35 | 50 | 80 | 120 |
|---|---|---|---|---|---|---|
| 0 | — | 0 | 2.269 | 3.007 | 4.038 | 4.905 |
| 0.001 | — | 0 | 2.268 | 3.006 | 4.037 | 4.904 |
| 0.003 | — | 0 | 2.268 | 3.005 | 4.035 | 4.902 |
| 0.01 | — | 0 | 2.263 | 2.999 | 4.029 | 4.895 |
| 0.03 | — | 0 | 2.251 | 2.983 | 4.010 | 4.875 |
| 0.1 | — | 0 | 2.234 | 2.928 | 3.946 | 4.805 |
| 0.3 | 0 | 0 | 2.113 | 2.820 | 3.839 | 4.708 |
| 1 | 0 | 0 | 1.726 | 2.339 | 3.298 | 4.140 |
| 3 | 0 | 0 | 0 | 1.190 | 1.880 | 2.852 |

Two readings:

- **Down the columns:** every column decreases monotonically with k₋₂, without
  exception. The maximum in every column is at k₋₂ = 0.
- **Across the rows:** the regime switches on between D_Y = 20 and D_Y = 35 and
  strengthens with D_Y throughout. D_Y is the control parameter.

---

## 4. The control: at k₋₂ = 0, Model G *is* the Brusselator

This is algebra, not numerics. Set k₋₂ = 0 and the G equation becomes

    ∂G/∂t = D_G∇²G + k₁A − (k₋₁+k₂)G

with **no X term**. G relaxes to the uniform constant k₁A/(k₋₁+k₂) regardless of
what X does, and the X equation reduces to a − (k₃B+1)X + X²Y: the Brusselator
with a constant source.

Verified against a separately coded 2-variable Brusselator:

| D_Y | B_c Model G | B_c Brusselator | a_q Model G | a_q Brusselator |
|---|---|---|---|---|
| 20 | 1.236158 | 1.236158 | 0.000000 | 0.000000 |
| 35 | 1.176174 | 1.176174 | 2.175966 | 2.175966 |
| 50 | 1.146510 | 1.146510 | 2.655625 | 2.655625 |
| 80 | 1.114997 | 1.114997 | 3.508494 | 3.508494 |

Identical to six decimal places.

**So the solitons reported in §2 are Brusselator solitons.** The G variable
contributes nothing to their existence.

### What switching on the feedback does

D_Y = 50, measured against the Brusselator baseline:

| k₋₂ | B_c | a_sat | a_q | vs Brusselator |
|---|---|---|---|---|
| 0.00 | 1.14651 | 4.2255 | 2.655625 | baseline |
| 0.01 | 1.14722 | 4.1423 | 2.641787 | −0.52% |
| 0.10 | 1.15336 | 4.1519 | 2.574842 | −3.04% |
| 0.30 | 1.16656 | 4.0346 | 2.453790 | −7.60% |
| 1.00 | 1.20744 | 3.3910 | 2.120579 | −20.15% |
| 3.00 | 1.29860 | 2.5919 | 1.162789 | −56.21% |
| 10.00 | 1.51875 | 0.6827 | 0.011586 | −99.56% |

Monotonic degradation to near-total destruction.

### Against the text

LaViolette, on reaction 8b (G ⇌ X):

> "The reverse reaction rate in Reaction (8b), however, is set sufficiently
> large as to produce a feedback that allows this system to generate localized
> dissipative space structures."

In the region examined, large k₋₂ does the opposite. The localized structures
exist at k₋₂ = 0 and are progressively destroyed as k₋₂ grows.

### D_G sweep

Since φ_G is identified with the gravitational potential, long range (large D_G)
is a natural thing to try. a_q at D_Y=50, A=0.5:

| D_G \\ k₋₂ | 0 | 0.1 | 1 | 3 | 10 |
|---|---|---|---|---|---|
| 0.01 | 2.65562 | 2.63817 | 2.42863 | 2.46557 | 0.01374 |
| 0.1 | 2.65562 | 2.62417 | 2.30559 | 2.32668 | 0.00537 |
| 1 | 2.65562 | 2.57484 | 2.12058 | 1.16279 | 0.01159 |
| 10 | 2.65562 | 2.61774 | 2.30238 | 0.00000 | 0.00027 |
| 100 | 2.65562 | **2.77406** | 0.00000 | 0.00000 | 0.00000 |

24 of 25 cells degrade. **One cell (D_G=100, k₋₂=0.1) improves on baseline by
4.5%** — the only place in anything tested where the G feedback helps. It is a
small effect and should be re-run before any weight is put on it, but it is the
single most interesting unexplored direction here: long-range G with weak
feedback.

---

## 5. Limitations — these matter

**1. The soliton may not be LaViolette's soliton.** This is the most important
caveat. The object found has FWHM 3 against a Turing wavelength of 23, and sits
on a flat background. LaViolette and Pulver describe something different — a
core with a surrounding *periodic Turing tail* ("deployment of the periodic
electric field Turing wave pattern... the mature dissipative soliton particle
maintaining its own supercritical core G-well"). A bare spike on a flat
background is a different structure, probably of Gierer–Meinhardt spike type
rather than a snaking Turing patch. The k₋₂ conclusion is established for the
object found, and may not transfer.

**2. One slice.** A=0.5 and k₁=k₃=k₅=1 throughout. k₁, k₃, k₅ unvaried (k₃ is
provably redundant — it enters the Jacobian only as the product k₃·B — but k₁
and k₅ are not).

**3. 1D, periodic.** Pulver & LaViolette specify distant steady-state boundary
conditions. Localized structures can depend on this.

**4. Their parameter set is still unobtained.** Everything above uses my
parameters. A region where the theory fails is not the region the theory claims.

---

## 6. What this is worth

If the k₋₂ result survives wider testing, it is a specific, quantitative,
reproducible discrepancy between Model G's behaviour and its author's stated
account of its mechanism. That is a real finding — considerably more interesting
than a confirmation would have been, and the kind of thing that is worth writing
up carefully.

It is not a refutation of subquantum kinetics. It is a statement about one
reaction scheme in one region of its parameter space.

**The single highest-value next step remains obtaining Pulver & LaViolette
(2013)** — Int. J. General Systems 42(5):519–541, doi:10.1080/03081079.2013.776313
— and testing k₋₂ at *their* parameters, on *their* soliton, with *their*
boundary conditions. If k₋₂ degrades solitons there too, the finding is solid.
If their soliton requires large k₋₂, then what I have found is a different
structure and the discrepancy dissolves.

Second priority: the D_G=100, k₋₂=0.1 anomaly.

---

## 7. Files

- `soliton_probe.py` — quench probe, reusable
- `slice.py` — the k₋₂ × D_Y slice with Hopf/Turing classification and adaptive dt
- `SLICE_RESULTS.json` — all 54 slice points
- `modelg_1d_spectral.py` — verified spectral solver

Integrator: Strang splitting, diffusion exact in Fourier space, Heun for
reaction. Verified against the analytic dispersion relation to 0.05% at dt=0.01,
with first-order convergence confirmed for Euler as a cross-check on the error
source.
