# Test 33 — seed two bumps on the loop; get a 328-site crystal instead

The plan: seed two bumps close together (60 units apart, well within
interaction range) on TEST_31's working loop (bulk advection + feed-gate
kick), to see whether they'd merge, or compete for the single kick the
gate hands out each pass — a direct test of whether the Ostwald-ripening
competition TEST_26/27 found in the natural burst-and-coarsen sequence
shows up here too.

One thing worth flagging before the result: because advection moves the
*entire field* rigidly, two bumps seeded far apart can never catch up to
each other — they keep a fixed separation forever. That's why they were
seeded close together this time, to force real interaction instead of
two objects riding the belt in parallel, never meeting.

## What actually happened

Neither bump survived to interact on its own terms. Both decayed within
the first ~15 time units (same fate as every bare Gaussian seed in this
corner — it isn't a real soliton shape, so it just relaxes). What
mattered instead was the corner itself: FRAC=1.05 is supercritical
everywhere, and the whole domain is linearly unstable — exactly the
global-burst behavior TEST_26/27 already established. Ambient noise
tipped the whole ring into pattern formation starting around t≈75–90,
and it didn't stop at a few discrete structures:

| t | peak count |
|---|---|
| 70 | 0 |
| 80 | 111 |
| 90 | 300 |
| 100 | 335 |
| 110–500 | locked at **328**, unchanging |

That's a full-domain Turing lattice, not two solitons. And it's a
genuinely different outcome from TEST_26/27's non-advected burst, which
visibly **coarsened** (81 → 1 components in the 2D run; 451 → 1 in 3D).
Here, once the lattice formed, it held at exactly 328 peaks for the
remaining ~400 time units with zero further coarsening — advecting and
getting occasionally fed (6 kicks total over the run) as one rigid,
unchanging crystal.

## The tie-back that makes this worth keeping

Two numbers line up with earlier results in a way that isn't a
coincidence:

- **Spacing**: median peak spacing is exactly 3.0 grid units — the same
  critical Turing wavelength TEST_27 found in the 3D crystallization
  (|k| ≈ 2.03–2.16 → wavelength ≈ 3).
- **Amplitude**: each site's max/min (7.191 / −11.989) matches TEST_31's
  single circulating soliton (7.190 / −11.971) to three significant
  figures.

So this 328-peak structure isn't a new object — it looks like **328
copies of TEST_31's exact same unit**, packed at the medium's own
natural wavelength, all advecting and being fed together as one rigid
crystal. The loop didn't create a new kind of structure; it mass-produced
the one from TEST_31 at the density the medium wants.

## Why it didn't coarsen (honest, unresolved)

TEST_26/27's bursts coarsened fast (within tens of time units) without
advection. This one locked in and stayed locked for 400+ time units with
advection and intermittent feeding running the whole time. Possible
reasons, not yet distinguished: (1) 1D coarsening is generically much
slower than 2D/3D in pattern-formation theory — curvature-driven
Ostwald ripening has less to act on in one dimension, so "it would
coarsen eventually, just not within 400 time units" is plausible but
unconfirmed; (2) the periodic small energy injections from the feed gate
could be actively arresting coarsening by topping up whichever site is
largest right when it's weakening, which would make the loop mechanism
not just a feeder but a pattern-stabilizer. Distinguishing these needs a
direct control: the same 1D burst with advection but with the feed gate
disabled entirely, run for the same 400+ time units.

## Honest status

- Real, reproducible, measured result — not what was being looked for
  (soliton-vs-soliton competition), but a cleaner and more informative
  one: this parameter corner doesn't support two independent discrete
  objects coexisting at low density; it supports a whole lattice at a
  fixed, medium-determined density, and once formed, the loop carries
  that entire lattice indefinitely rather than letting it coarsen the
  way it did without advection.
- The soliton-vs-soliton competition question is still open — it would
  need either a genuinely subcritical bulk (where discrete solitons can
  exist as finite, non-filling structures, like TEST_9's corner) carried
  around a loop, or a much more sparsely-seeded supercritical run that
  somehow avoids triggering the full-domain instability, which may not
  be achievable at this frac at all.
- The "does feeding arrest coarsening" question is new, concrete, and
  directly testable with a no-feed control run — the most interesting
  immediate follow-up this result raises.

## Files
`loop_two_bumps_test.py`, `loop_two_bumps_log.txt`, `loop_two_bumps_history.json`.
