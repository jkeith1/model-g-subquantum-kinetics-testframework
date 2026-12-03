# The Loop & Lattice Arc — where this landed, and where "ideal loop" fits next

This pulls together TEST_29 through TEST_39 into one coherent story.
It started as a question about whether "feeding a loop" could make
mass permanent, and ended up somewhere more specific and more
interesting: a self-forming, self-healing lattice with its own open
questions about mass and structure. This is the map of how we got
there, what's actually established, and what "find the ideal loop"
would mean as the next phase.

---

## 1. The question that started it

TEST_28 proved a theorem: any Model G state that is *exactly* static
(unchanging in time) must have zero net mass (⟨φ_X⟩ = ⟨φ_G⟩ = 0),
for any corner with k5 ≠ 0. That's bad news for subquantum kinetics if
it wants persistent, massive, locally-created structures — unless
there's a way to keep something "alive" (never truly static) while
still holding steady, bounded, nonzero mass forever. The loop idea was
the attempt to engineer exactly that: a structure that never stops
moving, so the theorem's premise never applies.

## 2. What didn't work, and why it's still useful to know

- **Toggling k5 on and off everywhere, forever (TEST_29)**: produces a
  real, stable, perpetually-nonzero-mass cycle — but it costs all
  spatial structure. What survives is a flat number oscillating in
  time, not a thing. Mass without matter.
- **A permanently "leaky" patch in the ring (TEST_30, attempt 1)**:
  just reproduces TEST_28's one-shot quench divergence, localized. A
  permanent hole isn't a pump.
- **A correctly-built feed gate, but nothing circulating (TEST_30,
  attempt 2)**: Model G solitons don't self-propel (confirmed
  independently by TEST_19/20's drift-bifurcation search). A feed gate
  with nothing passing through it twice does nothing.
- **Making the medium feed itself, no hand injection (TEST_32)**:
  possible in principle, but needs the bulk held within roughly
  0.02–0.03% of its own critical threshold just to survive one lap —
  a near-knife-edge fine-tuning requirement, not a free mechanism.

## 3. The actual working mechanism, and the correction that mattered

**Bulk advection + a feed gate (TEST_31)** — move the whole medium
rigidly around the ring (the literal "bend the mica back on itself"
picture) and inject a small bounded kick wherever the circulating
structure crosses one fixed point — looked like a clean win: a single
soliton, fed every lap, settling into a perfectly stable, non-decaying,
genuinely moving structure.

**It wasn't a single soliton.** TEST_33 (seeding two bumps instead of
one, same corner, same noise) revealed that this parameter corner
(A=14, FRAC=1.05 — supercritical everywhere) doesn't support lone
discrete structures at all. Ambient noise alone fills the *entire*
ring with a Turing lattice — 328 evenly-spaced peaks, locked wavelength
≈3.0 grid units (the same critical wavelength TEST_27 found in 3D).
Re-checking TEST_31 with proper peak-counting confirmed it had been
the same 328-site lattice the whole time; "one structure, fed every
lap" was just the global maximum of an already-full crystal. The
single-soliton story in TEST_30/31 was a mischaracterization, corrected
in TEST_35.

The *actual* single-soliton boundary (built properly afterward, TEST_35,
using the real validated A=0.5 soliton template rather than the
accidental lattice) does hold up — feeding sustains an isolated
structure — but only in a narrow window, roughly −0.35 to +0.50 around
baseline amplitude, with a sharp and asymmetric failure mode: one
oversized kick is always survivable, a second one above threshold is
usually fatal.

## 4. The lattice itself — what it actually does

Once the mischaracterization was corrected, the lattice became the
real subject, and four clean results came out of studying it directly:

