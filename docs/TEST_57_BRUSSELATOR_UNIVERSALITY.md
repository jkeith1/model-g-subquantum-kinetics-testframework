# Test 57 — does Model G's near-threshold scaling belong to Model G, or to something bigger?

TEST_47 found that Model G's locked pattern amplitude climbs smoothly
with FRAC (= B/B_crit). Amplitude-equation theory (standard since the
1960s-70s, see Cross & Hohenberg's review) predicts that *any*
reaction-diffusion system undergoing a simple supercritical Turing
bifurcation should obey amplitude ~ sqrt(mu), mu = distance above
threshold, near onset — a consequence of the generic cubic normal form
near a stability-exchange, not a Model G-specific fact.

This is a question worth actually checking rather than assuming: is
Model G's amplitude curve evidence of something universal, or just a
coincidence of its own equations?

## Method

Picked a genuinely different system — the Brusselator (2 species, not
3; different nonlinear coupling: u²v, not X²Y) — and ran the identical
procedure TEST_47 used on Model G: same FRAC values, same lock duration,
fit amp = C·sqrt(mu) using only the near-threshold points (FRAC≤1.5),
then check how the fit holds up extrapolating to FRAC=5.0.

`brusselator_rosenbrock.py` — same ROS2 + spectral-diffusion scheme as
`modelg_rosenbrock.py`. Its own B_crit was found by bisection and its
own dispersion relation checked before trusting any of its output
(trace(J)<0, confirming Turing not Hopf; B_crit=5.28561 at A=4.5,
Du=1, Dv=12, matching the standard Brusselator stability condition).

## Result

| FRAC | fit error (near-threshold, used in fit) | extrapolated error |
|---|---|---|
| 1.05 | +3.0% | — |
| 1.2 | −3.2% | — |
| 1.5 | +1.0% | — |
| 2.0 | — | +10.6% |
| 3.0 | — | +15.8% |
| 5.0 | — | +19.6% |

Same qualitative signature Model G showed in TEST_47: tight (a few
percent) near threshold, growing deviation extrapolating to 5x — the
expected universality fingerprint, now confirmed in a system with a
different species count and a different nonlinear term.

## What this does and doesn't show

This is one data point for "Model G's near-threshold behavior isn't
special to Model G" — it shows the same qualitative law in a second,
independently-built system. It is not, by itself, strong confirmation;
see TEST_59 for a much sharper quantitative check (an exact theoretical
coefficient, not just a fitted shape) and TEST_60 for the complementary
negative control.

## Files
`brusselator_rosenbrock.py`, `brusselator_frac_sweep.py`,
`brusselator_frac_sweep_result.json`.
