# Test 12 — do two solitons interact, and is there a preferred spacing?

**Setup.** Same established parameter corner as TEST_8/9 (A=0.5, k₁=k₃=k₅=1,
D_G=D_X=1, D_Y=50, k₋₂=0.1, periodic, frac=0.85·B_c — inside the TEST_9
pinning band). Domain widened to L=1536 (N=6144, dx=0.25) so two solitons can
sit apart with room to spare. A single soliton was grown from a real
supercritical pattern (same donor method as `pinning_scan.py`), then isolated
into a clean, centered template (`single_pos_isolated.npz`) by windowing out
one peak — the oscillatory tail decays at rate ≈0.18/unit (TEST_3), so a
half-width of 45 captures the structure to better than 1 part in 1000.

---

## 1. A bound pair appeared before the test even started

Mid-relaxation the "single" soliton template run (seeded from a wide
flat-top-enveloped pattern) settled into **two** stationary peaks, 62.5 apart,
both locked at amplitude 2.0235, flat for 600 time units:

```
peaks found: [(x=737.25, amp=2.0235), (x=799.75, amp=2.0236)]
```

This is the homoclinic-snaking "2-peak" branch already identified in TEST_9,
but seeing it land in the middle of an unrelated run, completely unforced,
makes the point directly: **two same-polarity solitons can sit in genuine
equilibrium at a specific separation.** That observation motivated checking
whether other starting separations drift toward this one.

---

## 2. Separation scan

Two copies of the isolated single-soliton template placed at separation d₀
(linear sum — the tails are negligible at these distances, so this is a fine
seed), evolved, both peaks tracked.

| d₀ | result (t ≤ 300) |
|---|---|
| 40 | **merge** — collapses to one peak within the first 50 time units |
| 55 | gap **grows**: 55.5 → 57.0 (steadily, ~0.005/unit time) |
| 62.5 | **fixed** (found above) — flat for 600 time units, amplitudes locked together |
| 70 | gap exactly fixed at 70.000 for 300 units (no detectable motion at dx=0.25 resolution); amplitudes slowly diverge from each other (2.038/2.038 → 2.039/2.032) — too slow to resolve into drift or merger in this run length |
| 100 | gap exactly fixed at 100.000, amplitudes essentially identical throughout — no detectable interaction at all |

---

## 3. Reading

- **Below ~45–50, the cores can't coexist** — the combined profile
  immediately collapses to a single peak rather than two solitons repelling
  or passing through each other.
- **Between there and 62.5, there's a real repulsive push** back toward the
  equilibrium spacing — the d₀=55 case is moving in exactly that direction,
  at a measurable rate.
- **62.5 is a genuine fixed point** — not just "happened not to move yet,"
  but flat for ten times longer (600 vs the 50–300 time units checked
  elsewhere) with both peaks' amplitudes converging to the same value.
- **Beyond that, the force vanishes fast.** At 70 — only 7.5 units past
  equilibrium — there is no measurable positional drift in 300 time units,
  only a slight, slow amplitude asymmetry that this run is too short to
  resolve into anything. At 100 there is nothing at all, position or
  amplitude, to the precision this run resolves.

This is consistent with everything found earlier about this system: φ fields
here are **screened**, decaying exponentially with an e-folding length of a
few units (TEST_3's tail-decay rate was ≈0.18/unit, e-fold ≈5.5). A screened
field cannot mediate a force much past a handful of e-folding lengths, and
that's exactly the range over which these solitons visibly interact (tens of
units) before going silent. **This is a short-range interaction, not
anything resembling gravity or electromagnetism** — the same conclusion
CLIFF_NOTES already drew about φ_G in isolation ("φ_G cannot be gravity-like
where we looked"), now confirmed from the particle-dynamics side instead of
the field-profile side.

---

## 4. The opposite-polarity test could not be run — and that's itself a finding

The original plan was to also collide a positive (X-spike) and a negative
(X-hole) soliton, as a toy test of the paper's charge analogy. Building the
X-hole counterpart failed in two different ways:

1. **Growing one from negatively-biased noise** (same supercritical
   donor-generation method, noise sign flipped) still produced a *positive*
   X-spike as the dominant surviving structure — the dynamics didn't
   preferentially grow a negative one just because the seed noise leaned
   negative.
2. **Placing an exact mirror image** of the known, verified positive soliton
   directly as an initial condition — not grown from noise, placed by
   construction — decayed cleanly to the flat background within ~100 time
   units.

So in this parameter corner, the X-hole isn't a reachable state, and isn't
even a stable one once placed there by hand. This directly, independently
confirms something the paper itself states (TEST_10 §1): *negative-polarity
fluctuations fail to nucleate from a subcritical vacuum.* It also surfaces a
point not flagged clearly before: **the polarity that's stable depends on
which corner of parameter space you're in.** The paper's own benchmarked
particle (TEST_10) — in their parameter set (a=14, b=29, g=0.1, dy=12) — is
an X-*well*, the opposite of what's stable in this project's own working
corner (A=0.5, D_Y=50). Both are real solutions of Model G; which one your
vacuum can actually reach is parameter-dependent, not fixed by the equations
alone.

A genuine matter/antimatter collision test would need both polarities
stable in the *same* parameter corner — unconfirmed whether such a corner
exists. Worth a short targeted search if this line is worth pursuing
further, but it is a new, separate question from the one just answered.

---

## 5. Files

- `soliton_templates.py` — builds single-soliton templates via the same
  donor-generation method as `pinning_scan.py`
- `two_soliton.py` — places two copies at separation d₀, tracks both peaks

---

## 6. Honest status

Within the one parameter corner this project has worked in throughout:
same-polarity solitons form a discrete set of bound pairs (the snaking
ladder already found in TEST_9), with a measurable short-range repulsion
below the equilibrium spacing and no detectable force beyond roughly one
tail-decay length past it. This is a real, if modest, "particle dynamics"
result — the first in the project to come from moving objects rather than
static field integrals — and it is consistent with, not independent of,
everything already established about this system being short-range and
screened. It is not evidence of charge, gravity, or anything from the
paper's electrogravitic speculation; it is ordinary short-range soliton
interaction of a kind documented in other reaction-diffusion systems, and
the literature-check item already on the list (is this all just inherited
Brusselator behavior?) applies here too.
