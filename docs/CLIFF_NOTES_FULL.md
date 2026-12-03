# Cliff Notes — read this first

## UPDATE 2026-10-08 — the paper is in hand (see TEST_10)

Pulver & LaViolette 2013 obtained (starburstfound.org/wp-content/uploads/2020/04/model_g.pdf).

- **Benchmark reproduced.** Their 1D particle matches to 3 sig figs
  (core φX −8.365 vs −8.36, φY 0.930, φG −0.161; Turing wavelength 3.10 vs 3.08).
  Their params: dx=1, dy=12, a=14, b=29, g=0.1, p=q=1 → our k₁A=14, k₃B=29,
  k₋₂=0.1, k₅=0.9, D_Y=12. Needs dt ≤ 0.0005 with ROS2 (dt=0.002 kills it).
- **Mass = FULL ∫φG** per the paper (§4.2). The "core production-rate" definition
  from an AI answer is not in the source.
- **Their particle is X-well / Y-hill / G-well.** All our earlier solitons were
  the opposite (antimatter) polarity — the "G-peak" puzzle is resolved.
- **Theorem holds in their variables**: determinant = q − gp, their own
  steady-state denominator. Their Table 1 full integrals are numerical residuals.
- **Their only negative-mass result (2Dδ, −0.480) is an operator artifact**:
  δ(r)∇² doesn't conserve G. Reproduced it (−0.492); with flux-form ∇·(δ∇) the
  core broadens just as much but full ∫φG = 4.7e-11.
- Next: write the theorem + operator result as a short note; email the authors.

## UPDATE 2026-10-09 — theorem and operator artifact confirmed at d=4 (see TEST_11)

Generalized the 2D/3D radial solver to arbitrary dimension (validated: exact
match to the existing d=2 numbers, sane convergent particle at d=3). Found a
genuine stationary 4D particle (needed a smaller dt and a bigger seed than
2D/3D — same critical-nucleus trap as always, just in a new dimension).

- **Theorem holds exactly at d=4**: full ∫φG converges to ~2e-8 against a core
  of order 10–30, both with no broadening and with conservative broadening.
- **Conservative broadening (∇·(δ∇)) still broadens the core** (radius
  2.30→2.50) while keeping mass at zero — same decoupling as 1D/2D.
- **The non-conservative operator's violation is bigger at d=4** (−6.70) than
  at d=2 (−0.49) — the artifact's size scales with geometry, which a real
  conserved quantity would not do. Further evidence it's not physical.
- Next: fold this into the theorem write-up before emailing the authors —
  "checked at d=1,2,3,4" is a stronger claim than "holds in any dimension by
  an untested derivation."

## UPDATE 2026-10-09 (2) — two solitons interact; X-holes aren't stable here (see TEST_12)

First test using moving/interacting particles instead of static field
integrals. Same-polarity solitons (two X-spikes) in the established working
corner (A=0.5, D_Y=50, frac=0.85):

- **A stable bound pair exists** at separation 62.5 (found by accident,
  confirmed held flat for 600 time units) — the TEST_9 snaking ladder's
  2-peak branch, seen from the dynamics side.
- **Below ~50, two solitons merge** into one; between there and 62.5 there's
  a measurable repulsion pushing the gap back up toward 62.5; past about 70
  there's no detectable force at all (consistent with the short e-folding
  decay rate measured in TEST_3 — this is a screened, short-range
  interaction, not anything gravity- or charge-like).
- **Could not build a stable X-hole to test opposite-polarity collision.**
  Grown from negative-biased noise, or placed as an exact mirror image by
  hand, the negative branch always either produced a positive spike anyway
  or decayed to flat. This independently confirms (by direct construction,
  not citation) the paper's own claim that negative-polarity fluctuations
  fail to nucleate — and surfaces that **which polarity is stable depends on
  the parameter corner**: the paper's own benchmarked particle (TEST_10) is
  the opposite polarity from the one stable in this project's working
  corner. A true matter/antimatter test would need a corner where both are
  stable — not yet found, not yet searched for.

## UPDATE 2026-10-09 (3) — closing the loop quantizes the soliton spacing (see TEST_13)

Prompted by a real-world framing question (would a closed loop of material
host these as physical structures?) — answer deferred (no physical
mechanism maps Model G onto any real material yet), but the math question
("what does a closed loop do to a soliton lattice") is directly testable,
since periodic BC *is* a ring.

- **A ring of circumference n×62.5 holds exactly n evenly-spaced solitons**,
  stably, for n=1,2,3 tried — a genuine discrete lattice, same amplitude
  (2.007) regardless of n.
- **It's a real attractor, not just a fixed point**: an uneven 45/80 split
  on an n=2 ring steadily closed toward 62.5/62.5 over 400 time units.
- **Stretched past the interaction range (75/75), it just freezes** —
  no restoring force, sits wherever placed, consistent with TEST_12's
  short-range-only finding.
- **Squeezed symmetrically too tight (50/50), both solitons annihilate**
  entirely rather than merging into one survivor (the open-line failure
  mode from TEST_12) — the forced symmetry seems to remove the "one wins"
  escape route and drives something more violent instead.
- Next: check this against the homoclinic-snaking/Brusselator literature
  (overdue after two tests in a row that would benefit from it) before
  treating ring quantization as a novel Model G result.

## UPDATE 2026-10-09 (4) — driving the ring: resonance, then collapse (see TEST_14)

