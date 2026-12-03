# Test 40 — the ideal-loop sweep: does ring length predict a "better" lattice?

LATTICE_SYNTHESIS.md proposed turning TEST_39's one-off L=900-vs-L=1000
comparison into an actual map: sweep ring length, and for each one
measure (a) how cleanly it locks in from noise, (b) its final peak
count and spacing, and (c) whether single-wound and two-far-wound
healing lose a peak. The hope was to find a predictive rule — e.g.
"loses a peak" tracks some specific commensurability measure — that
would let us say which loop length is closest to "ideal."

## Method

Four new ring lengths (850, 950, 1050, 1100), same corner (A=14,
FRAC=1.05), same two-bump-plus-noise seed, same procedure as
TEST_38/39: lock for 200 time units, snapshot, then from that identical
locked state run two branches for 200 more time units — one wound at
the midpoint, and two wounds at proportional positions (L×0.4, L×0.65).
Combined with the already-known L=900 and L=1000 points from TEST_38/39
for a six-point map.

## Result: the six-point table

| L | locked npeaks | mean spacing | single heals to | far heals to | lost (single) | lost (far) |
|---|---|---|---|---|---|---|
| 850 | 280 | 3.0357 | 280 | 278 | 0 | **2** |
| 900 | 296 | 3.0405 | 296 | 296 | 0 | 0 |
| 950 | 311 | 3.0547 | 311 | 311 | 0 | 0 |
| 1000 | 328 | 3.0488 | 328 | 327 | 0 | **1** |
| 1050 | 347 | 3.0259 | 346 | 346 | **1** | **1** |
| 1100 | 364 | 3.0220 | 363 | 364 | **1** | 0 |

Lock-in overshoot (peak count during the noise-to-lattice burst, before
settling to its final value) for the four new lengths:

| L | overshoot peak | settles to | overshoot magnitude |
|---|---|---|---|
| 850 | 284 (t≈95) | 280 | 4 |
| 950 | 320 (t≈100) | 311 | 9 |
| 1050 | 351 (t≈95–100) | 347 | 4 |
| 1100 | 367 (t≈100–105) | 364 | 3 |

## This did not give the clean rule we were hoping for

TEST_38/39's framing was a clean dichotomy: single wounds always heal
fully, and only the two-far-wounds case sometimes loses a peak,
depending on the ring. That framing **breaks** at L=1050 and
especially L=1100:

- **L=1050**: both single AND far lose exactly one peak — the first
  time a *single* wound failed to fully heal.
- **L=1100**: the single wound loses a peak (363, down from 364) but
  the far-separated double wound heals back to the *full* original
  count (364). That's the reverse of the TEST_38/39 pattern — the
  "harder" disturbance (two disconnected wounds) recovered better than
  the "easier" one (one wound).

So across six ring lengths we now have four distinct outcomes, not
two:
1. Both heal fully (900, 950)
2. Only far loses a peak (1000)
3. Both lose the same peak (1050)
4. Only single loses a peak (1100)

There is no monotonic trend with L, with mean spacing, or with any
simple commensurability measure (L mod 3.0, L mod 3.05, etc.) that
sorts these four outcomes into a predictable order. Two of the
"clean" lengths (900, 950) aren't adjacent in L or in spacing to each
other, and the "both-lose" and "single-loses-only" cases (1050, 1100)
are adjacent in L yet land in different categories.

## What this actually tells us

- **The original commensurability story was real but incomplete.**
  TEST_39 correctly showed the effect is ring-specific, not universal
  — that still holds. But the story was framed as "two disconnected
  wounds sometimes cost a period, one wound never does." That second
  half is now falsified by L=1050 and L=1100. Whatever determines
  healing outcome, it is not simply "how many disconnected regions you
  disturb" — a single wound can trigger the exact same kind of
  global recount a double wound does.
- **There's no simple scalar "ideal loop" metric visible yet.** Lock-in
  overshoot doesn't correlate with healing outcome either (L=950, the
  cleanest healer along with L=900, had the *largest* overshoot of the
  four new lengths — 9 peaks — not the smallest).
- **The honest reading**: whatever decides whether a given healing
  event loses a lattice period is sensitive to something finer-grained
  than ring length alone — likely the exact phase/registration between
  where the wound lands and the lattice's local spacing at that
  moment, which can differ between a midpoint wound and the two
  proportionally-placed far wounds even on the same ring. That's a
  per-event property, not a per-L property, which is a real
  finding (it rules out "pick the right L and this problem goes away"),
  but not the clean design rule LATTICE_SYNTHESIS.md was hoping to
  extract.

## Honest status

- This is a real result, not a null result: six data points is enough
  to **falsify** the clean single-vs-far dichotomy that TEST_38/39's
  two data points suggested. That's useful — it stops anyone from
  over-generalizing a two-point pattern.
- It does **not** yet deliver a predictive "ideal loop" rule. The
  "most stable lattice" question from LATTICE_SYNTHESIS.md section 7
  is still open; if anything, this sweep shows the question needs
  reframing — probably around wound placement/phase relative to the
  local lattice registration, rather than ring length as a global
  property.
- Not tested here: repeating the same L with a different wound
  position (to see if L=1100's "single loses a peak" outcome depends
  on the wound landing at exactly the midpoint, which is the natural
  next falsification test of the "it's about phase, not length" idea
  above).

## Files
`ideal_loop_sweep.py`, `ideal_loop_sweep_log.txt`, `ideal_loop_L850.json`,
`ideal_loop_L950.json`, `ideal_loop_L1050.json`, `ideal_loop_L1100.json`,
`ideal_loop_sweep_summary.json`, `ideal_loop_full_table.json`.
