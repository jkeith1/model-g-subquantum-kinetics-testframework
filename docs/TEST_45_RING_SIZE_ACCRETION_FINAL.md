# Test 45 — does ring size change the "no accretion" verdict? Complete.

TEST_44 found a clean null result for LaViolette's "matter begets
matter" at L=1000 (328 peaks): boosting one lattice peak's mass by
1-4x dissipates within ~25 time units, and the subsequent trajectory
is statistically identical to an unboosted control. This repeats that
exact protocol — fresh locked lattice, boost one peak by 1x, compare
against a zero-boost control from the identical locked state — at four
other ring lengths to check whether L=1000 was special.

## Full table

| L | locked peaks | control final window mass | boost1x final window mass | |difference| |
|---|---|---|---|---|
| 850 | 280 | -2.7275 | -2.7279 | 0.0005 |
| 950 | 311 | -2.6755 | -2.6796 | 0.0041 |
| 1000 (TEST_44) | 328 | 6.7893 | 6.7900 | 0.0007 |
| 1050 | 347 | -7.6516 | -7.6516 | 0.0000 |
| 1100 | 364 | -7.0546 | -7.0550 | 0.0004 |

## Result: the null result holds at every ring length tested

Every single length — 850, 950, 1000, 1050, 1100 — shows the same
pattern: boosted and control trajectories converge to within 0.0000-
0.0041 of each other by the end of the run, all well inside the
ambient-drift noise band TEST_44 already established (the lattice's
own peaks aren't perfectly uniform, so some slow drift happens with or
without a boost — that's the real source of these tiny residual
differences, not accretion). L=1050 is in fact an exact match to four
decimal places.

## What this means

**"Matter begets matter" (the specific, concrete test of a localized
mass injection into an already-formed lattice) is refuted at every
ring length tested, not just the original L=1000.** This isn't a
coincidence of one particular lattice density or one particular ring
circumference — it holds across peak counts ranging from 280 to 364,
roughly a 30% spread. Whatever structural reason Model G has for
healing a mass injection rather than amplifying it, that reason doesn't
depend on the specific size of the ring or the specific number of
peaks locked onto it.

## Honest status

- All five ring lengths (including the original L=1000 from TEST_44)
  now complete and directly comparable — same corner, same boost
  protocol, same 400-unit extra run, same window-mass tracking.
- Still only tests 1x boost at each length (TEST_44's 2x/4x escalation
  wasn't repeated here) — if a threshold effect exists at larger boosts,
  it hasn't been checked across ring sizes.
- Still only tests this one specific operationalization of the claim
  (a local mass spike in an already-stable lattice). Says nothing about
  initial structure formation or a different corner's parameters.

## Files
`test45_ring_size_accretion.py`, `test45_ring_size_accretion_log.txt`,
`test45_L{850,950,1050,1100}_baseline.npz`,
`test45_L{850,950,1050,1100}_{control,boost1x}.json`.
