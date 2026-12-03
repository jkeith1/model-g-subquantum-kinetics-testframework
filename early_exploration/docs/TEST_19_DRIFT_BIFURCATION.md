# Test 19 — does this project's soliton ever start moving on its own?

**Framing.** TEST_15 showed a one-time kick can't move a soliton in this
system — no inertia, so a "push" just gets absorbed. That leaves a
different, better-grounded question open: in real dissipative-soliton
systems (documented in Purwins' gas-discharge plasma filaments), a
*stationary* soliton can become spontaneously unstable to motion as a
control parameter crosses a threshold — a **drift bifurcation** — with no
kick needed at all, just an infinitesimal generic perturbation tipping an
already-unstable stationary state into motion. This searches for that,
directly, rather than assuming TEST_15's "no inertia" result rules it out
(a drift bifurcation isn't about inertia — it's about the stationary
state itself losing stability to a translating one).

## Method

Seeded the known stationary soliton template, added tiny generic
(non-directional) noise (1e-4, far smaller than any deliberate kick in
TEST_15), and ran for 600 time units with **no applied force of any
kind**, tracking peak position. Swept the control parameter (frac of
B_c, the project's standard bifurcation knob) from 0.80 to 0.90 — crossing
and extending past the pinning-band edges reported in TEST_9 (~0.84–0.86).

## Results

| frac | outcome | net drift |
|---|---|---|
| 0.800 | decayed to flat by t=100 | — |
| 0.820 | survives, amp 1.79 | 0.00 |
| 0.835 | survives, amp 1.92 | 0.00 |
| 0.840 | survives, amp 1.96 | 0.00 |
| 0.845 | survives, amp 2.00 | 0.00 |
| 0.850 | survives, amp 2.04 (baseline) | 0.00 |
| 0.855 | survives, amp 2.08 | 0.00 |
| 0.860 | survives, amp 2.12 | 0.00 |
| 0.865 | survives, amp 2.15 | 0.00 |
| 0.880 | survives, amp 2.26 | 0.00 |
| 0.900 | survives, amp 2.40 | 0.00 |

Zero drift at every single point tested, across the entire range from
just above decay (0.80 fails, 0.82 survives) out to 0.90 — including well
past both edges of the pinning band TEST_9 reported. The soliton's
amplitude climbs smoothly and monotonically with frac (1.79 → 2.40), but
its position never moves from where it was seeded, to the precision this
measurement can detect (fitted velocity exactly 0 at every frac, not just
small).

## What TEST_9's "front creep" actually was

This result clarifies something TEST_15 had only inferred: TEST_9's front
creep was a property of a **front** (an extended boundary between two
different states of the medium, sweeping through space as one phase
consumes the other) — not a soliton drifting. A front moving at constant
speed because one side is thermodynamically favored over the other is an
entirely different phenomenon from a *localized* soliton losing
translational stability. This test shows directly that the project's
actual solitons don't do the latter, anywhere in the only range where
they exist at all (frac must stay above ~0.80–0.82 or the soliton simply
decays, and there's no sign of any transition to drift before hitting
that decay boundary).

## Honest status

**A clean, well-scoped negative result.** Scanning the one parameter this
project has consistently used as its bifurcation knob, across the
soliton's entire range of existence, from just above the decay threshold
to well past where TEST_9's pinning-band language suggested something
interesting might happen — nothing drifts. Combined with TEST_15 (no
kick-induced motion either), this closes the "can a soliton move"
question for this parameter corner about as thoroughly as a finite set of
numerical experiments can: no mechanism tried — not a push, not
approaching the edge of existence — produces sustained translational
motion. If drift bifurcations exist in Model G at all, this corner and
this one-parameter scan didn't find where.

**Not tried:** varying D_X or D_Y (the diffusion ratio, which is the knob
tied to drift bifurcations in the Purwins literature this project cited,
not frac) would require rebuilding the soliton from scratch at each value
rather than reusing one template, since the soliton's shape itself
depends on those constants — a real next step, not yet done.

## Files

- `drift_test.py` — unkicked soliton + tiny noise, scanned across frac,
  peak-position tracking with periodic unwrapping
