# Test 30 — the actual mica-loop idea: a physical ring with a local feed point

The follow-up to TEST_29's clarification: not a global on/off clock, but
a literal loop — bend the medium back on itself (our periodic boundary
already is one) and feed energy into whatever structure passes a fixed
point, the way a recirculating delay line or ring-cavity laser is pumped
lap after lap.

## Attempt 1 — a permanently-open feed zone

Set k5 = 0 inside one fixed, narrow band of space, 0.9 everywhere else,
all the time. Result: it blew up right there — max(φ_X) growing roughly
linearly without bound from the first few time units, whether or not
anything had arrived at that spot yet. This is not a pump, it's a
puncture: removing the only damping term at one location is exactly the
TEST_28 quench mechanism, just localized instead of global. Killed after
confirming the runaway (t≈60, max≈744 and climbing steadily).

## Attempt 2 — a gated kick, firing only when something is actually there

Fixed the obvious flaw: leave k5 = 0.9 everywhere, always (no permanent
hole). Watch one narrow gate in space. Only when the field's peak is
both inside the gate and above a real threshold (0.3, well above the
1e-5 noise floor) does the simulation add one fixed, finite kick of mass
right there — a single bounded boost, not a leak — then wait out a
refractory period before it can fire again.

Seeded one localized bump at x=500 to give the ring something to
circulate. Ran to t≈130 before stopping.

## Result

A structure did nucleate — not at the seeded location (x=500), but
wherever the ambient noise happened to tip first (x≈232), the same
seed-doesn't-matter pattern this project has seen in every nucleation
test so far. It drifted into the feed gate once, around t≈100, and
received its one kick (kicks=1). Then: nothing. For the next 30+ time
units it sat at x=232.2, completely motionless, max(φ_X) unchanged to
three decimals, waiting for a second pass that never came.

**Model G solitons in this corner don't circulate.** They nucleate
wherever noise places them and then stay pinned — there's no built-in
drift, no self-propulsion. This matches earlier work in this project:
getting a soliton to move at all required deliberately forcing it; it
doesn't happen on its own. A recirculating loop only re-feeds something
that keeps coming back to the feed point, and nothing here does that
without being pushed.

## Honest status

- This is a clean negative result, not a dead end from insufficient
  effort — two different feed mechanisms were tried, and the second one
  (the physically correct "kick on passage" version) worked exactly as
  designed; it just had nothing to repeatedly feed, because nothing
  recirculates.
- "Loop it and feed it" is really two requirements stacked together:
  (1) force continuous translation around the ring, and (2) feed it each
  pass. Only (2) was tested in isolation here. The combined experiment —
  explicit forced drift *and* a feed gate — hasn't been built. That's the
  concrete next step if this is worth continuing, but it's a new build
  (reusing the earlier "make it move" forcing), not a quick rerun.

## Files
`loop_feed_test.py`, `loop_feed_log.txt` (attempt 1, confirms the
puncture divergence); `loop_feed_test2.py`, `loop_feed_log2.txt` (attempt
2, the pinned-soliton result).
