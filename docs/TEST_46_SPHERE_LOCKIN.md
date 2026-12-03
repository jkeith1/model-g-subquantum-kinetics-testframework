# Test 46 — the ring becomes a sphere: does curvature focus the pattern into multiple lattices?

The question: "what if we changed the ring into a sphere, then the waves
would focus and maybe we'd get multiple lattices?" This is a real,
named effect in Turing-pattern theory — on a closed curved surface, the
same instability that picks a wavelength on a flat domain instead picks
a discrete **spherical harmonic degree l**, and the resulting pattern
has `2l+1` independent modes at that degree (the degeneracy an animal's
coat-spot or embryo pre-pattern models exploit). This test builds that
directly for Model G, at the project's standard corner.

## Why this needed a new solver, not just a bigger grid

Every ring test's diffusion step is exact and free because `∇²` is
diagonal in 1D Fourier space — `step = FFT, multiply by exp(-Dk²dt), IFFT`.
On a sphere, the Laplace-Beltrami operator is instead diagonal in
**spherical harmonic** space, with eigenvalue `-l(l+1)/R²` for degree l
(independent of order m — so all `2l+1` orientations at a given l grow
or decay at exactly the same rate, which is the degeneracy that lets
multi-lobed patterns emerge from noise). The fast library for this
(`pyshtools`, `SHTns`) isn't installable here right now — the sandbox's
network path to the package index is unreachable. So this hand-built a
dense spherical harmonic transform instead, using `scipy.special.sph_harm_y`
(confirmed available) plus exact Gauss-Legendre quadrature in colatitude.
**Verified before trusting any physics result**: round-trip transform on
a known band-limited field recovers its coefficients to 1e-14, and a pure
single-(l,m) mode decays under the diffusion-only step at exactly the
predicted `exp(-D·l(l+1)/R²·dt/2)` rate, matched to 14 digits.

A real bug surfaced during that verification process and is worth
recording: at `dt=0.01` (5× the ring project's usual `dt=0.002`), a
seeded unstable mode **decayed** instead of growing — looking like no
instability existed at all. Direct comparison against the flat-space
dispersion relation (computed from the same reaction Jacobian) confirmed
the mode *should* grow at that wavenumber. Dropping back to `dt=0.002`
fixed it immediately — the Strang-splitting (diffuse/react/diffuse)
error at `dt=0.01` was large enough to flip the sign of a near-marginal
mode's net growth. This cost real debugging time and is a good reminder
that this project's fixed `dt=0.002` isn't an arbitrary inherited
constant — it was load-bearing precision, and changing it silently
breaks results rather than just being "a bit less accurate."

## Method

Same corner as every ring test (A=14, B=1.05·B_CRIT, standard k's/D's).
Picked sphere radius R=4.5 so the already-known flat-space most-unstable
wavenumber (k*=2.236, from the ring's own dispersion relation) maps to
spherical degree l*=k*·R≈10 — landing inside an affordable truncation
(Lmax=16, grid 24×48=1152 points, Nlm=289; a dense transform this size
costs ~1-2 minutes for the whole run, versus hours at the ring-matching
resolution a fast SHT library would need). Seeded with **pure small
broadband noise** (no bumps, no preferred location) — exactly like the
very first ring lock-in test, so where any lobes land and which l wins
is not planted, it has to emerge on its own. Ran to t=160 (amplitude was
already flat by t=60, so t=60–160 is pure confirmation that it's really
locked, not still evolving).

## Result: yes — the pattern locks almost entirely onto ONE spherical harmonic degree

| l | % of total pX power |
|---|---|
| 7 | 1.5% |
| **8** | **18.3%** |
| **9** | **63.2%** |
| **10** | **12.0%** |
| 11 | 2.5% |
| all others | <1% each |

**63% of the pattern's entire power sits in degree l=9 alone**, with
essentially all the rest in its immediate neighbors l=8 and l=10 — a
sharp, narrow spectral peak, not a smeared mess across many degrees.
This lands almost exactly on the l*≈10 predicted purely from the flat
ring's own dispersion relation (k*=2.236) mapped through `l(l+1)=k²R²` —
the curved-surface instability is selecting essentially the same
physical wavelength the ring always has, just expressed as a discrete
degree instead of a continuous wavenumber, exactly as spherical
Turing-pattern theory predicts.

The rendered field (`test46_sphere_pattern.png`) shows this visually: a
genuine standing-wave pattern of alternating high/low regions tiling the
sphere, not a single bump and not disordered noise. The crude
grid-local-maximum "lobe counter" I first wrote (count = 93) is not
trustworthy — it picks up small-scale numerical ripple as fake "peaks";
the power spectrum is the honest, reliable answer here, and it says the
pattern is overwhelmingly one coherent degree-9 structure, which (being
a real combination of several degenerate `m` orientations at l=9, since
pure noise doesn't pick a single `m` cleanly) is what gives the visible
multi-lobed, quilted look rather than a simple single axis-aligned
pattern.

## What this means for "would we get multiple lattices?"

**Partially yes, reframed**: curvature does force the pattern to
organize around one discrete, well-defined mode (degree 9) instead of a
free-running repeating wavelength — that's the "focusing" the question
anticipated, and it's a real, clean, falsifiable finding. But it's not
literally "multiple separate lattices" in the sense of several
independent domains like the ring's 328 individual peaks; it's **one
global standing-wave pattern at a single selected degree**, whose `2l+1`
possible orientations (19 of them, at l=9) are all degenerate — meaning
if you reran from a different noise seed, you'd likely get a
*differently oriented* version of the same l=9 pattern, not a different
l altogether (that's the predicted and well-known behavior of this kind
of symmetry breaking). Whether a much higher-resolution sphere (closer
to the ring's actual lattice density, which needs l in the hundreds, out
of reach of this hand-built transform) would show the fine lattice
*within* that l=9 envelope the way flat 2D Turing systems sometimes
nest short-wavelength texture inside a long-wavelength envelope is an
open, unanswered question this test's resolution can't reach.

## Honest status

- This is a genuinely new, properly verified solver (diffusion
  diagonalization checked analytically before trusting it), not a quick
  hack — but it's also a much coarser tool than the ring's exact-FFT
  solver, capped by dense-matrix cost to roughly 30x fewer degrees of
  freedom than would be needed to match the ring's actual lattice
  density (that would need degree l~300+, requiring a fast O(N log N)
  SHT library this sandbox currently can't install — no network route
  to the package index right now).
- One run, one noise seed, one radius. Didn't yet check: a different
  radius (different l*, to see if the mode-selection tracks R the way
  theory predicts), a different noise seed (to confirm the orientation,
  not the degree, is what changes), or pushing resolution higher if/when
  `pyshtools` becomes installable.
- The "93 lobes" grid-counting metric in the code is unreliable and
  should be ignored in favor of the power spectrum — flagged here rather
  than quietly dropped, since the raw number is still saved in the
  result file and could mislead someone skimming it later.

## Files
`modelg_sphere.py` (new solver), `test46_sphere_lockin.py`,
`test46_sphere_lockin_log.txt`, `test46_result.json`,
`test46_sphere_pattern.png`, `test46_power_spectrum.png`.
