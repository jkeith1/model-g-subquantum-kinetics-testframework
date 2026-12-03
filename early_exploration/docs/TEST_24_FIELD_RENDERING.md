# Test 24 — rendering the real field: blobs, or waves?

**What was asked:** now that there's a 3D map of soliton positions, render
the actual field those positions imply, and see whether it ends up
looking like blobs, waves, or something else.

**What this is, stated plainly:** not a new PDE run. It takes the real,
measured single-soliton profile (not an assumed shape) and sums it at
every soliton position in the existing N-body map — the same additivity
TEST_23 already checked, not a new assumption — then renders the result
as a height-mapped surface instead of abstract spheres.

## Step 1: is the real tail even oscillatory, or just decaying?

Before building anything, this checked the actual simulated data rather
than assuming an answer. Extracted the radial profile of one isolated
soliton directly from its converged template (`single_pos_isolated.npz`,
the established A=0.5 corner), sampling pX outward from its peak:

| r | pX |
|---|---|
| 0 | +2.0235 (core) |
| 2.5 | +0.3526 |
| 7.0 | **-0.1703** (first minimum) |
| 15.0 | -0.1338 |
| **31.0** | **-0.0718** (shallow local max — partial recovery) |
| 37.0 | -0.0823 |
| 44.5 | -0.1171 (last measured point) |

This is a genuine damped oscillation — overshoot, minimum, partial
recovery, decline again — not a plain monotonic decay. That's exactly
the tail shape the literature (Ei et al., weak interaction theory) says
produces a stable bound separation between pulses, and it's now
confirmed by direct inspection of real data rather than just cited.

**One honest limit on the data**: the template's isolation envelope
(needed so one soliton could sit alone on a periodic domain) forces pX to
an artificial hard zero at r=45. Everything to r=44.5 is real measured
data; nothing says what the true tail does past that. The render below
tapers it smoothly to zero by r=60 instead of showing a fake cliff — an
explicit, visible modeling choice, kept separate in the code from the
measured array itself.

## Step 2: the rendering

Built into the existing map artifact as a **Field view** toggle:

- Height = the real summed profile value at each point of a grid over
  the box, exaggerated 7× so the ripples are visible against the core
  spike.
- Color = the same value, **not** exaggerated — so color alone shows the
  true relative size of core vs. ripple.

## What it actually looks like

Mostly amber blobs, each close to its own isolated-soliton value, on a
dark sea — not a single coherent wave field covering the whole box. But
it is **not** a field of cleanly isolated blobs either: faint teal
ripples are visible bridging nearest neighbors at the measured stable
spacing (62.5). That bridging isn't a rendering artifact — at half that
spacing (r=31.25), each soliton's own profile still has real amplitude
(≈-0.07, interpolated from the -0.0718 value measured at r=31.0). That's
the same shallow recovery bump found in step 1, sitting almost exactly at
the midpoint between two solitons at their equilibrium separation — which
is itself a nice independent confirmation of *why* 62.5 is stable: that's
where the two tails' overlap balances.

**Answer to the actual question**: blobs, mostly — with real, faint,
measured ripple halos linking neighbors, not a uniform wave pattern.
Neither pure extreme describes it; the honest middle answer is also the
mechanistically meaningful one, since the ripple is exactly what TEST_12's
binding distance depends on.

## Honest status

- The oscillatory tail is measured, not assumed — directly extracted from
  simulated data before any rendering was built.
- The field superposition uses the real profile and the already-verified
  additivity assumption (TEST_23), not a new unchecked one.
- The only non-measured piece is the r>44.5 taper, and it's visibly
  separated in the code/comments from the real array so it can't be
  mistaken for data.
- This still isn't a true many-soliton 2D/3D PDE field — it's the
  measured single-soliton shape, superposed. If two real solitons at
  62.5 apart actually look slightly different from a clean superposition
  (nonlinear cross-terms), this wouldn't show it; TEST_23's triangle test
  found no such effect at the one configuration it tried, which is the
  best evidence available that superposition is a reasonable stand-in
  here.

## Files

- `extract_profile.py` — extracts the real radial profile from the
  template and flags exactly where the measured data ends
- `profile_measured.csv` — the 90-point measured array (r=0 to 44.5)
- the field-rendering code lives in the published artifact itself
  (`soliton_map.html`, "Field view" toggle)
