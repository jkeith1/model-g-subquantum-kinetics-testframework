# Test 38 — defect dynamics: not attraction/repulsion, something stranger

The question: do single-site wounds on the locked 328-site lattice heal
as independent, non-interacting holes, or do they interact with each
other like real crystal defects (or particle-like excitations)? No
advection here, to isolate defect behavior from transport.

## Method

Rebuilt the locked lattice (same seed/corner as TEST_33/34), then ran
four branches from the identical locked state, each with wounds the
same size as TEST_36's (half-width 15, ≈30 units):

- **single**: one wound, at x=500
- **close**: two wounds, edges ≈20 units apart (x=480, x=530)
- **medium**: two wounds, edges ≈70 units apart (x=460, x=560)
- **far**: two wounds, edges ≈220 units apart (x=400, x=650)

250 time units each, tracking peak count throughout.

## Result: a sharp, two-valued outcome that doesn't depend on distance

| branch | peak count after healing |
|---|---|
| single | **328** (full recovery) |
| close | **328** (full recovery) |
| medium | **327** (permanent, stable net loss of one site) |
| far | **327** (permanent, stable net loss of one site) |

Both "medium" and "far" settle at exactly 327 and hold there for the
full 250 time units with zero further change — not a slower healing,
a **different final answer**. And the critical thing: "medium" (70-unit
gap) and "far" (220-unit gap) give the *same* outcome, while "close"
(20-unit gap) gives the *other* outcome. If this were ordinary
diffusive defect interaction (attraction/repulsion falling off with
distance), you'd expect a gradual trend across the four separations,
not two clean clusters with a sharp break between "close" and
everything else.

## What's actually going on (the likely explanation, not fully proven)

The ring is 1000 units around; the lattice's natural wavelength is
≈3.0–3.05 units. 1000/3.05 ≈ 327.9 — not a whole number. A perfectly
periodic lattice can't close up evenly around this ring; something has
to absorb that fractional mismatch (a compressed or stretched region
somewhere, the direct analog of a dislocation forced into a real
crystal by incommensurate boundary conditions). The intact,
undisturbed lattice found some way to carry that mismatch invisibly
(spread thinly enough that it doesn't show up as a missing peak).
Wiping out two *separate* regions apparently gives the regrowing
lattice two independent chances to re-settle its local spacing — and
when it does so independently in two places rather than one connected
place, the cumulative result removes exactly one period net, changing
the global count from 328 to 327. A single wound, or two wounds close
enough to heal as one connected region (the "close" case), only gets
one such choice, and reconstructs the original 328.

This would mean the "defect" that matters here isn't the wound itself
— wounds heal fine either way — it's the ring's own
topological/commensurability mismatch, and what two separate healing
events do with it. That's a genuinely different and more interesting
story than simple particle-like attraction or repulsion: it's not that
the two defects pulled on each other across the gap, it's that letting
the lattice re-choose its own spacing in two places instead of one
changes a global counting constraint.

## Honest status

- The 328→327 result is solid and reproducible in the sense that both
  "medium" and "far" gave it independently and it held completely
  stable for the full run — not a coincidence of one run.
- The commensurability explanation is the most likely story given the
  numbers (1000/3.05 ≈ 327.9 lining up with a single missing period),
  but it was **not directly tested** here — the direct test would be
  rerunning this exact experiment on a ring length that IS an exact
  integer multiple of the natural wavelength (e.g., L ≈ 984 or 987,
  whichever divides evenly by ≈3.0–3.05) and checking whether the
  single-vs-two-wound distinction disappears.
- This reframes what "defect dynamics" means for this system: the
  interesting physics isn't two defects interacting with each other
  across space, it's a single global constraint (how many lattice
  periods fit around a fixed-length ring) that gets re-negotiated
  whenever the lattice is forced to regrow in more than one
  disconnected place at once.
- Not tested: three or more simultaneous wounds (does each additional
  disconnected healing event remove another period, i.e. is the loss
  roughly "one site per independent healing event beyond the first,"
  or does it saturate at one regardless of how many separate wounds
  are made?).

## Files
`lattice_defect_dynamics.py`, `lattice_defect_dynamics_log.txt`,
`defect_dyn_single.json`, `defect_dyn_close.json`,
`defect_dyn_medium.json`, `defect_dyn_far.json`.
