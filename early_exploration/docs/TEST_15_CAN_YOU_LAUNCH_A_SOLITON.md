# Test 15 — can a soliton be "shot," or does it just sit there?

**Motivating question:** a "gun" that fires solitons down a line. Before
anything about symmetry or forming new matter (the "atoms from the ether"
part isn't testable — nothing in Model G creates mass from nothing; every
test in this project conserves exactly what the reaction rates and boundary
conditions put in, and the zero-mass theorem specifically relies on nothing
being created or destroyed), there's a real, prior question: can one of
these solitons be launched at all?

**Method.** Take the validated single-soliton profile, "kick" it with the
standard way of trying to set a localized structure moving: add
ε·(du/dx) to each field, for a range of ε. This perturbation is the
translation mode's conjugate direction — it's exactly the kick that gets a
soliton moving in systems that support traveling solitons (e.g. KdV,
nonlinear Schrödinger). If this system has anything resembling inertia,
this is where it would show up.

---

## Result: it doesn't move, at any kick strength tried

| ε | peak position after 200 time units | settled amplitude |
|---|---|---|
| 0.3 | 767.75 (started at 768.0 — essentially unmoved) | 2.042 |
| 1.0 | 767.25 | 2.042 |
| 3.0 | 766.75 | 2.040 |

Across a 10× range of kick strength, the position shift is at most one
grid spacing (0.25 units) out of a domain thousands of units wide — within
rounding error, not travel. What changes instead is the amplitude: a
harder kick is absorbed as extra core amplitude, which then relaxes back
down to very nearly the same final value (~2.04) regardless of how hard it
was hit, and the structure just sits there afterward.

---

## Why, and what it means for "a gun"

Model G's solitons are solutions of a **dissipative, overdamped** system —
there's no second time derivative anywhere in the equations, no momentum
to conserve. A conservative wave equation (water waves, KdV) has solitons
that coast once set moving, because there's a real inertial degree of
freedom. This system has none. Kicking it is like pushing on a ball sitting
in thick honey, not hitting a billiard ball: the energy just dissipates
into local adjustment, not sustained travel.

**This directly answers the "gun" idea as originally framed: you cannot
launch one of these by giving it a one-time push, at any strength.** The
only way anything has ever moved in this entire project is the slow front
creep found in TEST_9, just outside the pinning band — and that motion
comes from a *standing* imbalance in the underlying parameters (the medium
itself is slightly supercritical or subcritical there), sustained the whole
time, not from an initial kick. If you wanted directed soliton motion, the
honest version of that request is "bias a parameter so this exact region
of the medium continuously favors growth in one direction" — a ratchet,
not a gun. That's a different, answerable question, but a different one
than "fire it."

---

## Files

- `launch_test.py` — applies the derivative kick at a given strength,
  tracks peak position/amplitude over time

---

## Honest status

A clean negative result: these solitons have no inertia, and nothing
about "shooting" them is possible in this framework regardless of force.
Whatever the original mental image was (a line of solitons fired down a
barrel), the mechanics of Model G don't support it — and this took one
short, cheap test to establish rather than being an assumption.