| Test | Question | Finding |
|---|---|---|
| TEST_34 | Does feeding sustain the lattice? | No — identical fed vs. unfed outcomes. The lattice is self-stable; TEST_31's kicks were doing nothing. |
| TEST_36 | Does it self-heal if damaged? | Yes, fast (~15–20 time units for a 10-site wound), with or without feeding — healing is intrinsic to the supercritical corner, not something fed in. |
| TEST_37 | Does its mass decay to zero like a true static state should (per TEST_28)? | No — run ~2100 time units with **zero advection**, the mean flattens at a fixed nonzero value (−0.010624) and stops moving. "Looks completely frozen" and "is an exact fixed point" turned out to be different claims, and only the second is bound by TEST_28's theorem. |
| TEST_38 / TEST_39 | Do two separated defects interact like real crystal defects? | Not diffusively. A single wound (or two close together) always heals to the full count; two wounds far enough apart to heal independently sometimes settle one peak short — but TEST_39 showed this is tied to the specific ring length's commensurability with the lattice's own spacing, not a universal rule (a different ring length, L=900, showed no peak loss at all under the same test). |

## 5. The honest bottom line, in one paragraph

This corner of Model G doesn't produce lone, fed, immortal particles —
it produces a self-organizing lattice that forms itself from noise,
holds its own shape without any external energy input, repairs damage
on its own, and — most interestingly for the original question — seems
to carry a genuinely nonzero, non-decaying net mass despite looking
completely static by every available measure. That last point is the
one actual opening this whole arc found for the subquantum-kinetics
question it started from: not "feed something to keep it alive
forever," but "a system that looks finished settling can still be
carrying mass the zero-mass theorem says it shouldn't have, because it
never actually finishes settling at the level that matters."

## 6. What's still genuinely open

1. Is TEST_37's nonzero plateau truly permanent, or just settling
   slower than 2100 time units can show? Not resolved.
2. Is there a predictive rule for which ring lengths lose a peak under
   two-wound healing (TEST_38/39)? Only two lengths have been checked
   (1000 → loses one, 900 → doesn't).
3. Does the commensurability mismatch relate to how *stable* a given
   lattice is overall — i.e., is a ring that fits its wavelength
   exactly a *better* lattice (less residual drift, faster lock-in,
   less likely to lose structure under stress) than one that doesn't?

---

## 7. Where this points next: "the ideal loop"

This is the natural next phase, and it reframes several of the open
threads above into one organized question: **across ring length,
advection speed, and corner parameters (B, k5, D_Y), which combination
produces the most stable lattice** — and what does "most stable" even
mean, concretely enough to measure?

A defensible operational definition, built directly from what this
project has already measured:

- **Fast, clean lock-in**: time from noise to a fixed peak count, with
  no overshoot-then-settle (TEST_33's burst went 111→335→328, a 7-peak
  overshoot before settling — a "better" ring might lock in
  monotonically).
- **Zero or minimal residual drift**: TEST_37's mean took ~2000 time
  units to fully flatten and never quite stopped moving at the sixth
  decimal — an "ideal" ring might flatten faster and harder.
- **Commensurate, not approximately commensurate**: TEST_39 suggests
  a ring length that divides evenly by the lattice's natural spacing
  avoids the defect-counting pathology entirely — a strong, concrete,
  testable candidate for what "ideal" means.
- **Damage tolerance**: does a more commensurate lattice heal *every*
  defect configuration back to its original count (not just some), and
  does it do so faster?

A first concrete pass at this, if you want to go there next: sweep
ring length across a range that brackets several multiples of the
≈3.0–3.1 natural wavelength band (so some lengths land close to exactly
commensurate and some don't by design, rather than by luck as in
TEST_39), and for each one measure lock-in time, residual drift after
a long run, and whether two-separated-wound healing loses a peak. That
would turn TEST_39's one-off finding into an actual map, and give a
real, data-backed answer to "what loop produces the most stable
lattice" rather than an extrapolated guess.

## Files referenced in this synthesis
TEST_28 through TEST_39, all delivered earlier in this conversation;
`CLIFF_NOTES.md` has the full chronological log if any individual
result needs re-checking in more detail than this summary gives.