Followed naturally from the "apply a gravity field to the loop" question.
No input slot for external gravity exists in Model G, but φG already plays
that role as an *output*, so added an external oscillating term directly
to the G equation (a linear addition, not a change to Model G's own terms)
and drove the TEST_13 n=2 lattice with it.

- **The lattice has its own natural frequency.** A single small kick
  produces a real damped oscillation, period ≈11, decaying back to the
  undisturbed state — not just a monotonic relaxation.
- **Driving it produces a clean resonance curve**, peak at ω≈0.55,
  matching the free-ringdown frequency independently. Textbook
  driven-oscillator behavior, built entirely from the already-validated
  equations plus one external term.
- **Sharp collapse threshold at resonance**: alive and increasingly
  distorted up to A_ext=0.042, fully collapsed (both solitons gone, mean
  X≈0) by 0.045. Same catastrophic-collapse failure mode as TEST_13's
  tight squeeze, reached by a completely different route (resonant
  forcing vs. static compression) — suggestive that total collapse is a
  generic failure mode of this lattice, not a one-off.
- **Scope, stated plainly**: this answers "what do these equations do
  when driven," which says nothing about whether real gravity couples
  into real matter this way, or anything about mica specifically. It's one
  necessary ingredient of a physical claim, not the claim itself.

## UPDATE 2026-10-09 (5) — solitons have no inertia; can't be "shot" (see TEST_15)

Prompted by a "gun that fires solitons" idea. The matter-creation half of
that ("brings atoms from the ether") isn't testable — nothing in Model G
creates mass from nothing, full stop. But "can you launch one" is a real
question, answered cleanly:

- **Kicked a soliton with the standard boost** (ε·du/dx, the direction
  that sets solitons moving in conservative systems like KdV), from ε=0.3
  to 3.0 — a 10× range.
- **It didn't move**, at any strength. Position shifted at most one grid
  cell; the kick's energy was absorbed as a temporary amplitude bump that
  relaxed back to the same ~2.04 regardless of kick size.
- **Why**: Model G's solitons are dissipative/overdamped — no second time
  derivative, no momentum to conserve. Kicking one is like pushing a ball
  through honey, not hitting a billiard ball.
- The only real motion found anywhere in this project (TEST_9's front
  creep, just outside the pinning band) comes from a *sustained* parameter
  imbalance, not an initial push. A "ratchet" (biased medium) is the
  answerable version of directed soliton motion; a "gun" (one-time kick)
  is not — confirmed rather than assumed.

## UPDATE 2026-10-09 (6) — a spot CAN deform now; it just doesn't, here (see TEST_16)

A literature check found a real published result: the plain Brusselator
(Model G's k₋₂=0 limit) is documented to make a 2D spot split into
daughters, cascading to a hexagonal lattice. Every 2D/3D/4D solver this
project had built (TEST_10, TEST_11) imposed radial symmetry, which by
construction cannot show splitting — a genuine blind spot, not a tested
absence.

- **Built a true 2D Cartesian solver** (no symmetry imposed anywhere),
  validated against the existing radial-solver benchmark (core X −13.56
  vs. reference −13.564).
- **Reseeded the known benchmarked spot with explicit symmetry-breaking
  noise** and tracked the number of distinct cores (not just one sampled
  value) out to t=150.
- **This project's actual working corner (k₋₂=0.1, matched to the paper)
  does not split.** Flat at one core, core value frozen at −13.645 from
  t=20 onward, noise included. The blind spot is closed for the regime
  this project has used throughout — nothing was hiding there.
- **The literal plain-Brusselator limit (k₋₂=0) gave an inconclusive
  result** — the seeded spot stayed put, but something elsewhere in the
  domain grew slowly (max X crept from 8.03 to 8.10 over 70 time units).
  Could be real new structure, or could be an unrelated, weakly unstable
  background — the run wasn't controlled well enough to tell, and is
  flagged as such rather than reported as a finding either way.
- **Tentative, not yet earned**: if k₋₂=0 does eventually confirm
  splitting while k₋₂=0.1 doesn't, that would fit the pattern already
  seen everywhere else in this project — k₋₂ feedback acting as a drain
  that stabilizes/damps X — but this is a hypothesis for the next run,
  not a result yet.

## UPDATE 2026-10-09 (7) — large D_G: solitons exist, then don't, sharply (see TEST_17)

The oldest deferred question in the project ("what happens at large
D_G") finally got a real derivation instead of a blind sweep: integrating
G's own equation over the periodic domain shows exactly (for any D_G)
that its spatial average obeys dḠ/dt = k1A − Ḡ + k₋₂<X>. Once D_G is
large enough that G can't develop spatial structure faster than
everything else changes, G collapses to that single shared number — a
"shadow system" with G replaced by one ODE instead of a diffusing field.

- **The shadow system's own prediction**: without a local G field to
  reinforce it, the soliton cannot sustain itself — it decays completely
  to flat (core X → 0).
- **Checking this against the real solver caught a real bug first**: the
  check script initially tracked the core with the wrong sign (this
  soliton is a positive spike, not a dip) and produced nonsense (~0.17 at
  D_G=1, when this project's own earlier tests already established ~2.04
  there). Caught by cross-checking against that known number before
  trusting the run, then fixed.
- **Corrected result**: the soliton holds almost its full strength from
  D_G=1 to D_G=15 (2.04 → 1.85), then **collapses completely between
  D_G=15 and D_G=20** — a sharp existence threshold, not a gradual fade.
  Above that, it matches the shadow system's "no soliton" prediction
  exactly.
- **So the derivation got the destination right but not the shape of the
  road**: G really does stop being a locally-reinforcing field and the
  soliton really does disappear, but it happens as a bifurcation at a
  specific, locatable D_G, not a smooth decay — something only the
  simulation revealed, not something readable off the linear argument
  alone.

## UPDATE 2026-10-09 (8) — close range is three regimes, not two (see TEST_18)

TEST_12 said "merge below separation ~50." TEST_13 separately found that
squeezing symmetrically on a ring annihilates both solitons instead of
merging them, and left open whether that was a ring/symmetry-specific
effect. Mapped it properly on the open line:

- **d ≲ 30: both annihilate completely** — TEST_13's "symmetric squeeze
  destroys both" turns out not to need a ring or exact symmetry at all;
  it's just what happens close enough, full stop.
- **30 ≲ d ≲ 42: merge into one survivor** at the normal single-soliton
  amplitude — this is what TEST_12 actually saw.
- **d ≳ 42: both survive as two separate peaks**, settling in toward the
  known 62.5 bound separation.
- **A small asymmetry (5% offset) changed nothing** — same outcome as
  the perfectly symmetric case at every separation tried. Whatever
  decides annihilate/merge/survive, it isn't symmetry.
- Caught a real unit bug first (separation used directly as grid points
  instead of being divided by dx — every distance tested was really ~4x
  smaller than labeled, which is why the first pass showed
  100% annihilation and looked like a false contradiction of TEST_12).
  Fixed before trusting the result.

## UPDATE 2026-10-09 (9) — no drift bifurcation found in this corner (see TEST_19)

Closes the last menu item. TEST_15 showed a one-time kick can't move a
soliton (no inertia); this checked the different, better-grounded
question of whether a *stationary* soliton can spontaneously lose
stability to motion as a parameter crosses a threshold (a real documented
effect in sibling plasma-filament systems) — no kick at all, just tiny
generic noise and a long unforced run.

- **Scanned frac (the project's standard bifurcation knob) from 0.80 to
  0.90** — from just above outright decay, across both edges of TEST_9's
  reported pinning band (~0.84–0.86), out to 0.90.
- **Zero drift at every single point.** Amplitude climbs smoothly from
  1.79 to 2.40 across the range; position never moves, anywhere.
- **Clarifies what TEST_9's "front creep" actually was**: a front (a
  moving boundary between two states of the medium) is a different object
  from a localized soliton losing translational stability. This result
  shows directly that this project's actual solitons don't do the
  latter, anywhere they exist.
- **Not tried**: the diffusion-ratio knob (D_X vs D_Y) that the cited
  plasma-filament literature actually ties drift bifurcations to, rather
  than frac — would need rebuilding the soliton from scratch at each
  value, since its shape itself depends on those constants.

This closes out the full menu from the "dig and think a bit more" review:
2D self-replication (TEST_16), the large-D_G shadow-system reduction
(TEST_17), the close-range annihilation/merge/survive map (TEST_18), and
the drift-bifurcation search (TEST_19) — four tests, three real bugs
caught before they became wrong conclusions, and three solid negative
results plus one genuine positive (the sharp D_G existence threshold).

## UPDATE 2026-10-10 — the real drift knob, tried properly (see TEST_20)

A pushback worth recording: the textbook soliton definition (nonlinearity
balancing *dispersion*) inherently requires motion, since dispersion is
about how a wave evolves as it travels. Model G has no dispersion term —
it's purely dissipative reaction-diffusion — so its stable bumps are
"dissipative solitons" in the Purwins/gas-discharge sense, where standing
still is the default and motion needs a specific instability (a drift
bifurcation). TEST_19 searched for that via frac and found nothing, but
frac isn't the knob that literature actually ties drift to — the
diffusion-length ratio (D_Y vs D_X) is, and TEST_19 never touched it.

- **Built a continuation chain** (step D_Y, carry the previous profile
  forward, resettle) to properly rebuild the soliton's shape at each D_Y
  rather than assuming a fixed-D_Y template still applies.
- **Scanned D_Y from 41.5 up to 140** against the baseline of 50 (both
  directions). **Zero drift at every single point.**
- **Found a real, different boundary**: the soliton fades out smoothly
  (2.04 → 1.95 → ... → 1.54 → gone) between D_Y=41.5 and 41.0 — a soft
  extinction, unlike TEST_17's sharp D_G collapse. No upper bound found;
  amplitude keeps climbing at D_Y=140 with no sign of leveling off.
- **Net result**: three independent searches now (a kick in TEST_15,
  frac in TEST_19, the diffusion ratio in TEST_20) have all found zero
  translational motion in this parameter corner. That's a real pattern,
  not a single inconclusive test.

## UPDATE 2026-10-10 (2) — left the one corner this whole project lived in (see TEST_21)

Every test up to this point — 1D, 2D, 3D/4D, every scan, both drift
searches — started from the same single point or a continuation off it.
Grew a soliton from scratch (biased noise → nucleation → relax, not
copied or continued) in the other regime this project has independently
used: the paper-benchmarked corner (A=14, B=29, k₋₂=0.1, k5=0.9, D_Y=12).

- **It's a structurally different kind of bifurcation**, confirmed by
  direct nucleation, not assumption: the established corner is
  subcritical (soliton survives below B_crit); this one is supercritical
  (nothing survives below B_crit; amplitude rises smoothly from zero
  right at threshold). Two genuinely different mechanisms producing
  "a stable localized bump," not the same thing with different numbers.
- **Caught two real bugs testing motion here**: an over-strong kick that
  looked like it launched the soliton 58 units — it hadn't; the
  amplitude spiked to 28–88 (vs. a resting ~9), meaning the kick
  destroyed the original and let a new one nucleate elsewhere (this
  corner is supercritical, so that's possible). And an argmax position
  metric that showed "drift" which was actually noise hopping around a
  nearly-flat soliton top (the highest grid points differ by ~1e-4 over
  a 12-unit-wide plateau).
- **Fixed both, then found the soliton itself settles far slower here**
  (~3000 time units to plateau, vs. ~400 in the established corner) —
  an early drift check was contaminated by that slow settling and
  correctly flagged as inconclusive rather than reported as a finding.
- **Resolved with a long presettle + a decelerating-velocity check**:
  the final position signal creeps but its velocity itself is dropping
  (0.0011 → 0.0007 across the window) — the signature of a dying
  transient, not sustained drift, which would hold constant velocity.
- **Four independent negative results now** (kick, frac, diffusion
  ratio, and a whole different corner): this family of solutions does
  not travel, wherever tested in Model G so far.

## UPDATE 2026-10-10 (3) — a 3D map, built as an explicit extrapolation (see TEST_22)

The user asked for a 3D map of many solitons, using the position-
measurement framework this project built. Honest framing: this is NOT a
new PDE run — a true 3D, many-soliton simulation would cost far more
than anything run so far. Instead it extends the pairwise rules already
measured (62.5 stable separation and ~70 force cutoff from TEST_12; merge
below 42, annihilate below 30 from TEST_18; overdamped dynamics because
TEST_15 showed no inertia) to 3D and to many bodies at once, under two
stated, unverified assumptions: isotropy and pairwise additivity.

- Built an N-body proxy (Python, then reimplemented in JS for an
  interactive page): 40 solitons scattered randomly in a 3D box, relaxed
  under the measured rules.
- **Result**: 11 of 40 lost to merge/annihilation in the first ~100
  steps, then a stable 29-soliton configuration with several
  nearest-neighbor pairs landing exactly at the measured 62.5 separation
  — internally consistent, not independently verified.
- Delivered as a rotatable, interactive 3D artifact (orbit/zoom, hover
  for soliton info, live re-scatter-and-relax), with the assumptions
  stated directly in its own legend panel, not just in this file.
- **The honest limit, stated in the deliverable itself**: this is a
  sketch of what a true 3-or-more-soliton 3D PDE run would probably
  show if isotropy and additivity hold — it isn't a substitute for
  actually running that (expensive) test.

## UPDATE 2026-10-10 (4) — the map's two assumptions, actually checked (see TEST_23)

Ran the expensive test flagged in TEST_22 as the real next step: used
the validated, non-symmetric 2D solver (`modelg_2d.py`, from TEST_16) to
check isotropy and pairwise additivity directly, in a real 2D field.

- **One stated limitation**: had to run in a different parameter corner
  (the paper-benchmarked A=14 one, which already has a validated 2D
  soliton) than the corner that actually supplies the map's numbers
  (A=0.5, where 62.5/42/30/70 were measured) — no validated 2D soliton
  has ever been grown in that other corner. So this supports the
  *strategy*, not a re-derivation of the specific constants.
- **A real discovery along the way**: placing two solitons too close
  didn't just merge or annihilate — it triggered a full self-replication
  cascade (70+ cores by t=120), confirmed not a seeding artifact (a
  single raw seed alone stayed at 1 core). This directly extends TEST_16:
  the single, already-settled spot doesn't spontaneously split under
  small noise, but a big enough disturbance (two raw, overlapping,
  unconverged seeds) can tip this corner into the same cascading
  instability the plain-Brusselator literature describes.
- **Isotropy: holds** — same outcome (cascade or clean 2-core survival)
  at the same separation, tested at 0° and 45°.
- **Additivity: holds**, in the one test run — three solitons in a
  triangle, each pair at a "no interaction" separation, stayed as three
  separate cores at essentially the isolated-pair amplitude.
- **A real gap found in the map's own rule set**: a 1D line has no room
  for a spot to split sideways, so the line-based measurements the map
  runs on could never have shown this cascade outcome. The map still
  only knows "merge" or "annihilate" at close range — left as a stated
  limitation rather than quietly patched over.

## UPDATE 2026-10-10 (5) — rendered the real field: blobs, with ripple halos (see TEST_24)

Asked whether the actual field looks like blobs, waves, or something
else. Checked the real simulated single-soliton tail first (extracted
directly from `single_pos_isolated.npz`, not assumed): it genuinely
oscillates — overshoots negative, bottoms out around r≈7 (-0.1703),
partially recovers to a shallow local max around r≈31 (-0.0718), then
declines again. Measured out to r=44.5; past that the template's
isolation envelope forces an artificial hard zero, so the render tapers
smoothly to 0 by r=60 instead of showing that fake cliff — a stated
modeling choice, kept visibly separate in the code from the real array.

Built a **Field view** toggle into the existing `soliton_map.html` map:
height = the real profile summed at every soliton's position (reusing
TEST_23's checked additivity, not a new assumption), exaggerated 7× to
see the ripples; color = the same value, unexaggerated, so color alone
shows true relative size.

**What it looks like**: mostly amber blobs near their own isolated
value, on a dark sea — not one continuous wave field. But not cleanly
isolated blobs either: faint teal ripples visibly bridge nearest
neighbors at the measured stable spacing (62.5), because each soliton's
real tail still has ≈-0.07 amplitude at r=31.25 — exactly half of 62.5,
and the same recovery bump found in the tail check. That overlap, sitting
right at the midpoint, is a nice independent confirmation of *why* 62.5
is a stable separation (TEST_12) — it's not a coincidence of the render.

Honest answer: blobs with real, measured ripple halos linking neighbors
at their natural spacing — neither pure extreme, and the actual mechanism
behind the binding distance is visible in the picture.

## UPDATE 2026-10-10 (6) — testing the theory's actual physical claims, not just the equations' mechanics (see TEST_25, TEST_26)

Asked directly: have we found anything *new*, or just confirmed Model G
behaves like known reaction-diffusion systems? Honest answer at the time:
mostly the latter, with two real exceptions (the mass/charge theorem,
and the exhaustive no-motion result). So this turned to the theory's own
physical claims — photon redshift and continuous matter creation — instead
of more characterization of the solitons' internal mechanics.

**TEST_25 (propagation/redshift)**: the bound solitons can't move
(already established), so they can't be a "photon" that redshifts by
traveling. The only thing that genuinely moves anywhere in this project
is an invading front, just outside the pinning band. Tried to measure
whether its velocity or amplitude declines with distance (the minimum a
tired-light mechanism needs) — ran into a real structural wall, not a
bug: getting a front to invade at all needs a background unstable enough
that ambient floating-point noise ALSO spontaneously grows into an
unrelated peak elsewhere on a similar timescale, contaminating any long,
clean measurement. Over the ~400-unit clean segment available: no decay
in velocity or amplitude. The deeper finding: **propagation and
spontaneous creation aren't separable in Model G** — both need the same
unstable background, so there's no regime offering "a stable medium with
one disturbance passing through it," which is what tired light needs.

**TEST_26 (continuous creation)**: directly tested whether new particles
can appear gradually, one at a time, from noise, the way steady-state
cosmology needs. Subcritical corner, long run, ambient noise only, no
seed: **zero** spontaneous nucleation over 4000 time units — confirms
the known critical-nucleus barrier is real and insurmountable by noise.
Supercritical corner (2D), same setup: the ENTIRE domain crossed from 0
to 81 separate components in two time units (a synchronized, system-wide
event), then coarsened down to 1 survivor by t≈80 — the opposite of a
trickle. **Model G has exactly two regimes — inert, or everything-at-once
— with no regime producing a slow, steady drip of new particles into an
already-formed background.**

Both results are genuinely new findings about the theory's own physical
claims, not restatements of known reaction-diffusion behavior — and both
come out negative, in the same direction as the no-motion result.

## UPDATE 2026-10-10 (7) — the creation burst, in genuine 3D, painted (see TEST_27)

Built a real 3D solver (`modelg_3d.py`, same validated reaction step as
1D/2D, extended to 3D FFT diffusion — no new physics) and reran TEST_26's
supercritical creation test in it: same corner, 32³ grid, noise only, no
seed. The 2D finding held, more sharply: the whole volume went from 0 to
**451 separate structures in four time units** (t=58→62), then coarsened
down to 1 survivor by t≈71. Confirms the "creation is one synchronized
event, not a trickle" result in the physically relevant 3D case.

Rendered the real field (not an illustration) as a volumetric painting —
ember for the negative wells (where this corner's real structures
actually sit, per TEST_23/26), violet for the positive halo, a scrubbable
transport reading the true component count and peak/well values at each
frame. Published as its own artifact (title: "The Nucleation Event").

## UPDATE 2026-10-11 — the zero-mass finding generalizes to a theorem (see TEST_28)

Asked whether TEST_9's "one soliton has zero net ∫φ_G" was a coincidence
of that one shape, or something bigger, using the many-body crystal from
TEST_27. Turned into an actual derivation: integrating the linear
G-equation over a periodic domain, plus the EXACT cancellation of the
nonlinear terms when the X and Y equations are added together, forces
**⟨φ_X⟩=⟨φ_G⟩=0 for any genuinely static Model G state at all** — one
soliton, a bound pair, a whole crystal lattice, any corner with k₅≠0.
TEST_9's finding wasn't special to that one profile; it's structurally
forced for anything that stops changing.

Checked it against data already in hand (no new run): during TEST_27's
active burst/coarsening (not static), ⟨φ_X⟩ departs sharply from zero
(−0.0125 at the burst's peak), exactly as the theorem allows — then
relaxes back toward zero as the system settles toward its one surviving
structure (−0.0106→−0.0094, t=70→84, still shrinking). If subquantum
kinetics identifies total ∫φ_G with mass, this says the whole medium's
total mass is pinned to exactly zero the instant it stops changing,
regardless of how many particles exist — not just a property of one
isolated particle.
- The live map (artifact) was updated with a verification badge and an
  expanded legend reporting all of this directly in the deliverable
  itself, not just in this file.

Everything below predates the paper and is kept for context.

---


Revised with a fresh-lens review. The framing below supersedes the earlier
version of this file.

---

## The project

Testing Paul LaViolette's Model G (subquantum kinetics) as a reaction-diffusion
system, in 1D.

```
∂G/∂t = D_G∇²G + k₁A − (k₋₁+k₂)G + k₋₂X
∂X/∂t = D_X∇²X + k₂G − (k₋₂ + k₃B + k₅)X + k₄X²Y
∂Y/∂t = D_Y∇²Y + k₃BX − k₄X²Y
```

G is **upstream** of X: A → G → X → {Y,Z} → Ω. Scaling fixes k₂=k₄=1, k₋₁=0.
k₃ is redundant (enters only as k₃·B). Steady state: X₀=k₁A/k₅,
G₀=(k₋₂+k₅)X₀, Y₀=k₃B/X₀.

**Parameter set used throughout:** A=0.5, k₁=k₃=k₅=1, D_G=D_X=1, D_Y=50,
k₋₂=0.1. B_c = 1.153364. Chosen because it gave subcriticality — **not** taken
from the theory.

---

## The reframe — start here

**φ_G is a screened linear response to φ_X.** At steady state the G equation is

    (k₋₁ + k₂ − D_G∇²) φ_G = k₋₂ φ_X

φ_G is φ_X smoothed by a positive kernel and scaled by k₋₂. Several headline
"findings" of this project follow from that on paper. They were confirmed by
simulation, not discovered by it.

### The zero-mass theorem

Add the X and Y equations. Every nonlinear term cancels — X²Y, k₃BX, and the
reverse-rate terms k₋₃ZY and k₋₄X³ (which the simulations set to zero, but the
cancellation does not need that). For a stationary solution whose perturbations
decay, integrating over the domain kills every Laplacian and leaves

    k₂∫φ_G − (k₋₂ + k₅)∫φ_X = 0          (from X + Y)
    −(k₋₁ + k₂)∫φ_G + k₋₂∫φ_X = 0         (from G)

Determinant: −[k₋₁(k₋₂+k₅) + k₂k₅] — the same quantity that must be nonzero for
the homogeneous steady state to exist. So

> **∫φ_G = ∫φ_X = 0 for every stationary localized solution of Model G, in any
> dimension, with or without the reverse rates.**

Escape hatches, stated so they are not forgotten: the theorem does not cover
moving or breathing solitons, solutions whose tails do not decay, or the
degenerate case k₋₁ = k₅ = 0.

**Consequence:** if subquantum kinetics identified particle mass with the full
integral of φ_G, every Model G particle would be massless by construction. That
cannot be the intended definition. This turns the old open-ended blocker into a
pointed question for the author (below).

### The G-peak is forced

A positive X spike, smoothed by a positive kernel, times k₋₂ > 0, gives a
**positive** G core. Rough estimate from the X profile ≈ 0.14; measured 0.1436.

A G-well requires an X structure of the opposite polarity — a hole rather than a
spike. **Every soliton in this project was seeded as a positive spike.** Hole
solitons, which snaking systems often also support, were never looked for. The
"G-peak, not G-well" discrepancy may simply reflect which branch the protocol
could reach.

### φ_G cannot be gravity-like where we looked

Screening length √(D_G/(k₋₁+k₂)) = 1 in every run. φ_G decays exponentially
within a few units. Anything resembling a long-range potential needs large D_G.
The one anomaly flagged and never followed up — D_G=100, where k₋₂ *helped* —
points directly at that regime.

---

## Where things stand

### Solid

- **Solver.** Validated against the analytic dispersion relation and against an
  independently coded finite-difference solver.
- **Oscillatory soliton tails.** Wavelength 33.20 vs 33.21 predicted from the
  spatial eigenvalues; decay rate within 1%. Independent check — the eigenvalue
  calculation shares no code with the integrator.
- **Pinning band at 0.84–0.86 of B_c.** Front velocities 1e-17 to 1e-19 inside;
  death below 0.82, invasion at ~5e-3 above 0.88.
- **Multi-peak ladder** (1 peak at 0.84, 2 at 0.86, 3 above) consistent with
  homoclinic snaking.

### True but follows from the reframe

- ∫φ_G = 0 on the pinned soliton (core +0.598, halo −0.598) — the theorem
- G-peak core (+0.1436) — the sign argument
- k₋₂ builds the core-and-halo structure — φ_G is proportional to k₋₂

### Robust but unsurprising

- k₋₂ reduces soliton amplitude (six settings). Adding a linear drain on X
  lowers its amplitude.

### Probably not new

- At k₋₂=0 this is exactly the Brusselator. Localized states and snaking in
  Brusselator-type systems at large diffusion ratios are a studied topic. At
  k₋₂=0.1 the snaking is plausibly the Brusselator's, slightly perturbed.
  **Check the literature before describing it as a Model G result.**

### Retracted — do not reuse

- "k₋₂ creates particle mass" — measured spikes pinned to the walls
- "k₋₂ extends the existence window" — seeds below the critical nucleus
- "periodic and Dirichlet differ by 25×" — wall artifact; bulk is identical
- "mass is extensive in domain size" — boundary-flux quantity
- Everything in `retracted/` — computed from the wrong equations

---

## The question for the author

Pulver & LaViolette, "Stationary dissipative solitons of Model G",
Int. J. General Systems 42(5):519–541 (2013), doi:10.1080/03081079.2013.776313.
Paywalled; mirrors blocked. Corresponding author: **matt@blue-science.org**.

The question is now specific:

> Since ∫φ_G vanishes identically for stationary localized solutions of Model G,
> what quantity do you identify with particle mass? And do your particles
> correspond to X-spikes or X-holes?

The paper would also give their parameter set and a published soliton to
reproduce as an external benchmark.

---

## Pick up here — revised priorities

1. **Write the zero-mass theorem down cleanly.** It is the closest thing in the
   project to testing LaViolette's *math* rather than one simulation of it.
   Short, exact, and it sharpens the author question.
2. **Large D_G.** The only regime where φ_G could be long-range. Start with the
   D_G=100 anomaly.
3. **Hole solitons.** Seed negative-polarity X structures; check whether they
   exist and whether they carry G-wells.
4. **Literature check** on Brusselator localized states and snaking.
5. Only then: 2D. Claims about particles and long-range fields are ultimately 3D
   claims.

Lower priority, still outstanding: k₋₂ dependence of the pinning band; dt/dx
refinement on the pinned soliton; fine mapping of the snaking ladder.

---

## Tools

| file | use |
|---|---|
| `modelg_rosenbrock.py` | **primary solver.** periodic or Dirichlet, stiff-capable |
| `pinning_scan.py` | front-velocity scan — checkpointed, resumable |
| `window_batch.py` | existence-window batch — checkpointed, resumable |
| `soliton_probe.py` | quench probe for subcriticality |

Batch scripts take a time budget in seconds and are re-run until they print DONE.
Use that pattern for anything long.

---

## Traps

Each cost at least one retraction.

0. **Analysis before simulation.** Most of the late-project work numerically
   confirmed consequences of one linear equation. Ask what can be derived before
   asking what can be computed.
1. **Never judge survival at a fixed time.** Track to plateau or machine zero.
   This error happened four times.
2. **Check the seed against the critical nucleus (~55–60)** before any
   nucleation-dependent sweep.
3. **Check the observable can vary in the setting you measure it in.**
4. **Treat L as a convergence variable** alongside dt and dx.
5. **Run subcritical when testing solitons**; supercritical media produce
   wall-pinned spikes under Dirichlet.
6. **Cross-test implementations on identical input** before blaming either.
7. **Stability is not accuracy.** ROS2 at large dt under-reports amplitude.
8. **Ask what your protocol cannot reach.** One seed polarity, one D_G, one
   parameter corner — each was a silent selection effect.

---

## Honest status

A verified solver and a careful 1D characterisation of a soliton family in one
convenient parameter region, with analytically cross-checked tails, a located
pinning band, and a short exact theorem about the mass integral.

The theorem is the most interesting result, and it is a statement about the
reaction scheme itself: under the full-integral reading of mass, Model G
particles are massless by construction. That is a precise question to put to
the theory's authors, not a refutation of it.

## UPDATE 2026-10-11 (29) — the time-loop: toggle k5 forever instead of once

Quenching k5→0 once just diverges (TEST_28 addendum). What if it's
toggled on/off repeatedly, inside the main loop, forever? Derived that a
periodic (not static) protocol escapes the zero-mass theorem's full
force — only the k5-on phase's net φ_X has to cancel over one period,
the k5-off phase is free. Ran it: settles into an EXACT repeating cycle,
same values to 5 decimals every 1.3 time units, held for ~200 time units
with zero drift. Real, stable, perpetually-nonzero mass. But: at every
instant max=min=mean — the field is completely spatially flat. You get
an immortal number, not an immortal structure; the lattice gets erased
on the way to making the mass permanent. Full writeup: TEST_29.

## UPDATE 2026-10-11 (30) — the actual mica-loop: a ring with a local feed point

User clarified the loop idea: not a global clock, a literal bent ring
with a fixed feed point that re-powers whatever structure passes through
it, like a recirculating delay line. Tried two versions. (1) A
permanently-open low-damping zone at one location — this is just a
localized version of the TEST_28 puncture and diverges there regardless
of whether anything arrived. (2) The correct version — leave damping
alone everywhere, only inject a fixed finite kick when the field's peak
is actually passing through the gate. This worked as designed but
revealed something more basic: Model G solitons in this corner don't
circulate on their own. One nucleated (at a random noise-picked
location, not the seed), passed the gate once, got kicked once, then sat
there pinned for 30+ time units with no second pass. No self-propulsion
exists in this system — getting something to move at all has always
required explicit forcing (seen earlier in this project too). So "loop +
feed" is two asks stacked together; only the feeding half was tested
here, because nothing recirculates to feed. Clean negative result, not a
dead end — the combined forced-motion + feed-gate experiment is the real
next step if pursued further. Full writeup: TEST_30.

## UPDATE 2026-10-11 (31) — combine it: force the circulation, then feed it

TEST_30's feed gate worked correctly but had nothing to feed twice,
because nothing in Model G self-propels (TEST_19/20 already showed no
drift bifurcation exists in this corner, by frac or by diffusion
ratio). Fix: stop waiting for the soliton to swim and move the medium
itself — advect the whole field around the periodic ring at a fixed
velocity every step (exact Fourier-shift translation, zero numerical
diffusion), the literal "mica loop physically rotating" picture.
Combined with TEST_30's feed gate: a structure nucleated, got carried
past the gate, kicked, kept circulating, and got re-kicked every lap
(7 laps by t=600, each one re-topping it up). By the last several laps
the amplitude had fully stopped changing (max=7.190, min=-11.971,
unmoving to 3 decimals) -- a real spatial structure, never static,
circulating and repeatedly fed, sustained indefinitely. Doesn't
contradict TEST_28's theorem (that's about static states only; this
one never stops moving). Important caveat: the circulation itself is
NOT something Model G produces on its own -- it's an external bulk
transport added on top, modeling the loop's own physical motion, not a
prediction of the reaction-diffusion equations themselves. Full
writeup: TEST_31.

## UPDATE 2026-10-11 (32) — tried to make the feed real instead of hand-injected

TEST_31's circulating structure worked but the "feed" was a hand kick --
not honest as a Model G result. Tried the real version: bulk of ring
held mildly subcritical (quiet, per TEST_26), one patch genuinely
supercritical, no artificial mass injection anywhere. Result: a plain
seeded bump isn't a soliton -- it just relaxes on the medium's own fast
chemical timescale, and that timescale only gets slow very close to
criticality (0.90 bulk fraction: dead in ~10 units; 0.97: tau~1 unit;
0.999: tau~6.8 units -- still ~4-5x too fast to survive the ~67-unit
lap time). Extrapolating, surviving a full lap unfed needs the bulk
within roughly 0.02-0.03% of B_crit, not 0.1% -- a near-knife-edge
fine-tuning requirement, not a modest one. Didn't push that far (risks
both numerical precision issues sitting that close to a bifurcation,
and the opposite risk from TEST_26 -- near-critical backgrounds are
also easier to spontaneously nucleate from noise, undermining the
"quiet except for the patch" premise). Real, quantified finding, not
just a failed attempt: TEST_31's result requires an external pump:
making the medium feed itself is a much narrower target. Full writeup:
TEST_32.

## UPDATE 2026-10-11 (33) — seeded two bumps, got a 328-site crystal instead

Tried to test soliton-vs-soliton competition on TEST_31's loop (seeded
two bumps 60 units apart, close enough to interact). Neither survived
as a bare seed (same fast relaxation as always in this corner). What
took over instead was the corner's own supercritical instability:
ambient noise tipped the WHOLE ring into a Turing burst around t=75-90,
locking into exactly 328 peaks by t=110 and holding there, unchanged,
for the remaining ~400 time units -- no coarsening at all, unlike the
non-advected TEST_26/27 bursts which visibly coarsened down to 1
survivor. Two numbers tie this back directly: median peak spacing is
exactly 3.0 grid units (TEST_27's critical Turing wavelength), and each
site's amplitude (max 7.191, min -11.989) matches TEST_31's single
circulating soliton almost exactly. So this is ~328 copies of TEST_31's
exact unit, packed at the medium's natural spacing, advecting and being
fed together as one rigid, non-coarsening crystal. Open question:
does feeding itself arrest the coarsening (vs. 1D just coarsening much
slower than 2D/3D)? Needs a no-feed control run to separate the two.
Full writeup: TEST_33.

## UPDATE 2026-10-11 (34) — control: feeding wasn't doing anything to the lattice

Ran TEST_33's exact setup (same seeds, same noise, same corner, same
advection) with the feed-gate kick removed entirely. Result: identical
final state to the fed version -- 328 peaks, max=7.191, min=-11.989,
mean=-0.01061, all matching to the precision measured. The lattice
locked in at the same time and held for the same ~390 time units with
zero kicks. Conclusion: it's hypothesis 1, cleanly -- 1D pattern
coarsening at this corner is just slow (or absent on this timescale),
not something the feeding was arresting. TEST_33's six kicks were
irrelevant to the lattice's survival. Open question still: whether this
is a genuinely permanent crystal or just slow-coarsening on a much
longer horizon (500 time units isn't enough to tell). Full writeup:
TEST_34.

## UPDATE 2026-10-11 (35) — correction to TEST_31, then the real boundary map

Before mapping anything: checked whether TEST_31's "single circulating
soliton" was real. It wasn't -- rerunning TEST_31's exact setup with
peak-counting added shows it was ALWAYS the same 328-site lattice as
TEST_33 (same corner, same noise seed). TEST_31's narrative (one
structure, kicked every lap) was tracking the global max within a
lattice that had already filled the whole ring. TEST_30's "pinned
soliton" was very likely the same lattice sitting still (no advection
there). TEST_33/34 are unaffected (they explicitly counted peaks).

Built the real test instead: the genuine validated A=0.5/frac=0.85
soliton template (provably static, zero-net, from TEST_9) on a loop
with the same advection + feed-kick mechanism, sweeping kick amplitude.
Result: a real but NARROW stable window, roughly -0.35 to +0.50 (out
of baseline amplitude ~2.0) -- outside it the soliton collapses to
flat background. The positive-side failure mode is specific: one
oversized kick is always survivable (settles back to baseline over
the ~50-unit gap before the next lap), but a SECOND one above
threshold is usually fatal. So: feeding can sustain a genuine isolated
soliton (TEST_31's core idea survives), but only within a real,
measured, fairly narrow band, not "generically for any reasonable
kick." Why the second kick specifically breaks it isn't resolved.
Full writeup: TEST_35.

## UPDATE 2026-10-11 (36) — "feed it to make it solid" answered: you don't need to

TEST_34 already showed the lattice survives fine unfed. The real
question was structural integrity: damage it, does it heal, does
feeding help? Rebuilt the locked 328-site lattice, wiped a 30-unit
span (~9 peaks lost), ran two branches (fed vs unfed) for 300 more
time units from the identical damaged state. Result: heals almost
completely within 15-20 time units on its own, and the fed/unfed
branches land on IDENTICAL final states (328 peaks, gap_frac 0.0080
both). The 4 kicks delivered in the fed branch made zero measurable
difference, same conclusion as TEST_34. The lattice's solidity isn't
something fed into it -- it's a property of the supercritical corner
itself (the same Turing instability that built it from noise also
regrows any hole in it). Feeding is simply inert on a system that
already self-heals. Open: whether much bigger damage (half the ring)
or a much longer horizon would behave differently -- not tested.
Full writeup: TEST_36.

## UPDATE 2026-10-11 (37) — the lattice as a direct test case for the mass question

Ran the identical locked lattice with ZERO advection (the clean test
TEST_31's advected version couldn't give) for ~2100 time units -- 4x
longer than any prior check. Mean phi_X does NOT decay toward zero as
TEST_28's static-state theorem would suggest for a true fixed point --
it flattens at a fixed nonzero value (-0.010624) and holds there with
no further change for the last 500+ time units measured. This isn't a
violation of TEST_28's theorem (that's exact and still holds for truly
static states) -- it shows "looks completely frozen for thousands of
time units" and "is an exact point-by-point fixed point" are different
claims, and only the second is covered by the zero-mass theorem. If
this generalizes, it's a real opening for subquantum kinetics: a
system doesn't need to be literally unchanging forever to carry
persistent nonzero mass, just never finish settling in a way too slow
to detect. Full writeup: TEST_37.

## UPDATE 2026-10-11 (38) — defect dynamics: not attraction/repulsion, a counting constraint

Tested whether two wounds on the lattice interact like real crystal
defects. Result doesn't look like diffusive interaction at all: single
wound and "close" (20-unit gap) both heal back to the full 328 peaks;
"medium" (70-unit gap) and "far" (220-unit gap) BOTH settle permanently
at 327 -- one peak short, stable for the full 250-unit run, with no
distance-dependent trend between medium and far. Leading explanation
(not directly proven): the ring (1000 units) doesn't divide evenly by
the lattice's natural wavelength (~3.0-3.05 units) -- 1000/3.05~327.9,
not an integer, forcing a hidden commensurability mismatch somewhere.
An intact lattice carries this invisibly; healing from ONE connected
wound reconstructs it the same way, but healing from TWO separate,
disconnected wounds apparently re-negotiates local spacing twice
independently, netting one fewer period overall. Direct test of this
explanation (rerun on a ring length that IS an exact integer multiple
of the wavelength) not yet done. Full writeup: TEST_38.

## UPDATE 2026-10-11 (39) — confirmed: the lost peak is ring-specific, not universal

Direct falsification test of TEST_38's commensurability hypothesis:
reran the single-wound vs two-far-wounds comparison on a DIFFERENT
ring length (L=900 instead of 1000). Result: at L=900, BOTH cases heal
back to the full original count (296) -- the "two disconnected wounds
lose exactly one peak" effect from TEST_38 does NOT reproduce. This
confirms the effect is tied to this specific ring's relationship to
the lattice's selectable spacing (commensurability), not a universal
rule about healing in two disconnected places. Rules out the
alternative "always costs one period" explanation. Still open: no
predictive rule yet for which L values lose a peak and which don't --
would need a real sweep across many ring lengths (~30-40 min compute)
to map out. Full writeup: TEST_39.

## UPDATE 2026-10-11 (40) — the ideal-loop sweep: no clean rule found

Ran the ring-length sweep LATTICE_SYNTHESIS.md proposed (L=850, 950,
1050, 1100, combined with the known L=900, 1000 from TEST_38/39) to
try to find a predictive "which loop length makes the most stable
lattice" rule. Six-point result:

| L    | npeaks | spacing | single heals to | far heals to |
|------|--------|---------|------------------|--------------|
| 850  | 280    | 3.0357  | 280 (full)       | 278 (-2)     |
| 900  | 296    | 3.0405  | 296 (full)       | 296 (full)   |
| 950  | 311    | 3.0547  | 311 (full)       | 311 (full)   |
| 1000 | 328    | 3.0488  | 328 (full)       | 327 (-1)     |
| 1050 | 347    | 3.0259  | 346 (-1)         | 346 (-1)     |
| 1100 | 364    | 3.0220  | 363 (-1)         | 364 (full)   |

TEST_38/39's clean dichotomy ("single wounds always heal fully, only
disconnected double wounds sometimes lose a peak") **does not hold** at
L=1050 or L=1100. At L=1050 a single wound loses a peak too. At
L=1100 the pattern inverts outright -- the single wound loses a peak
but the two-far-wounds case heals back to the full count. No
monotonic trend with L, spacing, or any simple L-mod-wavelength measure
sorts these six into a predictable order. Lock-in overshoot also
doesn't correlate with healing cleanliness (L=950, the best healer,
had the biggest overshoot of the four new points).

