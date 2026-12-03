# The lattice arc, in full: TEST_28 through TEST_43, and where to go next

This picks up where LATTICE_SYNTHESIS.md left off (that one covered
TEST_28-39) and folds in everything since: the ring-length sweep that
broke the clean defect-healing story (TEST_40), the drift finally
caught and characterized (TEST_41), the direct phase-controlled
grain-boundary test (TEST_42, still running), and the discovery that
"playing" the lattice is nothing like "feeding" it (TEST_43, still
running). The goal here is the same as last time: compress everything
into one honest picture, then point at what's actually worth doing
next.

---

## 1. The foundation (TEST_28-39, previously synthesized)

- A theorem: any *exactly* static Model G state must carry zero net
  mass. (TEST_28)
- A real mechanism: bulk advection (a literal moving ring) combined
  with a feed gate sustains structure indefinitely — but what it
  actually sustains is not a lone soliton, it's a **328-site Turing
  lattice** that forms spontaneously from noise at this corner
  (A=14, FRAC=1.05). (TEST_30-33)
- The lattice is self-stable (feeding does nothing, TEST_34),
  self-healing (~15-20 time units for a wound, with or without
  feeding, TEST_36), and appears to hold a nonzero, barely-moving mean
  mass despite "looking" static (TEST_37, original version).
- Defect healing isn't simple diffusion: two separated wounds
  sometimes settle one peak short, and whether that happens is tied to
  the specific ring length's relationship to the lattice's own
  spacing (TEST_38-39) — confirmed by a direct falsification (L=900 vs
  L=1000 give opposite outcomes).

## 2. What broke the clean story, and what replaced it (TEST_40-43)

