# Test 13 — does a closed ring quantize the number of solitons?

**Motivation.** A closed loop (your mica-ring idea) is topologically exactly
what a periodic boundary condition means — every soliton run in this
project with `bc='periodic'` has technically been on a ring the whole time,
just one whose circumference was always made huge and irrelevant. This test
shrinks the ring down to the soliton's own interaction scale and asks: does
closing the loop force a specific number of solitons, evenly spaced, the
way a particle in a box or a standing wave on a string gets forced into
discrete modes?

**Setup.** Same parameter corner as TEST_12 (A=0.5, k₋₂=0.1, D_Y=50,
frac=0.85·B_c, periodic), reusing TEST_12's isolated single-soliton
template and its measured equilibrium spacing (62.5). Rings built by
placing copies of that template at specified arc positions (not necessarily
even), with full wraparound overlap handled correctly where it occurs.

---

## 1. Commensurate rings: a stable lattice at n solitons

Rings sized to exactly n times the native spacing, seeded evenly:

| n | C | result (t ≤ 400) |
|---|---|---|
| 1 | 62.5 | stable, amp 2.007, flat for 400 time units |
| 2 | 125.0 | stable, both at 2.007, arcs locked at 62.5/62.5 |
| 3 | 187.5 | stable, all three at 2.007, arcs locked at 62.5/62.5/62.5 |

All three amplitudes converge to the *same* value, 2.007 — very slightly
below the open-line single-soliton value (2.02) — because every soliton on
these rings has its tail wrapped around to touch its neighbor on both
sides, identically, regardless of n. This is a real "lattice" in the normal
solid-state sense: a repeating unit cell, and the n=1,2,3 cases are the same
physics at different overall sizes, not three different phenomena.

## 2. The lattice is a genuine attractor, not just a fixed point

The real test of "quantization" is whether a *mismatched* arrangement gets
pulled back into line. Two solitons on the n=2 ring (C=125, native spacing
62.5 each), seeded deliberately uneven (45 / 80):

| t | arc 1 | arc 2 |
|---|---|---|
| 25 | 79.25 | 45.75 |
| 100 | 77.75 | 47.25 |
| 250 | 75.00 | 50.00 |
| 400 | 73.00 | 52.00 |

Monotonic, steady convergence toward 62.5/62.5, slowing as it approaches
(consistent with ordinary exponential relaxation toward a stable
equilibrium). This is the same restoring force found in TEST_12, now shown
to operate on *both* sides of a closed loop at once, not just one isolated
pair sitting in an otherwise-empty, effectively-infinite domain.

## 3. Push it past the edges: squeeze and stretch

**Stretch (75/75, both arcs well past where TEST_12 found any detectable
force on the open line):** completely static. Amplitude locked at 2.040,
arcs locked at 75.00/75.00, no drift over 300 time units. The ring doesn't
pull a loose arrangement back to 62.5 — once you're out past the
interaction range, the loop has no memory of the "native" spacing and will
just sit wherever it's put.

**Squeeze (50/50, both arcs tighter than the open-line merge boundary of
~45–50):** did *not* simply merge into one soliton the way the open-line
d₀=40 case did. Instead:

| t | amp (both, symmetric) |
|---|---|
| 25 | 1.868 |
| 100 | 1.664 |
| 150 | 2.086 |
| 175 | 2.381 |
| 200 | 0.889 |
| 225 | **decayed to flat background** |

A damped-looking dip, a sharp overshoot, then total collapse — **both
solitons annihilated**, not merged into a survivor. This is a new failure
mode TEST_12 didn't see, and the likely reason is the forced symmetry: on
the open line, one soliton can "win" and absorb the other without anything
else constraining it. On the ring with exactly two evenly-spaced solitons,
each one is squeezed identically and simultaneously from both sides at
once (the ring's only two arcs are forced equal by the n=2 symmetry) — there
is no asymmetric escape route, and apparently that symmetric squeeze drives
the configuration somewhere more violent than a controlled merger.

---

## 4. Reading

This is a genuine, if modest, quantization effect — not a numerological
coincidence. A closed loop:

- supports a discrete, evenly-spaced lattice at the natural spacing for any
  n tried (1, 2, 3)
- actively restores that spacing from a nearby mismatch (true attractor,
  not just a fixed point)
- is indifferent to spacing once you're far enough into the no-force
  regime already identified in TEST_12 — it doesn't "snap" everything to
  62.5, only pulls back configurations that start inside the interaction
  range
- can fail catastrophically (total annihilation, not graceful merging) if
  forced into too tight a symmetric squeeze

None of this requires anything beyond the reaction-diffusion equations
already being tested throughout this project — it's a direct, mechanical
consequence of the equilibrium-spacing result from TEST_12 plus the closed
topology. It's also exactly the kind of "quantized bound-state ladder"
behavior homoclinic-snaking systems are already known for in the
literature (the open literature-check item from the very first cliff
notes) — worth checking against that literature before treating "rings
quantize solitons" as novel to Model G specifically.

**On the motivating question:** this says nothing about whether a real
physical mica loop would do anything like this — that still requires an
actual physical mechanism mapping real material properties onto G, X, and
Y, which nobody has supplied. What it does establish is that *if* some
physical system were governed by equations like these, a ring geometry
would impose genuine, checkable structure on it: a discrete mode count, a
restoring force, and a real failure mode under compression. That's a
cleaner, more honest version of "what would the loop do" than anything
answerable before this test.

---

## 5. Files

- `ring_quantization.py` — builds rings from the TEST_12 template at
  arbitrary arc positions, tracks peak count/spacing/amplitude over time

---

## 6. Next

- Map the merge-vs-annihilate boundary more finely (is 50/50 right at a
  knife-edge, or is there a range that annihilates rather than merges?)
- Try n=3 or more with one soliton perturbed off-lattice, to see whether
  larger lattices redistribute the disturbance differently than the n=2
  case did
- The literature check (Brusselator/homoclinic-snaking ring quantization)
  is now overdue — this is the second result in a row (TEST_12 and this
  one) that would benefit most from knowing what's already published
  before going further on pure simulation.