Honest conclusion: this is a real falsification (rules out "pick the
right L and defect loss goes away" as a design rule) but not the
predictive "ideal loop" metric the synthesis doc hoped to extract.
Likely culprit now suspected: wound placement/phase relative to local
lattice registration at the moment of healing, a per-event property,
not a per-ring-length one -- untested so far. Full writeup: TEST_40.

## UPDATE 2026-10-12 (41) — found the drift: real, but dying out fast

Pushed TEST_37's zero-advection long-run from its old stopping point
(t=2080) out to t=3400+, specifically tracking the RATE of change of
the mean/max/min, not just their displayed values. Result: the mean's
rate of change dropped ~5 orders of magnitude, from 1.5e-5/unit early
on to 2.8e-10/unit by t=3300 -- essentially at the numerical noise
floor. The mean (-0.010626) has, for all practical purposes, stopped
moving. Min is still creeping, decelerating ~27x over the same window,
and went through a damped OSCILLATION (not pure monotonic decay)
between roughly t=1200-2200 before settling into a slow one-directional
creep again.

Honest resolution of TEST_37's open question: this is not a
counterexample to TEST_28's zero-mass theorem. The state was never
exactly static -- it's a slow breather, always in some (now
vanishingly small) motion -- so the theorem's premise never actually
applied. "Looks frozen" just took much longer to become true than
TEST_37's 2080-unit run could show. Full writeup: TEST_41.

