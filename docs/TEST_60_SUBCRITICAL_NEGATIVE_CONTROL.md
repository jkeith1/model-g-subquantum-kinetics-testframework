# Test 60 — the negative control: making the law fail on purpose

TEST_47, 57, and 59 all confirmed amp~sqrt(mu) near a *supercritical*
Turing bifurcation, in three structurally different systems. That
raises the obvious next question: is this law actually specific to
supercritical bifurcations, or does it just show up in anything you
simulate? The only way to answer that honestly is to build a system
engineered to break the precondition and see whether the law actually
breaks with it.

(An oscillatory/Hopf-type instability was considered and rejected as
the negative control — the same normal-form argument that gives
amp~sqrt(mu) for a stationary pattern gives the identical law for an
oscillation amplitude near a *supercritical* Hopf point. That would
have just been a fourth confirmation wearing a different label, not a
real test of specificity.)

## The actual negative control: flip supercritical to subcritical

One sign change and one added term to TEST_59's equation:

    du/dt = r*u - (1 + d^2/dx^2)^2 u + b*u^3 - u^5      (b=1.6)

Same linear operator (still r_c=0 exactly at k=1) — the only change is
that the cubic term now feeds growth instead of saturating it, so the
quintic term has to arrest it. This flips the bifurcation from
supercritical to subcritical, and a single-mode Galerkin projection
(same method as TEST_59) predicts a genuinely different structure:

- **A fold** at r_fold = -9b²/40 = -0.576. Below this, no nonzero
  pattern state exists at all, stable or not.
- **A finite jump, not a continuous onset**: at r=0 exactly — the
  linear threshold — the nonzero branch already has amplitude
  A=sqrt(6b/5)≈1.386, not zero.
- **Bistability** between r_fold and 0: u=0 and the large-amplitude
  branch are *both* locally stable. Final state becomes a function of
  initial condition, not of r alone — something structurally
  impossible in TEST_47/57/59, where the final amplitude was always a
  unique function of the control parameter.

## Result A — noise sweep (does amplitude trace a smooth curve through zero?)

| r | amp from tiny noise | predicted upper branch |
|---|---|---|
| −0.6 to 0.0 (8 values) | **0.0000, flat, every single one** | 1.14 → 1.39 (branch exists, isn't reached) |
| +0.05 | **0.993 — instant jump** | 1.40 |
| +0.1 to +0.3 | 1.00 → 1.04 | 1.41 → 1.46 |

Amplitude sits at exactly zero for every r from −0.6 through 0.0
inclusive — including right at the linear threshold, where a
supercritical system would just be starting to grow — then jumps
straight to ~1.0 the instant r goes positive. No continuous sqrt(mu)
onset. The law doesn't weaken near r=0; it doesn't apply, and the data
shows a discrete jump exactly where theory says one should be.

## Result B — direct hysteresis check

Same r=−0.3 (strictly inside the fold-to-zero bistable window),
two different initial conditions:

| initial condition | final amp | predicted |
|---|---|---|
| tiny noise | 0.0000 | decay to 0 (stable) |
| seeded near upper branch | 0.9039 | stay large (predicted 1.2746) |

Identical control parameter, two different stable final states, purely
from initial condition — bistability, confirmed directly, not inferred.

## Honest status — where the quantitative prediction fell short

The predicted upper-branch amplitudes (1.27–1.46) ran 15–30% above what
was actually reached (0.90–1.04). This is a real limitation of the
single-mode Galerkin projection, which ignores harmonic feedback (the
3rd/5th harmonics the cubic/quintic terms generate) — a correction that
matters much more here than in TEST_59, because these are larger-
amplitude states sitting close to a fold, where the dynamics are
inherently more nonlinear. The qualitative predictions the test was
actually built to check — jump discontinuity at r=0, and genuine
bistability in the fold region — both came through exactly as
predicted. Only the precise branch amplitude needed a cruder
approximation than the supercritical case did.

## What the four systems together show

| System | Bifurcation | amp~sqrt(mu)? |
|---|---|---|
| Model G (TEST_47) | supercritical Turing | yes |
| Brusselator (TEST_57) | supercritical Turing | yes |
| Swift-Hohenberg (TEST_59) | supercritical Turing | yes — matches the exact analytic coefficient |
| Subcritical SH (TEST_60, this test) | subcritical Turing | **no — jump + hysteresis, as predicted** |

Three unrelated supercritical systems obey the same law, one matching
a derived constant to a tenth of a percent; the one system deliberately
built to violate the law's own precondition fails it in exactly the
specific way theory predicts (not randomly, not partially) — a
threshold jump and bistability, not a weaker sqrt curve. That is what a
falsifiable claim looks like when it's actually been tested both ways.

## Files
`sh35_subcritical.py`, `sh35_tests.py`, `sh35_tests_result.json`.
