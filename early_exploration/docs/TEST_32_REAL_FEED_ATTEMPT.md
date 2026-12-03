# Test 32 — swap the hand-injected kick for a real local parameter difference

TEST_31's sustained circulating structure worked, but honestly: the
"feed" was me injecting a fixed blob of mass by hand whenever the peak
crossed a gate. That's a puppet string, not a Model G result. This
test tries to replace it with something the equations themselves could
plausibly do: hold the bulk of the ring mildly **subcritical** (B just
below B_crit — TEST_26 already confirmed zero spontaneous nucleation
there, over 4000 time units, so the background stays genuinely quiet)
and make one narrow patch genuinely **supercritical** — an actual
richer region of the medium, not an artificial kick. If a soliton can
survive the subcritical stretch, get re-amplified by real nonlinear
growth every time it laps through the patch, and settle into a
balance, that's Model G feeding itself.

## What happened

It doesn't survive the trip, and the reason is itself informative.

A plain seeded bump in a subcritical background isn't a soliton — it's
just a generic perturbation relaxing back to the trivial state on the
medium's own fast chemical-relaxation timescale, and that timescale is
not slow unless the background sits *extremely* close to the critical
threshold:

| bulk fraction of B_crit | measured decay time constant |
|---|---|
| 0.90 | too fast to even measure — dead within ~10 time units regardless of distance to the feed patch |
| 0.97 | ≈ 1 time unit |
| 0.999 (0.1% below critical) | ≈ 6.8 time units |

The loop's lap time here is L/v ≈ 66.7 time units. Surviving one lap
with any appreciable amplitude left needs a decay time constant of
order 30+ time units — roughly 4-5× slower than what a 0.1%-subcritical
margin gives. Extrapolating the trend (decay rate scales
roughly linearly with distance from criticality near this kind of
threshold), closing that last gap needs the bulk fraction within
something like 0.02–0.03% of B_crit, not 0.1%.

## Why this matters more than a simple failure

This isn't "it didn't work, try more parameters." It's a real,
quantifiable finding: **a physically self-sustaining version of
TEST_31's loop needs the quiescent medium tuned to within a few parts
in 10,000 of the critical threshold.** That's an extreme fine-tuning
requirement, and it's exactly the kind of thing worth knowing — it says
the gap between "an external pump sustains a circulating structure
easily" (TEST_31, trivial, works at any reasonable kick size) and "the
medium sustains it on its own" (this test) is not a modest tuning
problem, it's a near-knife-edge one. If subquantum kinetics' continuous
creation needs something like this mechanism, this result says the
"ether" would have to sit almost exactly at its own critical point
everywhere a particle is meant to persist — a strong and specific
physical claim, not a free parameter.

## Honest status

- Did not find parameters where the physically-motivated version
  sustains the loop within the time this test spent searching (three
  bulk fractions tried: 0.90, 0.97, 0.999, plus two seed placements).
- Did measure a real, reportable trend (decay time constant vs.
  distance from criticality) rather than just giving up after one try.
- Did not push the bulk fraction all the way to the ~0.9997+ range the
  extrapolation suggests is needed — that's the direct next step if
  this is worth pursuing further, but it starts to run into real
  numerical-precision concerns (how close to a bifurcation point can a
  finite-timestep simulation actually sit before floating-point noise
  itself becomes the dominant perturbation) and the opposite risk
  flagged in TEST_26: getting very close to criticality also makes
  *spontaneous* nucleation from ambient noise more likely elsewhere on
  the ring, which would undermine the "quiet except for the patch"
  premise this whole test depends on.
- TEST_31's result stands as the demonstration that the combined
  mechanism *can* work; this test shows that making it work *without*
  an external pump is a much narrower target, not a free upgrade.

## Files
`loop_real_feed_test.py`, `loop_real_feed_log.txt`.
