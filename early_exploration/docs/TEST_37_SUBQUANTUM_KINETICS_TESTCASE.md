# Test 37 — the lattice as a test case for the original mass question

TEST_28 proved a theorem: any EXACTLY static Model G state, for any
k5≠0, must have zero net ⟨φ_X⟩ and ⟨φ_G⟩. TEST_33/34's 328-site lattice
locked in (peak count frozen) and sat at a nonzero mean (−0.01061)
without visibly shrinking over 400 time units — but that run was being
advected, and rigid translation trivially preserves the mean of a
periodic field regardless of its value, so it was never a clean test of
the theorem. This is the clean version: identical lattice, zero
advection, run to ~2100 time units — four times longer than before —
watching only whether the mean decays toward zero (consistent with the
theorem, just slow) or holds at a fixed nonzero value (which would mean
this "locked" lattice isn't actually an exact fixed point of the
equations, despite looking completely frozen in every other respect).

## Result

It holds at a fixed nonzero value. Precisely:

| t | ⟨φ_X⟩ |
|---|---|
| 120 | −0.010628 |
| 400 | −0.010606 |
| 800 | −0.010616 |
| 1200 | ~−0.010620 |
| 2000 | −0.010624 |
| 2080 | −0.010624 (unchanged) |

By t≈2000 the mean has stopped moving even in the sixth decimal place.
It is not trending toward zero — if anything it drifted very slightly
*away* from zero early on (−0.010591 at t=140 → −0.010624 by t=2000)
before flattening completely. Peak count stayed at exactly 328 the
entire time; this is not a slowly-dissolving transient, it's a settled
state by every measure available.

## What this means, stated carefully

This is a genuine, reportable tension, not a violation of the theorem
— the theorem is exact and the derivation holds. What this shows is
narrower and more interesting: **a configuration that looks completely
static (frozen peak count, frozen amplitude, frozen mean, for
thousands of time units) is not the same thing as an exact,
point-by-point fixed point of the PDE.** Something in this lattice must
still be evolving at a level finer than what peak-counting or bulk
statistics can see — each site's exact profile, phase, or the precise
boundary where the ring's length (1000 units) doesn't divide evenly by
the lattice's natural wavelength (≈3.0–3.05 units, so ≈327.9 periods
fit exactly — not 328). That mismatch has to go somewhere, and it may
be sitting in a slow, permanent, low-level adjustment that never
reaches an exact equilibrium on any timescale this project has run.

## Why this is the right test case for the original question

Subquantum kinetics wants locally-created matter that persists with
real, nonzero mass. TEST_28 said: if it ever becomes truly static, its
net mass must vanish. This result says the practical version of
"static" that a real self-organizing system reaches — locked structure,
frozen statistics, no visible change for thousands of time units — can
still carry a nonzero mean indefinitely, because "looks static" and "is
exactly static" are different claims, and the equations only force the
zero-mass result on the second one. If this generalizes, it's a
genuine out: a system doesn't need to literally never change to have
persistent nonzero mass — it only needs to never finish settling, in a
way too slow to ever show up as "still happening." That's a much
weaker and more achievable condition than exact time-independence, and
it's exactly what subquantum kinetics would need.

## Honest status

- Real result, not an assumption: the mean was tracked directly,
  without advection, for ~2100 time units — about 30× the lap-time
  scale of other tests in this project — and it demonstrably flattens
  at a nonzero value rather than decaying.
- Not resolved: whether "flattens" really means "never changes again"
  or just "changes too slowly to see in 2100 time units." The tiny
  residual drift in `min(φ_X)` (still moving in the third decimal at
  the point this run was stopped) suggests the full field hasn't
  completely stopped evolving even though the mean has. A much longer
  run, or an exact residual-based convergence check (measuring
  |dφ/dt| pointwise rather than watching summary statistics), would
  settle this more rigorously.
- Not resolved: whether the ring's length-vs-wavelength mismatch
  (1000 / 3.05 ≈ 327.9, not an integer) is actually the mechanism
  forcing a permanent nonzero residual, or a coincidence. TEST_38 found
  independent evidence this commensurability issue is real and
  consequential (see below), which makes it the leading explanation,
  but it hasn't been directly proven here.

## Files
`lattice_mass_longrun.py`, `lattice_mass_longrun_log.txt`.
