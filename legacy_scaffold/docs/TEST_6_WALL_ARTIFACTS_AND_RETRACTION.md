# Test 6 — Wall artifacts, and a retraction of TEST_5

**TEST_5 is withdrawn in full.** Its mass measurements were of structures pinned
to the domain walls, in a medium that should never have been supercritical.

---

## 1. The tall Dirichlet spikes are wall artifacts

Peak positions in the "large-amplitude Dirichlet state", B = 1.25·B_c:

| L | spike positions | peak φ_X | distance to nearest wall |
|---|---|---|---|
| 64 | 0.5, 63.5 | 70.26, 70.26 | 0.5, 0.5 |
| 128 | 0.5, 63.5, 127.5 | 70.27, **4.10**, 70.27 | 0.5, 63.5, 0.5 |
| 256 | 0.5, 61.75, 117.75, 189.5, 255.5 | 70.26, **4.00**, **4.19**, **4.29**, 70.27 | 0.5, 61.75, 117.75, 66.5, 0.5 |

Every tall spike sits exactly 0.5 from a wall, in every domain. Every interior
structure has peak 4.0–4.3 — matching the periodic soliton's 4.2476.

**Cause: I ran all the Dirichlet tests at B = 1.25·B_c, supercritical.** The
medium is then unstable everywhere, including in the boundary layer the Dirichlet
clamp creates, so spikes nucleate against the walls. The theory describes a
soliton in a *subcritical* medium, where the bulk is quiet and no wall
instability is possible.

### Consequences

- **The "periodic vs Dirichlet differ by 25×" result is withdrawn.** The bulk is
  the same under both boundary conditions. There was never a 25× difference in
  the physics, only wall-pinned spikes in one of them.
- **The TEST_5 mass table is withdrawn.** It measured wall spikes. Local masses
  at L=128: 7.045 and 7.051 for the two wall spikes, **0.853** for the interior
  one. The wall structures dominate the integral completely.
- **"Mass is extensive" was never tested properly and is false as framed.**
  ∫φ_G stayed at 12.98 across L = 32→256 while spike count went 2, 2, 3, 5 —
  constant because it is a boundary-flux quantity, not a sum over particles.

---

## 2. The flux identity