### TEST_40 — the ideal-loop sweep: no simple rule
Swept six ring lengths (850-1100) looking for a predictive rule for
which ones lose a peak under two-wound healing. The TEST_38/39
dichotomy ("single wounds always heal fully, far-separated ones
sometimes don't") **broke**: at L=1050 even a *single* wound lost a
peak, and at L=1100 the pattern *inverted* — the single wound lost a
peak but the two-far-wound case healed completely. No ordering by L,
spacing, or simple commensurability survived six data points. The
likely real variable, flagged but untested at the time: **wound
placement relative to local lattice phase**, not ring length as a
global property.

### TEST_41 — the drift, finally caught
Pushed the zero-advection long-run (TEST_37) from t=2080 out past
t=4700. Directly measured the *rate* of change of the mean, not just
its displayed value: it fell from ~1.5×10⁻⁵/unit early on to
~2.8×10⁻¹⁰/unit by t=3300 — five orders of magnitude, landing at the
numerical noise floor. **The mean has, for practical purposes, stopped
moving.** But it got there through a damped *oscillation* in the
amplitude envelope (min swung back and forth between roughly -11.78
and -11.83 across t≈1200-2200) before settling into a slow one-way
creep — not a clean monotonic decay. Honest resolution of the
TEST_28/37 tension: this was never an exactly static state to begin
with, so the theorem was never actually challenged — it just took
roughly 10× longer than TEST_37's original run to become obviously
true.

### TEST_42 — grain boundaries, built on purpose (in progress)
Instead of inferring phase mismatch after the fact (TEST_38-40's
approach), this seeds two ring regions directly with a chosen phase
offset and watches the junctions form as the pattern grows in. The
control (zero offset) locked cleanly to 328 peaks, no junction defect
— confirms the method works. The half-wavelength-mismatch case has
been running for ~2000 time units and has *also* locked at 328 peaks
with no visible defect yet — which is itself informative: a phase
jump that should be maximally disruptive hasn't shown up as a missing
or extra peak the way the TEST_38 wounds did. Quarter-wavelength case
hasn't started. This is the most direct unresolved thread from
TEST_40's "it's about phase, not length" hypothesis, and it isn't
giving a clean answer yet.

### TEST_43 — playing vs. feeding (in progress)
A genuinely new axis: instead of one-directional feeding (TEST_34,
no effect) or wounding (TEST_36/38, heals fast), continuously push one
fixed point back and forth, alternating sign. Result for the first
complete case (T_F=10, fast alternation, 500 time units): peak count
never changed (328 throughout), and peak *positions* barely moved
(≤0.75 grid units anywhere — noise level). But the local *amplitude*
landscape near the drive site deformed substantially and hadn't
finished deforming by t=500 (a point 30 units away moved more than
halfway back toward zero and was still moving). **The lattice resists
this kind of forcing by refusing to let its peaks translate at all —
it pays in amplitude distortion instead.** That's a stronger, more
specific form of rigidity than the healing tests implied. Two more
forcing speeds (T_F=30, 80) are running to see if slower alternation
changes that trade-off.

## 3. The honest state of things, in one paragraph

This corner of Model G doesn't make lone immortal particles — it makes
a self-organizing lattice that forms from nothing, holds its shape
without outside energy, heals itself fast, and carries a mass that
looks frozen for thousands of time units before finally, genuinely,
settling toward the zero the governing theorem demands. That lattice
turns out to be far more structurally stubborn than expected: it will
absorb wounds, tolerate wild disagreement about how many peaks a given
ring length "should" hold (no clean rule survived six data points),
and resist continuous driving by refusing to move its own peaks,
preferring instead to distort locally for as long as you keep pushing.
Nothing tested so far has made this lattice do anything other than
sit, heal, or locally deform. It has never been made to travel, split,
merge domains on purpose, or break outright.

## 4. The interesting paths from here, ranked

**A. Push TEST_43 toward breaking it.** Every forcing case so far
(amplitude 0.5) left peak count and position untouched. The natural
next question is the one TEST_43 explicitly flagged as open: raise the
forcing amplitude, or keep T_F=10 running past t=500, until something
actually gives — a peak lost, a position shift that doesn't recover,
local divergence. Right now we know the lattice *resists*; we don't
yet know its breaking point or what breaking looks like. This is the
most concrete, best-motivated next experiment, directly extending work
already in flight.

**B. Resolve TEST_42's non-result.** A half-wavelength phase jump —
the most disruptive mismatch possible — produced no visible defect
through t≈2000. Either the mismatch is being absorbed invisibly
(spread thin across the whole ring, as TEST_38 originally speculated
for ring-length mismatch) or the junction needs more time/resolution
to show up. Finishing this case, examining the actual field profile at
the two junctions (not just the global peak count), and comparing
against the quarter-wavelength case would directly settle whether
"phase mismatch" is really the mechanism behind TEST_38-40's messy
results, or whether that hypothesis itself needs retiring.

**C. Try to get the lattice to travel.** Nothing so far has moved it
bodily — TEST_43 showed sustained local forcing pins peak positions
rather than advecting them. But TEST_41/43 both found *slow, non-
monotonic internal motion* (the mean's oscillation, the amplitude
reshaping). Is there a forcing pattern — not a single point, but a
traveling-wave drive, or a asymmetric (sawtooth rather than sinusoidal)
push — that could get the peaks themselves to shift rather than just
their amplitudes? This would be the first real test of whether the
lattice can be made to propagate by anything other than literally
moving the whole medium (the original "mica loop" advection mechanism
from TEST_31).

**D. Finish the mean's asymptote question properly.** TEST_41 found
the mean's rate at the noise floor by t=3300, but never confirmed
whether it's converging to *exactly* zero (as TEST_28 demands) or some
tiny nonzero floor the current numerics can't distinguish from zero.
A higher-precision integrator run (not just a longer one) would
actually close this out — the least exciting of the four, but the one
most directly tied to the project's founding question.

If you want a single recommendation: **(A)** is the cheapest, most
natural continuation of something already running, and most likely to
produce a genuinely new, clean, surprising result quickly — right now
the lattice has shrugged off everything thrown at it, and the
interesting physics is in finding what it can't shrug off.

## Files referenced
TEST_28 through TEST_43 (TEST_42/43 partial, still running at time of
writing); `CLIFF_NOTES.md` has the full chronological log; the prior
`LATTICE_SYNTHESIS.md` covers TEST_28-39 in more narrative detail.
