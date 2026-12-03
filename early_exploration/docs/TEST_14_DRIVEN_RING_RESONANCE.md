# Test 14 — driving the ring with an external "gravity-like" field

**Motivating question:** what happens if you apply a varying gravity field
to the loop and look for oscillations?

**Honest framing first.** Model G has no input slot for an external
gravity field — φG is the *output* subquantum kinetics identifies with
gravity, not something you dial in from outside. There's no established
physical mechanism connecting this to anything mica, or any real material,
would actually do. But there is a legitimate, theory-consistent way to ask
the math question: since φG already plays the role of the gravity
potential in this framework, add an external oscillating term directly to
the G equation — representing some ambient field acting on the loop — and
see how the already-quantized soliton lattice (TEST_13) responds. That's
what this test does. It's a question about the equations, not a claim
about mica.

**Setup.** The stable n=2 lattice from TEST_13 (C=125, two solitons 62.5
apart, same parameter corner throughout this project). After letting it
settle, add a uniform, time-oscillating forcing term to the G field each
step: `pG += dt · A_ext · cos(ω·t)`. This is a linear addition layered onto
the existing validated solver, not a change to Model G's own reaction
terms.

---

## 1. The lattice has a natural oscillation frequency

A single small kick to pG (just +0.02 everywhere, no continuous driving)
produces a genuine damped oscillation in the soliton core, not a
monotonic return to equilibrium:

| t | core X |
|---|---|
| 2 | 2.034 |
| 6 | 1.959 |
| 12 | 2.036 |
| 18 | 1.989 |
| 24 | 2.016 |
| 80 | 2.007 (settled) |

A clean ringdown, period roughly 11 time units (ω ≈ 0.57), decaying back
to the undisturbed lattice value. This is the lattice's own natural
"breathing" mode — exactly the kind of thing you'd expect from a stable
equilibrium in a dissipative nonlinear system, and it gives a real target
frequency to drive against.

## 2. Driving it: a textbook resonance curve

Continuous forcing (A_ext=0.02) at a range of frequencies, steady-state
oscillation amplitude measured after the initial transient:

| ω | response amplitude |
|---|---|
| 0.20 | 0.100 |
| 0.40 | 0.204 |
| 0.50 | 0.340 |
| **0.55** | **0.461** |
| 0.60 | 0.422 |
| 0.70 | 0.218 |
| 1.00 | 0.053 |
| 1.50 | 0.016 |

A clean resonance peak at ω≈0.55 — matching the free-ringdown frequency
measured independently in part 1. This is a genuine driven-oscillator
resonance, built entirely from Model G's own validated equations plus one
linear external term. It isn't a new physical claim; it's what any stable
nonlinear equilibrium does when periodically forced near its natural
frequency, and it's satisfying that the two independent measurements (free
ringdown, driven sweep) agree.

## 3. Push the resonant drive harder: a sharp breaking point

At resonance (ω=0.55), increasing the forcing strength:

| A_ext | response amplitude | mean X | state |
|---|---|---|---|
| 0.02 | 0.461 | 1.964 | alive, both solitons oscillating in place |
| 0.025–0.042 | 0.69 → 0.99 (growing) | 1.91 → 1.73 (sagging) | alive, increasingly distorted |
| **0.042** | 0.993 | 1.726 | **alive** |
| **0.045** | 0.120 | −0.0003 | **collapsed — mean X ≈ 0, both solitons gone** |
| 0.048 | 0.127 | −0.0004 | collapsed |

A sharp threshold between 0.042 and 0.045: below it, the lattice survives
(distorted, oscillating harder, its average amplitude sagging as the drive
grows, but still two real solitons); above it, both disappear entirely
within the run. This is the same qualitative failure mode found in TEST_13
part 3 — not a graceful merge, but a full collapse to the flat background
— reached by a completely different route (resonant forcing instead of
static compression). That it's the same failure mode from two unrelated
directions is a reasonable (not proven) sign that "total collapse" is a
generic way this particular lattice fails, rather than a coincidence of
one specific setup.

---

## 4. What this does and doesn't say

**Established:** the quantized ring lattice from TEST_13 is a genuine
damped oscillator with its own resonant frequency, responds to periodic
forcing the way any such system should, and has a sharp amplitude
threshold above which forcing destroys it rather than just disturbing it.
All of this is a direct, checkable consequence of the validated solver —
nothing here required inventing new physics.

**Not established, and this test doesn't move the needle on it:** whether
any of this maps onto a real gravity field, a real material, or anything
that would happen if someone actually built a loop of mica and exposed it
to a varying field. The forcing term added here was chosen because it's
the theory-consistent way to ask the question *within Model G's own
variables* — it is not a statement that real gravity couples into real
matter this way, and nothing in this result should be read as evidence for
the mica-loop idea specifically. It answers "what would equations like
this do," which is one necessary ingredient of a real physical claim, not
the whole of one.

---

## 5. Files

- `driven_ring.py` — adds the oscillating forcing to the G field on the
  TEST_13 n=2 lattice, reports steady-state response amplitude

---

## 6. Next

- Map the resonance curve's width (how sharp is the peak — a high-Q system
  rings a long time after being disturbed, a low-Q one dies out fast; the
  ratio of the two numbers found here, period 11 and the forcing-strength
  breaking threshold, could be used to estimate this properly)
- Check whether n=1 and n=3 lattices share the same resonant frequency or
  scale with n (a real normal-mode analysis, rather than reading one peak
  off a coarse scan)
- The literature-check item is now three tests overdue (TEST_12, 13, 14) —
  driven dissipative solitons and their resonances are very likely already
  studied in the reaction-diffusion/nonlinear-dynamics literature under
  their own name, independent of Model G.
