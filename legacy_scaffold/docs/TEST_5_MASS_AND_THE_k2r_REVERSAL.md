# Test 5 — Mass, boundaries, and a reversal of the headline finding

**This retracts the main conclusion of TEST_2.** The k₋₂ result was measured
with the wrong observable, in a setting where the right observable is zero by
construction. Measured correctly, it reverses.

---

## 1. Why periodic and Dirichlet differed — solved

TEST_4 left this unexplained after retracting the boundary-reservoir
explanation. The answer follows from the theorem in TEST_4 §1.

Periodic boundaries force ∫φ_X = 0 for any stationary solution. The
large-amplitude Dirichlet state has **∫φ_X = 225**. It is therefore *forbidden*
on a periodic domain — not disfavoured, forbidden by an exact constraint.

Confirmed by transplant. Taking the converged Dirichlet 2-spike state and
dropping it into a periodic domain with identical L and fields:

| t | max φ_X | peaks |
|---|---|---|
| 0 | 79.74 | 2 |
| 10 | 4.14 | 0 |
| 50 | 4.2476 | 0 |
| 300 | 4.2476 | 0 |

It collapses immediately to the small single-soliton state.

The small state, by contrast, exists under both. Seeded with a spike:
periodic → 4.2476, Dirichlet → 4.3805, both stationary.

**So: the small zero-mass soliton exists under either boundary condition. The
large massive state exists only where the boundary flux releases the ∫φ_X = 0
constraint.**

---

## 2. Mass is nonzero under Dirichlet

First setting in this project where ∫φ_G can be anything but zero.

| t | ∫φ_G | ∫φ_X | max φ_X |
|---|---|---|---|
| 50 | 7.218 | 118.9 | 79.7244 |
| 150 | 13.1966 | 225.40 | 79.7397 |
| 300 | 13.1966 | 225.40 | 79.7397 |
| 600 | 13.1966 | 225.40 | 79.7397 |

Converged and stationary.

Bookkeeping check. Integrating the steady G equation with Dirichlet boundaries
leaves a flux term:

    ∫φ_G = D_G[φ_G']₀ᴸ + k₋₂∫φ_X

Measured φ_G'(0) = +4.564, φ_G'(L) = −4.564, so D_G[φ_G'] = −9.128, and
k₋₂∫φ_X = 22.54. Predicted ∫φ_G = 13.41 against 13.20 measured — 1.6%, the gap
being the first-order one-sided derivative estimate.

---

## 3. The reversal

TEST_2 concluded that k₋₂ — the feedback LaViolette identifies as enabling
localized structures — monotonically destroys them, and that this contradicted
the theory's own account of its mechanism.

That conclusion was reached by measuring **pattern amplitude** under **periodic**
boundaries. Both choices were wrong:

- amplitude is not the physically meaningful quantity; subquantum kinetics
  identifies the particle's mass with ∫φ_G
- under periodic boundaries ∫φ_G is identically zero for *every* stationary
  solution, so the quantity of interest could not vary at all

Redone under Dirichlet boundaries, measuring mass (A=0.5, D_Y=50, L=64, N=255,
dt=0.001, B=1.25·B_c, t=300):

| k₋₂ | B_c | peak φ_X | **∫φ_G (mass)** | spikes |
|---|---|---|---|---|
| 0.00 | 1.14651 | 80.4644 | **0.000000** | 2 |
| 0.01 | 1.14722 | 80.3923 | 1.328829 | 2 |
| 0.10 | 1.15336 | 79.7397 | 13.196626 | 2 |
| 0.30 | 1.16656 | 78.3304 | 39.004126 | 2 |
| 1.00 | 1.20744 | 73.7396 | 123.857120 | 2 |
| 3.00 | 1.29860 | 63.2979 | 331.950135 | 2 |
| 10.00 | 1.51875 | 0.1285 | — structure destroyed | 0 |
| 30.00 | 1.93696 | 0.0001 | — structure destroyed | 0 |

**Mass rises monotonically from exactly zero to 332 as k₋₂ goes from 0 to 3**,
then the structure is destroyed somewhere between k₋₂ = 3 and 10.

At k₋₂ = 0 the mass is exactly 0.000000, as it must be: the G equation becomes
∂G/∂t = D_G∇²G + k₁A − G with no X source, so φ_G ≡ 0 identically. **Without
the feedback the structure still exists but has no gravitational signature at
all — it is not a particle in the theory's sense.**

### Against the text

> "The reverse reaction rate in Reaction (8b), however, is set sufficiently
> large as to produce a feedback that allows this system to generate localized
> dissipative space structures."

Measured on mass under the boundary conditions the theory specifies, this holds.
k₋₂ > 0 is *necessary* for the soliton to have any mass, and larger k₋₂ gives
more of it. There is also an upper limit he does not mention — past k₋₂ ≈ 3–10
the structure is destroyed — so "sufficiently large" describes a window rather
than a monotone requirement.

The TEST_2 amplitude trend was not wrong as far as it went: peak φ_X does
decline with k₋₂ (80.5 → 63.3). It simply is not the quantity that matters.

---

## 4. What this says about the method

The error was not arithmetic. Every number in TEST_2 is reproducible and the
solver was correct. The failure was choosing an observable that was easy to
measure instead of the one the theory is about, and then testing it in the only
setting where that observable is structurally incapable of varying.

A near-exact monotone trend across 54 parameter points looked like strong
evidence. It was strong evidence about pattern amplitude, which nobody claimed
anything about.

Before measuring a trend, check that the quantity can vary in the setting you
are measuring it in.

---

## 5. Limitations

These numbers come from one parameter set (A=0.5, k₁=k₃=k₅=1, D_G=D_X=1,
D_Y=50), one domain (L=64, N=255), one time step (dt=0.001), in 1D.

**Convergence of the mass values is not established.** TEST_4 found Dirichlet
amplitudes still climbing as dt halved at t=150. Here the state is stationary in
*time* at dt=0.001 (identical at t=150, 300, 600), but dt and dx refinement of
∫φ_G has not been done. The qualitative result — mass is exactly zero at
k₋₂ = 0 and grows with k₋₂ — follows from the structure of the equations and is
safe. The specific numbers are provisional.

The upper cutoff (structure destroyed between k₋₂ = 3 and 10) has not been
located or checked for resolution dependence.

---

## 6. Next

1. **dt and dx refinement of the mass table.** The headline is now quantitative,
   so the numbers need the same convergence treatment the periodic soliton got.
2. **Locate the upper k₋₂ cutoff** and determine whether it is physical or a
   resolution artifact.
3. **Does mass scale with anything recognisable?** ∫φ_G against peak amplitude,
   spike count, and domain size would show whether it behaves like an extensive
   particle property.
4. **Re-examine the G-peak vs G-well question** (TEST_3 §4.1) under Dirichlet
   boundaries. That was also measured in the zero-mass periodic setting and may
   reverse for the same reason.
5. Pulver & LaViolette (2013) — now more valuable than ever, since there is a
   quantitative mass curve to compare against.

Item 4 deserves emphasis. Two of this project's three "discrepancies with the
theory" were artifacts of the periodic setting. The third should be assumed
suspect until re-measured.
