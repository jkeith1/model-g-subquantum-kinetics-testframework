# Test 59 — a sharper universality check: does the actual number match, not just the shape?

TEST_47 and TEST_57 confirmed amp~sqrt(mu) *as a shape* in two
reaction-diffusion systems — but a fitted sqrt curve isn't a strong
test on its own; plenty of functions look like sqrt(x) over a short
enough range. A tighter test needs a case with a known, derivable
*coefficient* to check the fit against, not just the exponent.

## Why Swift-Hohenberg

The Swift-Hohenberg equation — a single field, fourth-order spatial
operator, structurally unlike either prior system (not two/three coupled
second-order reaction-diffusion fields):

    du/dt = r*u - (1 + d^2/dx^2)^2 u - u^3

is the textbook equation amplitude-equation theory was originally
derived *from*. Its linear operator in Fourier space is
L(k) = r - (1-k^2)^2, which is maximized at k=1 for any r, where
(1-k^2)^2 vanishes exactly — so the critical point is r_c=0 exactly,
confirmed numerically to 6 decimal places (`swift_hohenberg.py`'s
self-check): lam_max(r=0)=+0.000000 at k=1.0000.

A single-mode Galerkin projection (u=A·cos(x), projecting -u³ onto
cos(x) and dropping the generated 3rd harmonic) gives:

    0 = r·A - (3/4)·A³  =>  A = sqrt(4r/3)  =>  amp = std(A·cos(x)) = sqrt(2r/3) ≈ 0.8165·sqrt(r)

That 0.8165 is not a fitted constant — it's derived by hand before
running anything.

## Result

Fit C·sqrt(r) using only r≤0.1 (7 points total, r=0.02 to 2.0):

| r | amp (simulated) | analytic prediction | diff |
|---|---|---|---|
| 0.02 | 0.1154 | 0.1155 | −0.03% |
| 0.05 | 0.1824 | 0.1826 | −0.07% |
| 0.10 | 0.2578 | 0.2582 | −0.14% |
| 0.20 | 0.3641 | 0.3651 | −0.27% |
| 0.50 | 0.5734 | 0.5774 | −0.68% |
| 1.00 | 0.8054 | 0.8165 | −1.36% |
| 2.00 | 1.1224 | 1.1547 | −2.80% |

**Fitted coefficient (from r≤0.1 only): 0.8156. Analytic prediction:
0.8165. Difference: −0.10%.**

This is a stronger result than TEST_47/TEST_57: not just a curve shape
matching, but a prefactor derived from first principles matching the
simulation to a tenth of a percent, with the error then growing
smoothly and predictably as the extrapolation is pushed 20x past the
fitted range (−0.1% at r=0.1, up to −2.8% at r=2.0).

One extra thing the data caught without being asked for: at r=2.0 the
dominant wavenumber drifted to k=0.950 (from exactly 1.000 at every
smaller r) — the known next-order correction where nonlinear sideband
competition detunes the pattern away from the linear critical mode as
you move further from threshold. Not something this test set out to
check, but a real, independently-expected piece of physics the
simulation reproduced anyway.

## Honest status
Single-mode Galerkin is a leading-order approximation; it is expected
to (and does) degrade at larger r, where higher harmonics matter more.
The near-perfect match at small r is not surprising given the theory —
what's being tested is whether a from-scratch numerical solver
reproduces a known analytic result, which is itself a solver-sanity
check as much as a universality check.

## Files
`swift_hohenberg.py`, `sh_r_sweep.py`, `sh_r_sweep_result.json`.