Also running in parallel: TEST_42, a direct phase-controlled grain-
boundary experiment (seed two lattice domains with a chosen phase
offset instead of inferring mismatch from wound-healing). Zero-shift
control case completed clean (328 peaks, no defect, as expected). The
half-wavelength mismatch case is in progress as of this update.

Both tests run under a sandbox that resets periodically (sometimes
within ~20 min, sometimes after many hours) -- scripts now checkpoint
every 60 time units specifically so a reset only costs a few minutes
of recompute, not the whole run.

## UPDATE 2026-10-12 (43) — playing the lattice: pinned peaks, mobile amplitude

New question: instead of feeding with same-sign kicks (TEST_34, no
effect) or wiping patches (TEST_36/38), what if you continuously push
ONE fixed point back and forth, alternating sign, once the lattice is
locked -- "playing" it like a drum instead of feeding it.

T_F=10 case (complete, 500 time units): peak count stayed at 328 the
entire run -- no damage, no growth. Peak POSITIONS barely moved at all
(max displacement 0.75 grid units anywhere, no distance trend from the
drive site -- noise level). But the local AMPLITUDE landscape near the
drive site reshaped hard and hadn't finished by t=500 -- a probe 30
units away moved from -8.79 to -3.02, still climbing, nothing like
TEST_36's ~15-20 unit healing timescale.

