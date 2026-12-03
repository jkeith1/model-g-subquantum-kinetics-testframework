# Test 43 — playing the lattice: pushing one spot back and forth

TEST_34 already showed that feeding the lattice with small, same-sign
kicks does nothing — fed and unfed outcomes were identical. This asks
a different question: what if, instead of one-directional feeding,
you keep pushing a single fixed point on the ring back and forth,
alternating positive and negative, continuously, once the lattice is
already locked? That's "playing" it rather than "feeding" it — a
sustained AC drive at one spot instead of a one-shot or synced DC kick.

## Method

Built and locked the baseline lattice once (same corner/seed as every
prior test, L=1000, N=4000, 328 peaks), then branched into separate
forcing cases from that identical locked state. Each case adds a
Gaussian-profile push at a fixed site (x=500, half-width 8 units),
amplitude 0.5, oscillating as sin(2πt/T_F) — continuously, not gated
to anything the lattice is doing. Tracked total peak count, pX at the
forcing site and at four points increasingly far away (30, 60, 120,
250 units), and periodic field snapshots. First case run to
completion: T_F=10 (fast alternation). Two more (T_F=30, 80) are
still running.

## Result (T_F=10, complete): the lattice holds its structure, but the
amplitude landscape around the drive site genuinely reorganizes

**Peak count never changed — 328 throughout the full 500-unit run.**
The lattice doesn't break, lose a peak, or gain one under sustained
alternating forcing at this amplitude.

**Peak positions barely moved.** Matching final peak positions to the
baseline's nearest peak gives a maximum shift of 0.75 grid units (3
cells, dx=0.25) anywhere in the domain, with no distance-dependent
trend (mean shift near the drive site: 0.12 units; far from it: 0.17
units — statistically the same, i.e. noise-level). The lattice is not
walking, migrating, or being driven to advect by this forcing. The
peaks are rigidly pinned at their original locations.

**But the local amplitude landscape drifted hard and didn't finish.**
The probe 30 units from the drive site went from -8.79 to -3.02 over
500 time units — more than halfway back toward zero — still climbing
at the end, not plateaued. The probe 250 units away also drifted
substantially (-10.17 → -6.44). Probes at 60 and 120 units moved much
less. This isn't peak migration (positions didn't move) and it isn't
simple local heating that saturates quickly (TEST_36's wound-healing
settled within ~15-20 time units; this is still moving at 500). It's a
slow, large-amplitude reshaping of how tall each peak and how deep
each trough is near the drive site, riding on top of a lattice whose
peak *positions* and *count* stay completely fixed.

## What this means

- **Sustained alternating forcing is categorically different from
  synced same-sign feeding.** TEST_34's kicks (synced to the lattice's
  own passing peaks, same sign, small) did nothing measurable. This
  (unsynced, alternating, continuous) visibly reshapes the local
  amplitude profile over a large fraction of the ring, slowly, without
  ever letting the lattice heal back to its original local shape within
  the run.
- **The lattice resists being pushed, not by snapping back, but by
  refusing to move its peaks at all** — it would rather deform the
  amplitude of existing peaks/troughs near the drive site than let
  that disturbance translate into a change in where the peaks sit.
  That's a stronger form of structural rigidity than TEST_36's healing
  implied: healing was about restoring damaged peaks to their old
  positions quickly; this is about never letting peaks move in the
  first place, even under a continuous driving signal.
- Whether this amplitude reshaping ever plateaus, or whether it would
  eventually destabilize the lattice (lose a peak, go nonlinear) if
  kept running much longer, is still open — it was still rising at
  t=500 with no sign of turning over.

## Update: all three forcing periods complete, and the response is frequency-independent

T_F=30 and T_F=80 finished. The probe 30 units from the drive site
ends up at essentially the **same value regardless of forcing period**:

| T_F | probe@30, t=5 | probe@30, t=500 |
|---|---|---|
| 10 | -8.971 | -3.024 |
| 30 | -8.971 | -3.003 |
| 80 | -8.971 | -3.013 |

An 8× range in how fast the push alternates sign produces the same
final amplitude response to within 0.02. The alternating forcing
averages to zero over one cycle, but the lattice's nonlinear response
to it does not cancel — and whatever that rectified response is, it
depends on how long and how hard you push, not on the oscillation
frequency. All three cases also held peak count at 328 throughout, so
this frequency-independence isn't a side effect of the lattice
breaking differently in each case — it's the same structure responding
the same way regardless of drive speed.

## Honest status

- All three forcing-period cases (T_F=10, 30, 80) are complete and
  consistent.
- Not yet tested: whether raising the forcing amplitude eventually
  breaks something (loses a peak, destabilizes locally) the way the
  far-separated wound tests did, or whether this amplitude-reshaping
  response is bounded regardless of how long it runs — it was still
  rising at t=500 in every case.
- Worth flagging: TEST_44 (run after this) found that the lattice also
  shows a slow, frequency-independent-looking drift in local window
  mass even with ZERO external forcing at all (ambient internal
  relaxation). It's not yet confirmed how much of this test's
  "amplitude reshaping near the drive site" is forcing-driven versus
  the same kind of ambient drift TEST_44's control exposed — that
  control comparison should be run for TEST_43 too before trusting the
  size of the forcing effect, only its qualitative shape (peaks pinned,
  amplitude mobile).

## Files
`test43_play_the_lattice.py`, `test43_play_the_lattice_log.txt`,
`test43_baseline.npz` (shared locked-lattice starting point for all
forcing cases), `test43_TF10.json` (complete), plus in-progress
checkpoints for TF30/TF80.
