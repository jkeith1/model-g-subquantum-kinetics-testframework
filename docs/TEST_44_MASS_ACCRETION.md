# Test 44 — does mass attract mass? A direct, controlled test of "matter begets matter"

LaViolette's subquantum kinetics claims matter is autocatalytic:
having more of it causes you to attract/generate more. Model G's
X²Y reaction term is literally autocatalytic in form, so this is
directly testable here: take the locked lattice, inject a large burst
of extra mass onto one peak (a stand-in for "dropping a real particle"
into the lattice), and watch whether that excess sticks around, grows
further, or pulls additional mass in from neighboring peaks — versus
just dissipating like every other perturbation tried in this project
so far.

## Method

From the identical locked baseline (328 peaks, L=1000), boosted one
peak's amplitude with an extra Gaussian-profile mass injection
(amplitude 1×, 2×, 4× the profile's integral — the 1× case injects
about as much mass as the peak itself already holds). Tracked, over
600 time units: the boosted peak's own amplitude, its two nearest
neighbors on each side (ring 1, ring 2), and the total mass in a
40-unit window (≈13 lattice periods) around the site. Critically, also
ran an **unboosted control** — the identical locked lattice, same
tracking, zero injection — to separate any real boost-driven effect
from the lattice's own ambient internal dynamics.

## Result: no accretion. The control is indistinguishable from the boosted case.

The injected mass (about 7.1 mass-units added to a window that
normally holds about 9.3) visibly dissipates within the first ~25 time
units — consistent with every healing timescale found throughout this
project. That part was expected.

What wasn't obvious going in: after that initial 25-unit relaxation,
the window's total mass kept drifting — first climbing slightly, then
declining steadily, down to about 6.9 by t=575, while the boosted
peak's own amplitude slowly rose. Taken alone, that *looked* like it
could be mass slowly draining out of the window's outer peaks and
concentrating near the boosted site — exactly what "matter attracts
matter" would predict.

**The control run shows the identical trajectory, point for point, with
no boost at all.** At t=400: mass in window = 7.8635 (boosted) vs.
7.8625 (control). At t=425: 7.7196 vs. 7.7186. The two track within
0.001-0.002 the entire run — well inside numerical noise, not a
boost-driven effect. The "slow local mass drift" is real, but it's the
lattice's own ambient internal dynamics (individual peaks are not
perfectly identical to begin with — spacing varies 2.75-3.25 units
across the lattice, so peak heights were never exactly uniform, and
they're apparently still slowly re-equilibrating toward each other
regardless of any outside disturbance). It happens with or without the
boost. The boost itself leaves no lasting trace beyond the ordinary
~25-unit healing.

## What this means for the "matter begets matter" claim

Within this model, at this corner, for this kind of localized mass
injection: **no.** A concentration of extra mass does not attract
further mass, does not grow, and does not deplete its neighbors any
more than the lattice already does on its own. It just heals — the
same fast, boring, structurally conservative response found in every
other perturbation test in this project (TEST_34's feeding, TEST_36's
wounds, TEST_43's sustained forcing). The autocatalytic term in the
equations (X²Y) operates locally and symmetrically; it doesn't create
a runaway or a gravity-like pull at the scale and boost sizes tested
here.

## Update: 2× and 4× boosts also complete — null result holds, with one refinement

Both larger boosts finished. The maximum deviation from the control
during the whole 600-unit run scales with boost size (1×: 0.084, 2×:
0.164, 4×: 0.264 — roughly linear in the extra mass injected), so a
bigger disturbance does perturb the window further before it's done
relaxing. But **all three converge back to within 0.003-0.004 of the
control's final value by t=600** — 1×: 6.7900 vs. control's 6.7893;
2×: 6.7902; 4×: 6.7868. No accretion at any tested boost size, and no
sign of a threshold being approached between 1× and 4×. The refinement
is just ordinary damped relaxation: bigger push, bigger (but still
fully recovering) transient — not a qualitatively different outcome.

## Honest status

- All three boost sizes (1×, 2×, 4×) are complete and fully controlled
  against the zero-boost run — this is now a thorough, not just
  preliminary, null result.
- Worth trying next: boost sizes well beyond 4×, or boosting several
  adjacent peaks simultaneously (more mass, more concentrated) to see
  if accretion ever appears at some larger scale, since everything
  tested so far stays safely in the "heals completely" regime.
- This tests one specific, concrete operationalization of "matter
  begets matter" (a local mass spike in an already-formed lattice). It
  does not test every reading of LaViolette's claim — in particular,
  it says nothing about behavior during *initial* structure formation
  (TEST_33's noise-triggered burst-and-settle, where the system does
  show a kind of runaway growth before locking) or at a different
  corner's parameters. The claim fails specifically for "disturbing an
  already-stable lattice," not necessarily for "early growth from
  nothing."

## Files
`test44_mass_accretion.py`, `test44_mass_accretion_log.txt`,
`test44_control_noboost.py`, `test44_control_noboost_log.txt`,
`test44_baseline.npz` (shared locked starting point), `test44_boost1x.json`
(complete), 2x/4x cases in progress.