Read together: the lattice resists this kind of sustained alternating
push not by healing back quickly, but by refusing to let its peaks
move positions at all -- it would rather deform existing peak/trough
amplitudes slowly and incompletely than translate the disturbance into
motion. A stronger form of rigidity than the healing tests implied.
T_F=30 and T_F=80 cases running in background for comparison across
forcing speed. Full writeup: TEST_43.

## UPDATE 2026-10-12 (43-final) — forcing response is frequency-independent

TEST_43's three forcing periods (T_F=10, 30, 80) all completed. The
probe 30 units from the drive site lands at essentially the SAME final
value regardless of forcing speed (-3.02, -3.00, -3.01 respectively,
an 8x frequency range producing <0.02 difference). Peak count held at
328 in all three. The alternating forcing averages to zero per cycle
but the lattice's response doesn't cancel, and that response depends
on total push duration/strength, not frequency.

Important caveat added after TEST_44 (below): this effect was never
checked against a no-forcing control, and TEST_44 found the lattice
drifts locally even with ZERO external perturbation. TEST_43's
"amplitude reshaping" is probably still real (it's much larger and
clearly starts right at the drive site) but its exact magnitude should
be treated as unconfirmed until run against a proper control.

## UPDATE 2026-10-12 (44) — testing "matter begets matter": a clean NO

