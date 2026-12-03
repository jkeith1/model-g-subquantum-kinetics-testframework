# Test 31 — the combined mica loop: force the circulation, then feed it

TEST_30 built the feed-gate mechanism correctly but found nothing to
feed a second time — Model G solitons don't self-propel (confirmed
independently by two earlier tests, TEST_19 and TEST_20: no drift
bifurcation anywhere scanned, not via frac, not via the D_Y/D_X
diffusion ratio). The missing piece was motion. This test supplies it
the way the "bend the mica back on itself" image actually describes:
not the structure swimming through a still medium, but the loop itself
physically carrying its contents around — bulk transport.

## Setup

Same A=14 corner, same feed-gate mechanism as TEST_30 (bounded kick,
fires only when the field's peak is in the gate and above threshold,
3-unit refractory period so it can't re-fire mid-kick). Added one new
ingredient: after every diffusion-reaction step, translate the entire
field around the periodic ring by a fixed velocity (15 grid-units per
time unit), computed exactly via the Fourier shift theorem — multiply
the spectrum by a phase factor, inverse-transform back. This is an
*exact* rigid translation, not a numerical approximation with its own
diffusive error; it's the mathematical equivalent of the whole loop of
mica physically rotating, carrying whatever has formed in it along for
the ride. Lap time at this speed: L/v = 1000/15 ≈ 66.7 time units.
Ran to t=600 (≈9 lap-times).

## Result

A structure nucleated (again at a noise-picked location, not the seed),
got carried past the feed gate and kicked on its first pass, and then
kept circulating — completing 7 full laps by t=600, getting re-kicked
every single time it passed through the gate (kicks: 1→2→...→7,
spaced ≈67 time units apart, matching the lap time almost exactly).

By the last few laps the amplitude had **stopped changing**: max =
7.190, min = −11.971, essentially unmoving to three decimals over the
final 100+ time units. This is not the TEST_29 result (a flat number
oscillating in time) and not the TEST_28 divergence (a punctured field
running away) — it's an actual, spatially-structured bump (real peak,
real trough, real width), never static (always translating), carrying a
fixed nonzero mean φ_X (≈ −0.0106, interestingly close to the transient
values TEST_28 measured during the natural burst's coarsening, ≈
−0.0096 to −0.0125) forever, re-topped-up once per lap by exactly enough
to offset whatever it would otherwise lose.

## Why this doesn't contradict TEST_28's theorem

TEST_28's theorem is about **static** states only — it says nothing
about a state that's always moving. This structure is never
time-independent (it's always translating around the ring), so the
theorem's premise never applies, and there's no contradiction. What
changed since TEST_30 is simply that there is now something to feed: a
state that keeps coming back.

## Honest status

- **This is the version of "endlessly power it until something
  happens" that actually works**, in the full sense you were describing:
  not a static, pinned object made immortal, and not a destructured
  pulse flickering in time, but a *moving, intact, repeatedly-fed*
  structure, sustained indefinitely.
- **The caveat that has to be said plainly**: the circulation is not
  something Model G's own equations produce. The bulk-advection term was
  added on top of Model G as an external transport mechanism — literally
  modeling the physical mica loop's own motion, not a prediction that
  falls out of the reaction-diffusion equations by themselves. Model G
  alone, left to its own devices, doesn't make things travel (TEST_19,
  TEST_20) or recirculate (TEST_30). This result is "Model G living on a
  moving loop," not "Model G discovers loops on its own."
- The specific numbers (lap time, kick size, kick location) were chosen
  by hand to make a clean demonstration, not derived from any physical
  constraint — a different velocity or kick size would very likely still
  settle into *some* steady lap-periodic state (the mechanism looks
  robust: feed it a little, lose a little, equilibrate), but that hasn't
  been swept or confirmed.

## Files
`loop_combined_test.py`, `loop_combined_log.txt`, `loop_combined_history.json`.
