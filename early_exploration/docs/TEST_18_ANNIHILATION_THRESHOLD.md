# Test 18 — mapping the close-range outcome, not just "merge happens"

**Starting point:** TEST_12 found that two same-polarity solitons merge
into one below separation ~50, bind at a stable separation of 62.5, and
feel nothing past ~70. TEST_13 separately found that *symmetric* squeezing
on a ring annihilates both solitons rather than merging them — a
different outcome than the open-line "merge" case. This test maps the
open-line outcome properly across separation, to see if annihilation is
really about symmetry or just about starting close enough.

**Note on this writeup:** the first version of this test had a real bug —
`d_sep` (a physical length) was being used directly as a number of grid
points, instead of being converted via `/dx`. Every separation tested was
actually ~4x smaller than intended, and every single one annihilated,
which looked at first like a real (if surprising) contradiction of
TEST_12. Caught by comparing against the already-known merge behavior,
fixed, and rerun — reported below are the corrected, actually-intended
separations.

---

## Method

Same setup as TEST_12 (place two copies of the known soliton template,
centered symmetrically around the domain midpoint, at separation d;
evolve for T=400 in the established working corner). Also checked a
slightly asymmetric placement (midpoint offset by 5% of d) at several
separations, to see whether breaking the exact symmetry changes the
outcome.

## Results

| d | outcome | peaks | core amplitude |
|---|---|---|---|
| 5 | annihilated | 0 | 0 |
| 10 | annihilated | 0 | 0 |
| 15 | annihilated | 0 | 0 |
| 20 | annihilated | 0 | 0 |
| 25 | annihilated | 0 | 0 |
| 30 | annihilated | 0 | 0 |
| **35** | **survived (merged)** | 1 | 2.035 |
| 40 | survived (merged) | 1 | 2.032 |
| **45** | **survived (two)** | 2 | 1.948 |
| 50 | survived (two) | 2 | 1.979 |
| 55 | survived (two) | 2 | 2.001 |

Asymmetric placement (5% offset) at d=15, 25, 35, 45 gave **identical**
outcomes to the symmetric case at every separation tried — annihilate,
annihilate, merge, survive-as-two. Breaking the exact symmetry doesn't
change which regime you land in, at least for this small an asymmetry.

## Three regimes, not two

- **d ≲ 30: mutual annihilation.** Both solitons vanish completely.
  TEST_13's ring finding (symmetric squeeze → annihilation) isn't a
  special ring effect at all — it's just what close range does, with or
  without a ring, with or without exact symmetry. TEST_12's framing of
  this regime as "merge" undersold it: close enough, and nothing survives.
- **30 ≲ d ≲ 42: merge into one survivor**, at essentially the single-
  soliton amplitude (2.03-2.04) — consistent with TEST_12.
- **d ≳ 42: both survive as two distinct peaks**, evolving toward (not
  yet necessarily reaching, within T=400) the known bound separation of
  62.5, with amplitude dipping slightly below the single-soliton value
  (1.95-2.00) the closer they still are.

So the real picture is a three-way split by starting separation —
annihilate, merge, or stay distinct — and the previously-reported
"merge below 50" was actually "merge in a band, annihilate below it,"
with the true transition into pair-survival happening around d≈42-45,
not 50.

## Honest status

A genuine refinement of TEST_12, not a contradiction of it once the bug
was fixed — but the refinement changes the headline: there are three
outcomes close-range, not two, and the "merge" region is a narrower band
(roughly 30-42) sitting between annihilation (below) and distinct
survival (above), not a single boundary at ~50. Symmetry doesn't appear
to be the deciding factor for which of the three happens — separation
alone was enough to reproduce TEST_13's annihilation result on the open
line, no ring or forced symmetry required.

**Not yet done:** tighten the two transition boundaries (closer sampling
near d≈30-35 and d≈42-45); check whether a larger asymmetry (not just
5%) can push a case from one regime into another; check whether this
three-regime structure is specific to this parameter corner or general.

## Files

- `annihilation_test.py` — sweeps separation (and a small asymmetry),
  classifies the outcome as annihilated / merged / survived-as-two