Direct test of LaViolette's autocatalytic-matter claim: boost one
lattice peak's mass by 1x/2x/4x and see if it keeps growing / pulls
mass from neighbors (accretion) vs just heals (dissipation). Ran a
proper unboosted CONTROL alongside the 1x case for comparison.

Result: the boosted case and the zero-boost control are
indistinguishable after the initial ~25-unit healing window (matched
to within 0.001-0.002 through t=425, well inside noise). The boost
leaves no lasting trace. The "local mass drift" that looked like
accretion at first is actually the lattice's own AMBIENT internal
dynamics (individual peaks were never perfectly identical -- spacing
varies 2.75-3.25 units -- and are apparently still slowly
re-equilibrating regardless of any outside disturbance). Caught this
specifically by running the control, without which this would have
been reported as a false positive for accretion.

Honest scope: this falsifies "matter attracts matter" for ONE specific
case (disturbing an already-locked lattice with a local mass spike at
1x boost). 2x/4x cases still running to check for a threshold effect.
Says nothing about TEST_33's noise-triggered initial growth burst,
which does show runaway-looking behavior before locking -- that's a
different regime, not yet tested against this same question.

## UPDATE 2026-10-12 (42-final) — phase mismatch vanishes during growth

TEST_42 fully complete: zero-shift control, quarter-wavelength, and
half-wavelength (maximal) phase mismatch cases ALL locked to 328 peaks
with NO visible defect at either junction -- confirmed both by peak
count and by direct visual/spacing inspection of the field right
through the seeded junction. Even the maximal mismatch gets completely
erased during the noise-to-lattice growth transient; the system just
picks one consistent global phase regardless of what was seeded on
either side.