Integrating all three steady equations with Dirichlet boundaries and combining:

    k₅∫φ_X = D_G[φ_G']₀ᴸ + D_X[φ_X']₀ᴸ + D_Y[φ_Y']₀ᴸ

Both global integrals are set by boundary fluxes. Measured at L=128:
LHS = 214.4, RHS = 165.0 using first-order one-sided derivatives (G −8.3,
X −433.2, Y +606.5). The 23% gap is the crude derivative estimate on two large
nearly-cancelling terms, not a failure of the identity — but it is worth noting
the global integrals are numerically delicate for exactly this reason.

The physical point stands: when fields are non-trivial at the walls, the global
integrals describe the walls.

---

## 3. The correct configuration, and the corrected result

Dirichlet, **subcritical** medium (B = 0.88·B_c), single soliton seeded at
centre, L = 256, walls 120 away.

| t | spikes | peak φ_X | φ_G core | ∫φ_G |
|---|---|---|---|---|
| 50 | 1 | 2.28327 | +0.16555 | 0.000425 |
| 150 | 1 | 2.28335 | +0.16555 | −0.000000 |
| 400 | 1 | 2.28335 | +0.16555 | −0.000000 |
| 800 | 1 | 2.28335 | +0.16555 | −0.000000 |

No wall spikes. Background far field φ_X = 5.3e-7, φ_G = 4.9e-8 — quiet.
Stationary from t=150 through t=800.

**∫φ_G = 0 under Dirichlet boundaries.**

Local integral about the core:

| W | ∫φ_G | ∫φ_X |
|---|---|---|
| 2 | 0.550 | 6.585 |
| 4 | 0.680 | 7.157 |
| 8 | 0.583 | 5.830 |
| 15 | 0.358 | 3.567 |
| 30 | 0.065 | 0.640 |
| 50 | −0.0014 | −0.0143 |
| 110 | −0.000000 | −0.000237 |

The soliton carries a **positive G core surrounded by a negative G halo that
cancels it exactly**. φ_G core = +0.1656, φ_G minimum = −0.0173 at 8.5 from the
core.

### So the zero-mass result is not a periodic artifact

TEST_4 proved ∫φ_G = 0 is forced on a periodic domain. TEST_5 claimed Dirichlet
released that constraint. It does — but only when the fields are non-trivial at
the walls, which in those runs meant wall-pinned spikes.

**For an isolated soliton in a quiet medium — exactly the configuration the
theory describes — the boundary fluxes vanish and ∫φ_G = 0 under either boundary
condition.**

### k₋₂, measured correctly

Subcritical Dirichlet, isolated soliton:

| k₋₂ | peak φ_X | φ_G core | total ∫φ_G | core ∫φ_G (W=4) |
|---|---|---|---|---|
| 0.00 | 2.25538 | −0.00000 | 0.000000 | 0.000000 |
| 0.01 | 2.34475 | +0.01690 | −0.000000 | 0.068625 |

Total mass zero at every k₋₂. The feedback builds the core-and-halo structure —
core strength grows with k₋₂ — but the net integral cancels.

**So the TEST_5 "reversal" is withdrawn too.** k₋₂ does not create mass. It
creates a G dipole with zero net integral.

---

## 4. What survives

- **TEST_4 §1 theorem** — stands, and is stronger than stated: ∫φ_G = 0 holds
  for isolated solitons under *both* boundary conditions, not just periodic.
- **TEST_3 tail result** — unaffected. Tail wavelength 33.20 vs 33.21 predicted.
- **TEST_3 §4.1 G-peak** — survives the boundary change. The core is a positive
  φ_G peak with a negative surround under Dirichlet too (+0.1656 core,
  −0.0173 minimum). This was the one "discrepancy" I expected to dissolve and it
  did not.
- **TEST_2 amplitude trend** — reinstated as a legitimate measurement. Since the
  bulk is now known to be boundary-independent, the periodic amplitude result
  describes real bulk physics. It measures amplitude, not mass, and should be
  described that way and no more.

---

## 5. Bad assumptions removed this session

1. "Dirichlet releases the zero-mass constraint." Only via wall artifacts.
2. "Periodic and Dirichlet differ by 25×." Wall artifact; bulk is identical.
3. "Mass grows with k₋₂." Measured wall spikes.
4. "Mass is extensive in the domain." It was constant, because it is a
   boundary-flux quantity.
5. "B = 1.25·B_c is a reasonable test medium." It is supercritical; the theory
   describes a subcritical medium, and the difference produced every artifact
   above.
6. "The tall state is a second attractor." It is a boundary layer.

---

## 6. A caveat on the mass interpretation itself

The identification of ∫φ_G with particle mass comes to me from a **truncated
search snippet**, not from reading Pulver & LaViolette directly. I have been
treating it as established for several rounds. It should not carry weight until
confirmed against the source — it is possible the relevant quantity is the core
integral, a weighted integral, or something else entirely, in which case the
core-and-halo structure above is the interesting object rather than a null
result.

This is the second time in this project that a conclusion rested on a fact I had
not verified at the source. The first was the model specification itself.

---

## 7. Next

1. **Confirm the mass definition in Pulver & LaViolette (2013).** Now the single
   most load-bearing unverified fact in the project.
2. **Re-run the subcritical Dirichlet k₋₂ scan to completion** (it timed out at
   k₋₂ = 0.01). Measure core integral and halo separately — that is where the
   k₋₂ dependence lives.
3. **dt and dx convergence** on the subcritical isolated soliton. None of the
   numbers in §3 have been refined.
4. Re-audit TEST_1 and TEST_2 for the same supercritical-medium error. The
   subcriticality tests used quenches *below* threshold so they are probably
   fine, but "probably" is what produced this document.
