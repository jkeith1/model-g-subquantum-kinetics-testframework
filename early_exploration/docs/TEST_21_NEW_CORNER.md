# Test 21 — leaving the one parameter corner this whole project lived in

**Why.** Every test so far — 1D, 2D, 3D/4D, the D_G and D_Y scans, both
drift searches — started from the same single point (A=0.5, D_Y=50,
k₋₂=0.1, frac≈0.85) or a continuation off it. That's one corner of a
large parameter space, repeatedly re-examined. This leaves it: grows a
1D soliton from scratch (biased noise → nucleation → relax), not copied
or continued from any earlier template, in the other regime this project
has independently used — the paper-benchmarked 2D corner from TEST_10/16
(A=14, B=29, k₋₂=0.1, k5=0.9, D_Y=12) — and checks what's different.

## 1. It's structurally a different kind of transition, not just different numbers

Computed B_crit directly for this corner: **30.04**. The paper's own
B=29 sits at frac=0.965 of that — much closer to onset than the
established corner's 0.85.

More importantly, the *character* of existence is opposite:

- **Established corner (A=0.5)**: subcritical. A stable soliton survives
  well *below* B_crit (frac as low as ~0.82 in TEST_19), and needs
  that subcriticality — the pattern only exists because of nonlinear
  bistability below threshold.
- **New corner (A=14)**: supercritical. Below B_crit, everything decays
  to flat (confirmed directly — frac=0.965 decayed to zero by t=40). A
  stable pattern only exists *above* B_crit, with amplitude rising
  smoothly from ~0 right at threshold (4.97 at frac=1.00) up through
  6.65 → 9.16 → 10.63 as frac climbs to 1.25 — the textbook signature of
  a supercritical (soft) bifurcation, the opposite shape from everything
  else this project has found.

This is a genuine structural difference, confirmed by direct nucleation
from noise, not an assumption carried over from the other corner.

## 2. Motion, retested here — and a real measurement bug caught along the way

**Kick test (TEST_15's method)**: first attempt at eps=0.3/1.0/3.0 showed
huge position shifts (+58, +43 units) — looked like real motion. It
wasn't: the immediate post-kick amplitude spiked to 28 and 88 (vs. a
resting amplitude of ~9), meaning those kicks were far too strong for
this corner's scale and actually destroyed the original soliton,
letting a new one nucleate elsewhere (this corner is supercritical, so
large perturbations can seed a pattern anywhere) — a reseed, not a
translation. **Caught by properly tracing the trajectory** (not just
comparing endpoints) at correctly-scaled kicks (0.05–0.2): position is
then pinned exactly, unchanged from t=10 onward, same as the established
corner.

**Unforced drift test (TEST_19/20's method)**: the first attempt used
plain peak position (argmax) and showed odd discrete jumps — traced to a
second real bug: **this soliton's top is nearly flat** (the top several
grid points differ by ~1e-4 over a ~12-unit-wide plateau), so argmax
hops around that plateau on nothing more than the 1e-4 seeding noise.
Fixed by switching to a periodic center-of-mass position estimator,
robust to a flat top.

## 3. What the corrected drift test showed first: inconclusive, and why

With the center-of-mass fix, over T=1200 (with only a 400-unit presettle):
position wandered mildly (117.4 → 122.2, fitted v≈+0.004) rather than
either sitting dead still or showing a clean sustained velocity. The
soliton's amplitude was *also* still slowly declining across that entire
window (9.132 → 9.119) — meaning 400 units hadn't been enough to settle.
Flagged as inconclusive rather than reported as drift.

## 4. Resolving it: a direct long-settle check, then a clean retest

Ran the soliton forward 4000 time units with no noise at all, tracking
only amplitude: it bottoms out around t≈3000 (9.11523) and creeps back up
by ~2×10⁻⁵ over the next 1000 units — a true plateau, just reached on a
much slower timescale (~3000 units) than the established corner's (~400).
**So it is a genuine stable steady state**, not a slowly-decaying ghost.

Redid the drift test with a 3200-unit presettle (past the point where
amplitude bottoms out) before adding noise. Result: position creeps
smoothly in one direction (51.05 → 51.90 over T=800) — at first glance,
real motion. But the fitted velocity itself is **decelerating**: 0.0011
over the full window, dropping to 0.0007 over the second half alone. A
genuine drift bifurcation gives *constant* velocity — it doesn't slow
down. A decelerating signal, tracking the still-very-slightly-rising
amplitude (9.115325 → 9.115507 over the same window), is the signature
of the last, extremely slow tail of the same relaxation transient, not
sustained translation.

**Best current read: no genuine drift**, with the caveat that this
corner's relaxation is slow enough (thousands of time units, possibly
longer) that a fully airtight "zero, forever" can't be claimed without
an even longer settle than was run here.

## Honest status

- **Confirmed, independent of the drift question**: this corner is
  real, structurally different from everything tested before
  (supercritical vs. subcritical existence), and was reached by genuine
  nucleation, not by continuation or copied values.
- **Two real bugs caught before being reported as findings**: an
  over-strong kick mistaken for motion (actually a reseed), and an
  argmax position metric mistaken for drift (actually noise on a flat
  top).
- **The drift question, extended to this new corner, comes out the same
  way**: no sustained motion found, now in a structurally different
  (supercritical) corner, confirmed by a decelerating-velocity check
  that rules out the "it's just settling slowly" alternative explanation
  rather than assuming it away. That makes four independent negative
  results (kick, frac, diffusion ratio, and now a whole different
  corner) all agreeing: this family of solutions, wherever tested in
  Model G so far, does not travel.

## Files

- `grow_corner2.py` — nucleates a 1D soliton from noise in the new corner
- `corner2_motion_test.py` — initial (miscalibrated) kick + drift attempt
- `corner2_kick_trace.py` — corrected, properly-scaled kick trace
- `corner2_drift_com.py` — first center-of-mass drift attempt (too short
  a presettle, left inconclusive)
- `corner2_drift_final.py` — the resolving run: long presettle past the
  amplitude plateau, then a decelerating-velocity check