This means TEST_38-40's occasional "lose a peak after healing two
wounds" effect is NOT simply growth-stage phase mismatch showing up
later -- deliberately-seeded growth-stage mismatch doesn't survive at
all, so whatever causes wound-healing's peak loss must be specific to
the healing process itself (patching a damaged already-formed lattice
is different physics from growing the whole thing in from noise).
Natural next step if continued: test phase at HEALING time (wound a
formed lattice at a deliberately chosen local phase) rather than
growth time. Full writeup: TEST_42 final.

## UPDATE 2026-10-12 (45) — ring-size sweep for mass accretion, in progress

Testing whether TEST_44's "no accretion" null result (boosted vs
control indistinguishable) holds across ring lengths, same as TEST_40
did for defect healing. L=850 (280 peaks) and L=950 (311 peaks) both
CONFIRM the null result -- boosted and control trajectories match to
within 0.0004-0.004 throughout. L=1050 and L=1100 still running. So
far: no accretion effect at ANY tested ring length, matching the
original L=1000 result from TEST_44.

## UPDATE 2026-10-12 (14) — TEST_46: ring -> sphere, curvature focuses the pattern onto one spherical-harmonic degree

User asked what happens if the ring becomes a sphere ("waves would focus,
maybe multiple lattices"). Built a NEW solver (`modelg_sphere.py`) --
the ring's exact-FFT diffusion doesn't generalize to a sphere; diffusion
there is diagonal in spherical-harmonic (l,m) space instead, eigenvalue
-l(l+1)/R^2. No fast SHT library installable here (network unreachable
for pip), so hand-built a dense transform with scipy's `sph_harm_y` +
Gauss-Legendre quadrature. Verified it properly before trusting results:
round-trip exact to 1e-14 on band-limited fields, diffusion-only decay of
a pure mode matches the analytic rate to 14 digits. Caught a real bug in
passing: at dt=0.01 an unstable mode decayed instead of growing (looked
like no instability existed); dropping to the ring project's standard
dt=0.002 fixed it -- the Strang-splitting error at the larger dt was
enough to flip a near-marginal mode's sign. dt=0.002 is load-bearing
precision, not an arbitrary inherited constant.

Picked R=4.5 so the ring's own known most-unstable wavenumber (k*=2.236)
maps to spherical degree l*~10 -- inside an affordable truncation
(Lmax=16, Ngrid=1152). Seeded pure broadband noise, no planted location.
Result: locked (amp flat by t=60, held to t=160) with 63% of all pattern
power in a SINGLE degree, l=9, and nearly all the rest in its neighbors
l=8/l=10 -- a sharp, narrow spectral peak landing almost exactly on the
flat-ring-predicted l*~10. Curvature genuinely "focuses" the pattern
onto one discrete mode, confirming real spherical Turing-pattern theory.
But it's ONE global standing-wave pattern (multiple degenerate
orientations at l=9, not literally separate independent lattices like
the ring's 328 individual peaks). Resolution here (Lmax=16) is ~30x
coarser than what matching the ring's actual lattice density would need
(l~300+, needs a fast O(N log N) SHT, not available). Open: does a
different radius track l* as predicted; does a different noise seed
just reorient the same l=9 pattern (as theory predicts) rather than pick
a different l; could finer resolution reveal nested fine structure
inside the l=9 envelope.

Files: `modelg_sphere.py`, `test46_sphere_lockin.py`, `test46_result.json`,
`TEST_46_SPHERE_LOCKIN.md`, two PNGs. TEST_41 (mass drift, ~t=9000/12000)
and TEST_45 (ring-size accretion sweep, on L=1100 now, last ring) both
still running concurrently in background, both survived a sandbox reset
mid-sphere-test via the established checkpoint/resume pattern.

## UPDATE 2026-10-15 (15) — TEST_47: FRAC sweep complete, full table

Stepped out of the standard corner (FRAC=1.05) to test whether TEST_42's
"phase mismatch always heals, zero defects" finding is general or an
artifact of sitting barely past the Turing threshold. Swept FRAC = 1.2,
1.5, 2.0, 3.0, 5.0 on the standard L=1000 ring.

| FRAC | peaks | spac_mean | spac_std | irregularity | amp |
|---|---|---|---|---|---|
| 1.05 | 328 | 3.049 | 0.131 | 4.3% | 19.37 |
| 1.2  | 376 | 2.659 | 0.143 | 5.4% | 22.87 |
| 1.5  | 440 | 2.273 | 0.148 | 6.5% | 27.63 |
| 2.0  | 496 | 2.015 | 0.238 | 11.8% | 33.87 |
| 3.0  | 420 | 2.382 | 0.389 | 16.3% | 43.93 |
| 5.0  | 455 | 2.197 | 0.438 | 19.9% | 62.91 |

Three separate trends: irregularity climbs monotonically (4%->20%);
amplitude climbs monotonically (19->63); but PEAK COUNT IS NOT
MONOTONIC (328->376->440->496->420->455) -- past FRAC~2 the selected
density stops following one smooth curve. Single seed per FRAC though,
so this could be "FRAC's own preference" or "which local optimum this
seed fell into" -- unconfirmed, flagged as the natural next step (rerun
with multiple seeds per FRAC).

