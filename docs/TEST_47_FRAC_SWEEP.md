# Test 47 — stepping out of the corner: how far past threshold can you push before the lattice breaks down?

Every prior test used FRAC=1.05 (B = 1.05×B_crit, 5% past the Turing
threshold) — a deliberate choice, not an arbitrary one: sitting just
barely supercritical means exactly one wavenumber is unstable, which is
*why* the lattice always locks to one clean, repeatable structure. This
tests whether that cleanliness (in particular TEST_42's finding that
even a maximal seeded phase mismatch always heals with zero defects) is
a property of Model G in general, or an artifact of staying close to
threshold. Pushed FRAC up to 1.2, 1.5, 2.0, 3.0, and 5.0 — same corner
otherwise, same ring (L=1000), same seed methodology as TEST_38-40.

## Full table

| FRAC | peaks | mean spacing | spacing std | irregularity (std/mean) | amplitude |
|---|---|---|---|---|---|
| 1.05 (baseline) | 328 | 3.049 | 0.131 | 4.3% | 19.37 |
| 1.2 | 376 | 2.659 | 0.143 | 5.4% | 22.87 |
| 1.5 | 440 | 2.273 | 0.148 | 6.5% | 27.63 |
| 2.0 | 496 | 2.015 | 0.238 | 11.8% | 33.87 |
| 3.0 | 420 | 2.382 | 0.389 | 16.3% | 43.93 |
| 5.0 | 455 | 2.197 | 0.438 | 19.9% | 62.91 |

(baseline row measured directly from TEST_44's saved locked baseline,
not from this script, for an exact apples-to-apples comparison.)

## Three different trends hiding in one sweep

**Irregularity climbs steadily and monotonically** — 4.3% at the
standard corner up to roughly 20% at 5× threshold, a clean, orderly
trend with no jumps. Deeper supercriticality reliably buys you a
sloppier lattice.

**Amplitude also climbs smoothly and monotonically** (19→63) — expected,
more drive power, bigger swings in X.

**Peak count is NOT monotonic** — 328→376→440→496, then it drops back
to 420 at FRAC=3.0 before rising again to 455 at FRAC=5.0. This is the
one genuine surprise in this sweep. The lattice doesn't just pack ever
tighter as you push harder; somewhere past FRAC≈2 the selected density
stops following a single smooth curve. That's consistent with deeper
supercriticality opening up more than one roughly-equally-good locked
density for the same noise seed to fall into (a real, expected feature
of pattern formation once several wavenumbers are close to equally
unstable, rather than one dominating) — but this sweep used a single
noise seed throughout, so it can't yet distinguish "this FRAC genuinely
prefers 420 peaks" from "this seed happened to land in a different
local optimum than the neighboring FRAC values would."

## What this means for TEST_42's "no defects" finding

**Still no fragmentation into separate domains at any FRAC tested, even
at 5× threshold.** It's always one lattice, globally consistent, just a
progressively sloppier one as FRAC grows. That's a real answer to the
original question: TEST_42's finding (growth-stage phase mismatch
always heals, zero persistent grain boundaries) does NOT appear to be a
fragile artifact of sitting barely supercritical — it holds up across
a full order of magnitude in how far past threshold the system sits.
Model G, in this corner's chemistry, seems to have a strong, general
preference for one coherent global pattern rather than coexisting
domains, at least up to 5× threshold and up to the noise amplitudes
tested here.

## Honest status

- Single noise seed per FRAC value — the non-monotonic peak-count trend
  is suggestive, not confirmed; it should be re-run with 2-3 different
  seeds per FRAC to tell apart "this FRAC's own preference" from
  "which local optimum this particular seed fell into."
- T_LOCK=200 for every case, same as the ring-length sweep (TEST_40) —
  all cases settled well before that (confirmed flat history in the
  tail of each run), so this isn't a transient-caught-mid-settle issue.
- Didn't test FRAC below 1.05 (closer to or below threshold) or FRAC
  well beyond 5 (e.g. 10, 20) — the trend here might continue smoothly,
  saturate, or eventually show real fragmentation at some much higher
  FRAC this sweep didn't reach.
- Didn't re-run TEST_42's specific phase-mismatch protocol at any of
  these higher FRAC values — this sweep only checked the "does a
  single global lattice still form cleanly" question, not the exact
  "does a deliberately seeded mismatch survive" question. That's the
  natural next step if this thread is worth pushing further.

## Files
`test47_frac_sweep.py`, `test47_frac_sweep_log.txt`,
`test47_frac1p2.json` / `frac1p5.json` / `frac2p0.json` / `frac3p0.json`
/ `frac5p0.json`, `test47_frac_sweep_summary.png`.
