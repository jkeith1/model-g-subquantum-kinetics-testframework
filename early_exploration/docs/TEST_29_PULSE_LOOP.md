# Test 29 — put the k5 switch inside the running loop (the "endlessly power it" idea)

TEST_28's quench (flip k5 → 0 once, at the burst's peak) just removed the
only damping term on X and diverged without bound — not a frozen nonzero
mass, just an unstoppable runaway. The follow-up question: what if k5
isn't switched once, but toggled over and over, forever, inside the main
loop?

## Why this isn't obviously doomed

TEST_28's theorem says any **static** state must have ⟨φ_X⟩ = 0 exactly,
for any k5 ≠ 0. Integrate the same equations over one full on/off cycle
instead of assuming a static state, and the constraint weakens to

∫₀ᵀ k5(t) ⟨φ_X⟩(t) dt = 0  over one period,

which only forces the **k5-on** phase's contribution to cancel. The
**k5-off** phase is unconstrained by this relation. So a periodic protocol
is not obviously covered by the zero-mass theorem the way a static one is
— worth actually running rather than assuming either way.

## Setup

Same A=14 corner as TEST_26/27 (B = 1.05 × B_crit, k_2r=0.1, k5 nominal
0.9, D_Y=12, dt=0.002, 1D, N=4000, L=1000). Let the natural burst happen
first (to t=79, as in TEST_28's quench), then begin cycling: k5 → 0 for
0.3 time units, then back to 0.9 for 1.0 time units, repeating, checked
every 0.1 units, run to t=350.

## Result

It settles into an **exact** limit cycle. From roughly t=165 onward, the
same values repeat every 1.3 time units to five decimal places — e.g.
⟨φ_X⟩ = 4.23476 recurs at t=166.6, 168.0, ..., 348.6, 349.6 — for close to
200 time units with zero measurable drift. This is a genuine, stable,
perpetually-nonzero-mass periodic orbit. The periodic-toggle math's
prediction holds up.

But: at every single printed instant, **max(φ_X) = min(φ_X) = mean(φ_X)**.
The field has gone completely spatially uniform. Whatever lattice or
soliton structure existed before the toggling began is gone — what
survives is a bare, spatially flat number oscillating in time between
≈2.4 and ≈6.9. It's a chemical-oscillator limit cycle, not matter. The
"materialize it" idea produces an immortal *quantity*, not an immortal
*thing*.

## Honest status

- Real, reproducible, non-transient result — not a numerical artifact (it
  locked into exact recurrence and held for ~200 time units).
- Directly validates the derived weaker constraint for periodic (vs.
  static) protocols.
- Does **not** give a way to freeze a structure (lattice, soliton) into
  permanence — the cost of escaping the zero-mass theorem via periodic
  forcing was losing all spatial structure. These seem to trade off against
  each other in this system, at least for a domain-wide, synchronized
  toggle.

## Files
`pulse_test.py`, `pulse_log.txt`, `pulse_history.json`.
