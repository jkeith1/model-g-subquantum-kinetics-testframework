# Test 36 — "how do we feed the lattice to make it solid?"

TEST_34 already showed the 328-site lattice doesn't need feeding to
survive — it was already locked and unchanging for 400+ time units
with zero kicks. So the real question "feeding to make it solid" was
pointing at isn't survival, it's **structural integrity under damage**:
if you knock a hole in it, does it heal, and does feeding help?

## Method

Rebuilt the exact TEST_33/34 lattice (same seed, same corner) up to
t=200, where it's fully locked at 328 peaks. Then wiped a 30-unit span
(≈10 sites, ~9 peaks lost) to flat background — a real hole. Ran two
branches from that identical damaged starting point for 300 more time
units: one with no feeding at all, one with the same single-gate kick
mechanism from TEST_31/33.

## Result

It heals almost immediately, and feeding changes nothing.

| | unfed | fed (4 kicks over 300 units) |
|---|---|---|
| peaks right after damage (t=0.5) | 319 | 319 |
| peaks healed by t≈15–20 | 327–328 | 327–328 |
| peaks at t=300 | 328 | 328 |
| gap fraction at t=300 | 0.0080 | 0.0080 |

Both branches land on the exact same final state. The damage closes
almost entirely within 15-20 time units on its own — the surrounding
medium (still supercritical) just regrows the missing peaks the same
way the original lattice formed from noise, because the physics that
builds the structure doesn't care whether the gap came from initial
noise or from deliberate damage. The four kicks the fed branch received
did not measurably speed this up, slow it down, or change the outcome.

## The honest answer to "how do we feed it to make it solid"

We don't need to, and feeding doesn't do it. The lattice's solidity
isn't something an external feed creates or maintains — it comes from
the medium being supercritical everywhere, which makes the pattern
self-forming and self-repairing by the same mechanism (the Turing
instability growing structure wherever the local field dips below the
critical threshold). Feeding one site occasionally, as tested here and
in TEST_33/34, is simply irrelevant to a system that already regenerates
itself. "Solid" was already the right word — it just isn't something
you feed into existence; it's a property of this parameter corner
itself.

## What would actually matter, if "solid" means something else

- **If "solid" means resistant to a MUCH bigger wound** (not 10 sites but
  half the ring wiped out) — not tested here, and plausible that healing
  slows or fails past some damage-size threshold, the way TEST_26's
  subcritical corner never nucleates at all without a large-enough push.
- **If "solid" means permanent against the slow, very-long-horizon
  question TEST_34 left open** (does it ever coarsen past 500 time
  units) — feeding still doesn't bear on that; it would need a much
  longer run, fed or not, since this test shows feeding is inert either
  way.
- **If "solid" means resistant to the kind of thing that actually broke
  structures in this project** (TEST_35's sharp collapse thresholds) —
  that's a property of isolated solitons outside a supportive lattice,
  not of the lattice itself, which has never been shown to collapse by
  anything short of removing k5 (TEST_28) or toggling it in time
  (TEST_29).

## Files
`lattice_damage_test.py`, `lattice_damage_log.txt`,
`lattice_damage_unfed.json`, `lattice_damage_fed.json`.
