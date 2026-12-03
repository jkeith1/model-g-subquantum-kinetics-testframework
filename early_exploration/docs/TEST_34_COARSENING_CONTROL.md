# Test 34 — does feeding arrest the lattice's coarsening, or was it never going to coarsen?

TEST_33 found a 328-site Turing lattice locking in and holding, static
in peak-count, for 400+ time units while circulating the loop and
getting fed six times. Two explanations were on the table: (1) 1D
coarsening is just much slower than the 2D/3D bursts TEST_26/27
measured, so it wouldn't have coarsened in this window regardless; or
(2) the periodic feed kicks were actively propping the lattice up,
topping off whichever site was weakening before it could lose out to
its neighbors. This is the control: identical setup (same two seeds,
same random noise realization, same corner, same bulk advection) with
the feed-gate kick **removed entirely**.

## Result

No feeding, same corner, same seed, same 500 time units — and the
final state is, to measurement precision, **identical** to TEST_33's
fed run:

| quantity | TEST_33 (fed, 6 kicks) | TEST_34 (unfed, 0 kicks) |
|---|---|---|
| peak count at t=500 | 328 | 328 |
| max(φ_X) | 7.191 | 7.191 |
| min(φ_X) | −11.989 | −11.989 |
| mean(φ_X) | −0.01061 | −0.01061 |

The lattice locked in at the same time (t≈110), held at exactly 328
peaks for the entire remaining 390 time units with no feeding
whatsoever, and landed on the same amplitude. The six kicks TEST_33
delivered did nothing detectable.

## Conclusion

**Hypothesis 1, cleanly.** This is just how slowly 1D pattern
coarsening proceeds at this corner — not a timescale feeding was
rescuing it from. The feed gate in TEST_33 was irrelevant to the
lattice's survival; it would have sat there, locked and stable, with
no help at all. This also sharpens TEST_31's result: a single soliton's
sustained circulation there *did* depend on the feed (TEST_30's
unfed attempt showed it just sits, and TEST_28's natural relaxation
shows isolated structures decay slowly on their own) — but once the
system fills up into a full lattice at its natural density, the
collective structure is self-stabilizing and doesn't need external
energy input to persist, at least not on a 500-time-unit horizon.

## A loose end this leaves open

"Doesn't coarsen in 500 time units" isn't the same as "doesn't coarsen,
full stop." TEST_27's 3D burst took tens of time units to coarsen from
hundreds of components to one; this 1D lattice has sat at exactly 328
for nearly 400 time units with no sign of drift. Whether it is a
genuinely permanent crystal or just a very slow-coarsening one that
would eventually reduce over, say, 5,000 or 50,000 time units isn't
settled by this run — that would need either a much longer run or a
direct theoretical argument about 1D curvature-driven coarsening rates
at this spacing, neither of which was done here.

## Files
`loop_no_feed_control.py`, `loop_no_feed_log.txt`, `loop_no_feed_history.json`.
