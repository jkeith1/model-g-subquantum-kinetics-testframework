# Test 25 — is there anything in Model G that could "redshift" by propagating?

**The actual question, stated honestly.** LaViolette's subquantum kinetics
uses an alternative-cosmology mechanism in which light loses energy
gradually as it propagates through the subquantum ether over long
distances ("tired light" / intrinsic redshift), instead of (or alongside)
cosmological expansion. This project doesn't have his exact text in hand,
so this tests the most direct, literal reading available: **does Model G
have ANY genuinely traveling disturbance, and if so, does its amplitude or
speed decline as a function of how far it has gone?** That's the minimum
a redshift-by-propagation mechanism would need to exist at all.

## Step 0: the particles themselves are disqualified already

Four independent searches (TEST_15, 19, 20, 21) already found the bound,
particle-like solitons never translate, in any tested parameter regime.
A structure that cannot move cannot be the thing that redshifts by
traveling. So whatever "photon" would mean in Model G, it can't be one of
these.

## Step 1: the only thing that actually moves is an invading front

TEST_9 already measured this: just outside a pinning band (frac ≥ 0.88 in
the established corner), the boundary between the patterned and flat
states advances at a real, finite, nonzero velocity (4.7–5.3×10⁻³, rising
with distance from threshold). That's the only genuinely traveling object
this whole project has found. This test follows it.

## Step 2: trying to get a clean, long-distance measurement — and why that's hard

The direct approach — seed a front, run it far, check if velocity/amplitude
decline with distance — ran into a real structural obstacle, not a bug:

- A simple box-shaped seed only successfully invades when run comfortably
  **above** the linear instability threshold (frac≈1.1 worked; frac=0.88–0.90,
  TEST_9's own values, needed the exact nonlinear plateau shape as a seed
  and a generic box just decayed there, confirmed directly).
- But running comfortably above threshold means the **entire background**
  is linearly unstable too — and ambient floating-point-level noise,
  nowhere near as large as the seed, eventually grows into a second,
  unrelated peak elsewhere in the domain on roughly the same timescale as
  the front's travel. A first attempt with explicit noise showed this
  happen almost immediately (apparent front position jumping across most
  of a 6000-unit box in one step); removing the added noise only delayed
  it, to around t≈350–380, because machine round-off alone is enough of a
  seed once the background is genuinely unstable.

This is itself a real, informative result, not just an obstacle (see
Honest status below): **propagation and spontaneous creation are not
separable in Model G.** The only way to get a traveling front is to make
the background unstable, and an unstable background also spontaneously
creates new structure elsewhere, contaminating any attempt at a long,
clean single-front measurement. There is no regime offering "a stable
background with one traveling disturbance passing through it," which is
what tired light actually requires.

## Step 3: what the clean segment (before contamination) actually shows

Data up to t=340 (before the first spurious elsewhere-nucleation),
tracking the front's leading edge:

| t | position | local amplitude |
|---|---|---|
| 0 | 3059.5 | 2.50 |
| 100 | 3057.5 | 3.49 |
| 160 | 3157.5 | 3.29 |
| 220 | 3257.0 | 3.31 |
| 280 | 3355.5 | 3.24 |
| 340 | 3454.5 | 3.25 |

Distance covered: ≈395 units. **No systematic decline in either velocity
or amplitude** over this segment — amplitude is flat within noise (3.3→3.25),
and the advance is actually somewhat irregular/stepwise (roughly +50 every
other 20-unit check, +0.5 on the checks in between) rather than perfectly
smooth, but shows no decay trend. If anything the first ~100 units show
slight acceleration (transient settling of the box seed into the front's
natural shape), not deceleration.

## Honest status

- **No redshift-like attenuation found** in the one genuinely traveling
  disturbance Model G produces, over the distance it was possible to
  measure cleanly (≈400 units) — flat amplitude, no velocity decay.
- **This is not a long-distance-tested, airtight "never"** — the
  contamination problem (Step 2) means a much longer clean run, needed to
  rule out a very slow decline, wasn't achieved here. That's a real,
  stated limitation, not glossed over.
- **The more structurally important finding**: Model G doesn't offer a
  clean separation between "a wave propagating through static space" and
  "the medium spontaneously creating new structure." Both require the same
  thing (an unstable background), so a tired-light-style mechanism — a
  photon losing energy while the rest of space stays put — doesn't have
  an obvious home in this system as tested; the one mechanism that moves
  things is entangled with the one that spontaneously creates them, which
  is the actual subject of TEST_26.

## Files

- `front_redshift_test.py` — seeds a front, tracks leading-edge position
  and local amplitude over time
- `front_redshift_hist.json` — the raw (t, position, amplitude) trace
