# Test 39 — is the "lost peak" tied to this specific ring, or universal?

TEST_38 found something odd: a single wound (or two wounds close
together) always healed back to the original 328 peaks on the L=1000
ring, but two wounds separated by 70 or 220 units both settled
permanently at 327 — one short. The leading explanation offered there
was commensurability: 1000 units doesn't divide evenly by the
lattice's own wavelength (≈3.05), so something has to absorb that
mismatch, and disturbing the lattice in two disconnected places seems
to let it re-settle on a different global count than one connected
disturbance does. That explanation was speculative — it was never
tested against a different ring length. This does that.

## Method

Identical setup, but L=900 instead of 1000 (N scaled to keep the same
grid resolution). Built and locked the lattice (296 peaks this time,
mean spacing 3.0405 — close to but not identical to the L=1000 case's
3.0488, consistent with earlier findings that this corner selects
whichever spacing within its unstable band best fits the box, not one
fixed universal wavelength). Then repeated the same two comparisons:
one wound vs. two wounds separated by 230 units (the "far" case).

## Result: the effect reverses

| ring | single wound | two far-separated wounds |
|---|---|---|
| L=1000 | heals to 328 (full) | settles at **327** (one short) |
| L=900 | heals to 296 (full) | heals to **296** (full) |

At L=900, both the single-wound and the two-far-wounds cases fully
recover the original peak count. The "lose exactly one peak when
healing from two disconnected places" effect from TEST_38 **does not
reproduce** at this different ring length. It's genuinely tied to
*this specific* ring's relationship to the lattice's selectable
spacing, not a universal law of "two separate healing events always
cost one period."

## What this confirms and what it still doesn't explain

**Confirmed**: the commensurability framing was on the right track —
whether a double-wound event loses a peak depends on the specific
ring length, exactly as that hypothesis predicts, and not on anything
universal about having two disconnected wounds versus one.

**Still not explained**: *why* L=1000 happens to be on the "losing"
side and L=900 on the "non-losing" side. That would need either a
precise measurement of the full band of stable spacings this corner
supports (not just the one or two values observed so far) or a sweep
across many L values to map out which ones lose a peak under
two-wound healing and which don't — the natural next step, but a
genuinely bigger undertaking (each L needs its own ~130s lattice build
plus ~150s per branch, so a real sweep is maybe 8-10 ring lengths at
minimum to see a pattern, roughly 30-40 minutes of compute).

## Honest status

- This is a real, clean falsification test: TEST_38's hypothesis made
  a specific prediction (the effect should depend on L), and it held
  up against a genuinely different ring length tested from scratch,
  not a reanalysis of existing data.
- It rules out the alternative explanation that two disconnected
  healing events always cost a period as some generic combinatorial
  rule — that's now directly contradicted by the L=900 result.
- Doesn't yet give a predictive rule for which L values lose a peak
  and which don't — that's the next, bigger step if this is worth
  continuing.

## Files
`lattice_commensurability_test.py`, `lattice_commensurability_log.txt`,
`commensurability_L900_single.json`, `commensurability_L900_far.json`.