Bottom line: even at 5x threshold, STILL one single coherent lattice,
never fragments into separate domains. TEST_42's no-defects finding
holds up across a full order of magnitude of supercriticality, not
just near-threshold. Did not re-run TEST_42's specific phase-mismatch
protocol at higher FRAC though -- only tested "does one clean lattice
form," not "does a seeded mismatch survive" at these new FRACs.

Files: test47_frac_sweep.py, test47_frac{1p2,1p5,2p0,3p0,5p0}.json,
TEST_47_FRAC_SWEEP.md, test47_frac_sweep_summary.png.

TEST_41 (mass drift) at ~t=10060/12000, TEST_45 (ring-size accretion)
on its last case (L=1100 boost1x, ~t=350/400) -- both nearly done,
both still running in background.

## UPDATE 2026-10-15 (16) — TEST_45 COMPLETE: ring-size accretion sweep, null result holds everywhere

All four ring lengths finished (850, 950, 1050, 1100), joining TEST_44's
original L=1000. Full table:

| L | peaks | control final mass | boost1x final mass | |diff| |
|---|---|---|---|---|
| 850 | 280 | -2.7275 | -2.7279 | 0.0005 |
| 950 | 311 | -2.6755 | -2.6796 | 0.0041 |
| 1000 | 328 | 6.7893 | 6.7900 | 0.0007 |
| 1050 | 347 | -7.6516 | -7.6516 | 0.0000 |
| 1100 | 364 | -7.0546 | -7.0550 | 0.0004 |

Every length converges to within 0.0000-0.0041 -- all inside the
ambient-drift noise band. "Matter begets matter" null result from
TEST_44 holds at EVERY ring length tested (280-364 peaks), not just
L=1000. Not re-tested: 2x/4x boosts at other lengths, or a different
corner.

Files: TEST_45_RING_SIZE_ACCRETION_FINAL.md plus all test45_L*.json/npz.

TEST_41 still running solo in background (~t=10180/12000, final
stretch to confirm the mass-drift noise floor holds all the way out).

## UPDATE 2026-10-16 (17) — TEST_41 COMPLETE at t=12,000

Full run finished. Mean pX stayed frozen at the noise floor
(-0.01062894, essentially unchanged in the 5th decimal since ~t=3300)
all the way out to t=12,000 -- confirms TEST_37/41's resolution holds
over an extremely long horizon: the lattice settles to a state so close
to static it's indistinguishable from exactly static at normal
precision, consistent with (not contradicting) TEST_28's zero-mass
theorem for genuinely static states.

TEST_48 (octagon, pure noise) also completed its full T=150 run,
locked and stable (amp ~20.2-20.3) since ~t=80.

Files: test41_history.json/checkpoint.npz, test48_result.json.

## UPDATE 2026-10-17 (18) — TEST_51 complete: zero entrainment to a traveling field, even at resonance

TEST_51 (motor-idea traveling wave, inspired by the rotor/stator winding idea) finished both cases fully:
- 4-pole generic case and 328-pole "resonant" case (pole count matches the lattice's own peak count).
- Result: best-matching shift stayed EXACTLY 0.0 at every single checkpoint, for both cases, across 3 full laps of continuous traveling forcing (300 time units, lap time 100).
- Correlation against the original pattern slowly decayed in both (poles4: 0.996->0.935, poles328: 0.999->0.938) -- amplitude/shape reshaping, not positional drift.
- Peak count stayed at 328 in both cases throughout.
- This is the strongest "no entrainment" result in the project: a continuously traveling field, matched to the lattice's own wavelength, produces literally zero measured translation.

TEST_52 (extreme forcing amplitude sweep, same resonant 328-pole traveling wave, AMP up to 200x TEST_51's) launched and running.
First case (AMP=2.0, 4x TEST_51's amplitude) in progress at t=160/200: still npeaks=328, still best_shift=0.00 exactly, corr degrading a bit faster (0.963 vs ~0.975 at the same point in TEST_51) -- shape reshaping faster under stronger forcing, but still zero translation and zero fragmentation so far.
