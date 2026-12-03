# Test 42 — grain boundaries, built on purpose: the mismatch vanishes

TEST_40 broke the clean ring-length defect-healing story from TEST_38/39
and flagged "wound placement relative to local lattice phase" as the
likely real variable behind the mess, untested at the time. This builds
that test directly: instead of wiping patches and inferring mismatch
after the fact, seed two regions of the ring with a deliberately chosen
phase offset between them and watch what happens as the pattern grows
in from a small-amplitude linear seed.

## Method

Same corner, same ring (L=1000, N=4000). Seeded a small-amplitude cosine
at the lattice's own wavelength (λ≈3.05) across the whole ring, with a
phase field that jumps by a chosen amount between two junctions (at
x=250 and x=750), blended smoothly over a 10-unit width. Three cases,
run from the identical noise floor, 2500 time units each: zero phase
shift (control), quarter-wavelength (π/2), half-wavelength (π — the
maximum possible mismatch).

## Result: all three lock to 328 peaks, and the mismatch is invisible

| case | phase shift | final peaks |
|---|---|---|
| zero shift (control) | 0 | 328 |
| quarter-wavelength | π/2 | 328 |
| half-wavelength | π | 328 |

Same peak count in every case — including the maximal mismatch, which
should be the hardest case to absorb cleanly. Looking at the actual
field near the seeded junction (x=250) confirms there's no hidden
defect being masked by the peak count: **the lattice is visually
indistinguishable from the control right through the junction in all
three cases** — no kink, no compressed or stretched region, no missing
or extra peak locally. A spacing check near the junction versus far
from it in the half-wavelength case found spacings in the normal
2.75-3.25 band in both places, with no concentration of irregularity
at the junction specifically.

## What this means

The deliberately imposed phase mismatch **does not survive the growth
process.** During the transient burst from the small-amplitude linear
seed to the full locked lattice, the system doesn't carry the two
regions' different starting phases through to the final state — it
picks one single, globally consistent phase for the whole ring,
regardless of what was seeded on either side of the junction. This is
a clean, if somewhat anticlimactic, answer to the question TEST_40
raised: phase mismatch, deliberately and maximally imposed from the
start, gets erased during lock-in rather than frozen into a visible
grain boundary.

This reframes TEST_38-40's whole defect-dynamics story. Those tests
found real, reproducible effects (sometimes losing a peak after
healing wounds), but TEST_42 shows that a genuine, maximal phase
discontinuity — built in from the very start of growth, not inferred
after the fact — doesn't produce a comparable, persistent structural
signature. The two effects are evidently not the same mechanism:
wound-healing's occasional peak loss is NOT simply "the lattice
revealing a phase mismatch that was already latently there." Something
about the specific dynamics of healing a wound (as opposed to growing
in from noise with a built-in phase jump) is what produces TEST_38's
result — the growth process is far better at averaging out a seeded
mismatch than wound-healing is at avoiding the occasional lost peak.

## Honest status

- All three cases are complete, consistent, and directly comparable
  (identical corner, ring, seed methodology, run length).
- This doesn't fully retire the "phase matters" hypothesis from
  TEST_40 — it shows growth-stage phase mismatch washes out, but says
  nothing about phase at the moment of *healing* a wound in an already
  -formed lattice, which is the actual mechanism TEST_38-40 were
  testing. The natural next step, if this thread is worth continuing,
  is a wound placed at a deliberately chosen phase relative to the
  local lattice (not grown in from scratch) to see if phase at
  healing-time (not growth-time) is what actually matters.
- Spacing analysis was done only for the half-wavelength case near one
  junction; the quarter-wavelength case and the second junction (x=750)
  weren't separately checked, though the global peak count and visual
  field match make a hidden defect there unlikely.

## Files
`test42_phase_grain_boundary.py`, `test42_phase_grain_boundary_log.txt`,
`test42_zero_shift.json`, `test42_half_lambda.json`,
`test42_quarter_lambda.json`, `test42_summary.json`.
