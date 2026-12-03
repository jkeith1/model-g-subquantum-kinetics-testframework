# TEST_48 through TEST_56 — summary (no individual write-up existed per test)

These tests didn't each get a standalone .md during the session; this
collects their key numbers in one place. All reuse the standard corner
(A=14, FRAC=1.05, B=FRAC*B_CRIT, B_CRIT=30.044, k1=k3=1, k_2r=0.1,
k5=0.9, D_G=D_X=1, D_Y=12, dt=0.002) unless noted.

## TEST_48 — octagon, pure noise seed
2D bounded regular octagon (apothem=20, dx=0.4, Ngrid=8260), Neumann BC.
Locked to a stable 2D spot lattice, amp settled ~20.26. No corner/edge
mass-accretion signature found (envelope ~4.5 everywhere).

## TEST_49 — hexagon, "quartz nucleus" seeded
Same solver, n_sides=6, apothem=20, dx=0.4. Seeded with an oriented
6-fold-symmetric bump (amplitude 0.6, width 6, hex modulation 0.35)
instead of noise. Locked faster than the octagon (by t=40 vs t=80),
amp ~20.17. Showed a corner-vs-edge envelope difference (-1.23 vs
+0.07) — flagged as likely an artifact of the seed's own imposed
symmetry, motivating TEST_50 as a clean control.

## TEST_50 — hexagon, pure noise control for TEST_49
Identical geometry to TEST_49, pure noise seed (no imposed symmetry).
Amp settled ~20.2-20.4. Confirms TEST_49's corner/edge signature was
the seed's symmetry, not a real geometric effect — matches the
octagon's null result.

## TEST_51 — motor traveling-wave (see TEST_51_MOTOR_TRAVELING_WAVE.md)
Global sinusoidal traveling forcing (AMP=0.5) around the 1D ring,
4-pole and 328-pole (resonant) cases, reusing the 328-peak baseline.
**Zero measured translation in either case across 3 full laps** — the
strongest "no entrainment" result in the project.

## TEST_52 — extreme forcing amplitude sweep (resonant traveling wave)
Same mechanism as TEST_51, fixed at resonant n_poles=328, sweeping
AMP = 2, 5, 10, 25, 50, 100 (vs. TEST_51's baseline of 0.5).

| AMP | final correlation to original | max |shift| seen | peaks | diverged |
|---|---|---|---|---|---|
| 2  | 0.950 | 0.00  | 328 | no |
| 5  | 0.930 | 3.0   | 328 | no |
| 10 | 0.886 | 8.25  | 328 | no |
| 25 | 0.236 | 15.0  | 328 | no |
| 50 | 0.033 | ~497 (noise, not real drift) | 328 | no |
| 100| 0.030 | ~498 (noise, not real drift) | 328 | no |

Peak count (328) survives at every amplitude up to 200x baseline, and
the system never diverges. Above ~20x baseline, correlation to the
original pattern collapses — the lattice reorganizes into a *different*
328-peak arrangement rather than being dragged coherently or
fragmenting. The large "shifts" at AMP=50/100 are an artifact of
near-zero correlation (the cross-correlation locks onto noise), not
genuine bulk translation.

## TEST_53 — "lug" / reluctance-pickup analog
A single narrow Gaussian bump (not a global sinusoid), AMP=0.5,
width=6, sweeping the ring at the same speed as TEST_51 (lap=100),
with four fixed probe points recording the local field as it passes —
the computational analog of a stator coil watching a rotor pole go by.
Result: best_shift stayed exactly 0.0 the entire 300-unit, 3-lap run;
328 peaks held throughout; each probe showed a real, evolving (but
non-divergent) signal each time the lug passed — local disturbance,
no bulk motion.

## TEST_54 — energy-extraction / load test (constant load)
Instead of adding forcing, a moving "lug" mask *removes* amplitude
proportional to local field strength (resistive-load analog),
kappa = 0.05 / 0.15 / 0.4 (light/medium/heavy), 300 units (3 laps).

| load | kappa | cumulative extracted | peaks held | decay seen? |
|---|---|---|---|---|
| light  | 0.05 | 267.4   | 328 | no |
| medium | 0.15 | 2307.0  | 328 | no |
| heavy  | 0.40 | 14549.3 | 328 | no |

Extraction scales almost exactly as kappa^2 (consistent with an I^2R-
style bookkeeping formula). No degradation at any load tested — the
lattice absorbs the tap indefinitely as long as the external drive
(B) stays on.

## TEST_55 — oscillating load
Same mechanism as TEST_54, but kappa(t) = 0.15*(1 + 0.9*sin(2*pi*t/250))
— load strength cycles slowly while the lug keeps lapping at its
normal (much faster, period-100) rate, deliberately mismatched so the
two periods don't lock together. Ran 750 units (3 load cycles, 7.5
laps). Extraction tracked the kappa envelope cleanly the whole time
(no beating, no resonance buildup against the lap period). Cumulative
extracted = 7791.2, peaks held at 328 throughout.

## TEST_56 — turn off the feed (decisive control)
Direct test of whether the lattice is a genuine dissipative structure
or something self-sustaining. Ran 50 units with B at its normal
supercritical value (31.546), then dropped B to a subcritical value
(15.022, half of B_crit) and kept running for 300 more units.

**Result: within 10 time units of cutting the feed, amplitude
collapsed to ~0 and peak count went from 328 to 0. It stayed at
exactly zero for the remaining ~290 units.**

This is the clean, direct answer to "is this energy from nothing":
no. Every other test in this project showed strong *resistance* to
disturbance as long as the external supercritical drive (B) was held
constant — that drive is what every bit of self-healing and
energy-extraction tolerance was actually running on. Remove it, and
the structure is gone in moments, with zero residual resistance.
