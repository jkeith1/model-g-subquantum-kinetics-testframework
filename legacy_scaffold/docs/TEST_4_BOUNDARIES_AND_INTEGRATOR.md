# Test 4 — Boundary conditions, the mass integral, and a stiff integrator

---

## 1. A theorem: periodic boundaries force zero mass

Integrate the three steady-state equations over a periodic domain. Every
Laplacian term integrates to zero, leaving (with k₂=k₄=1, k₋₁=0):

- **Y:**  0 = k₃B∫φ_X − ∫(X²Y − X₀²Y₀)  ⟹  ∫(X²Y − X₀²Y₀) = k₃B∫φ_X
- **X:**  substituting the above  ⟹  ∫φ_G = (k₋₂ + k₅)∫φ_X
- **G:**  directly  ⟹  ∫φ_G = k₋₂∫φ_X

Two expressions for ∫φ_G. Subtracting gives k₅∫φ_X = 0, hence

> **On a periodic domain, every stationary solution of Model G has
> ∫φ_X = 0 and ∫φ_G = 0 exactly.**

Numerical confirmation — ∫φ_G for a converged soliton (peak φ_X = 2.269,
structure intact throughout):

| t | ∫φ_G | ∫φ_X |
|---|---|---|
| 500 | −3.635e-05 | −2.305e-03 |
| 1500 | −2.816e-05 | −2.329e-03 |
| 3000 | −1.097e-05 | −2.192e-03 |
| 5000 | −4.304e-06 | −2.139e-03 |
| 8000 | −1.328e-06 | −2.116e-03 |

∫φ_G falls by roughly an order of magnitude per interval, as the theorem
requires. ∫φ_X drifts far more slowly (9% over 6500 time units) and has not
demonstrably converged; it is consistent with → 0 but is not evidence for it.
The mean of φ_X is evidently a very slow mode.

### Why this matters

Subquantum kinetics interprets the full integral of φ_G as a particle's mass.
On a periodic domain that integral is **identically zero for any stationary
solution** — a property of the boundary condition, not of the physics.

So every soliton result produced in this project so far sits in a setting where
the quantity of physical interest is forced to vanish. This is very likely why
Pulver & LaViolette specify distant steady-state boundaries: with Dirichlet,
∫∇²φ becomes a boundary flux rather than zero, the cancellation breaks, and a
nonzero mass becomes possible.

**Periodic boundaries cannot test the mass interpretation at all.** That
reframes §4.5 of the earlier status document from "a possible problem with Model
G" into "a demonstration that the wrong setting was being used."

---

## 2. A stiff-capable integrator

`modelg_rosenbrock.py`. Diffusion stays exact in transform space (FFT for
periodic, DST-I for Dirichlet). The reaction step becomes ROS2 — two-stage,
second-order, L-stable Rosenbrock with γ = 1 + 1/√2. Both stages reuse one
matrix; the 3×3 solve is applied analytically and vectorised across grid points,
so there is no per-point `linalg.solve`.

### Validation

| check | result |
|---|---|
| `inv3_apply` residual on random stacked systems | 1.1e-15 |
| reaction-only vs Heun, dt=0.01 / 0.001 | 5.3e-5 / 5.4e-7 (2nd order) |
| full PDE vs Heun, periodic, t=400 | agree to 0.8% |
| linear growth rate, periodic, dt=0.1 | ratio 0.99977 |
| linear growth rate, Dirichlet, dt=0.1 | ratio 1.00087 |
| periodic soliton, dt → 0.01 | 2.2346, approaching the Heun value 2.2679 |

### What it bought, and what it did not

**Bought: stability.** On the Dirichlet problem Heun diverged for dt ≥ 2.5e-3.
ROS2 runs at every dt tested without blow-up.

**Did not buy: accuracy at large dt.** Being L-stable, ROS2 strongly damps fast
modes, so at large dt it *under*-reports the amplitude and looks converged when
it is not. Accurate Dirichlet results still require small dt.

This is worth stating plainly because it was the motivation for building it. The
tool is still necessary — without it the runs blow up — but it is not
sufficient.

---

## 3. Dirichlet spikes: space converged, time not

L=64, B=1.25·B_c, t=150.

**Grid refinement at dt=0.002 — converged:**

| dx | amplitude | min Y | FWHM | points per FWHM |
|---|---|---|---|---|
| 0.5000 | 64.155 | 0.0542 | 3.000 | 6 |
| 0.2500 | 70.529 | 0.0451 | 2.500 | 10 |
| 0.1250 | 71.174 | 0.0446 | 2.500 | 20 |
| 0.0625 | 71.121 | 0.0447 | 2.625 | 42 |

**Time-step refinement at dx=0.0625 — not converged:**

| dt | amplitude | min Y | FWHM |
|---|---|---|---|
| 0.0040 | 59.454 | 0.0613 | 3.125 |
| 0.0020 | 71.121 | 0.0447 | 2.625 |
| 0.0010 | 81.623 | 0.0346 | 2.375 |

Amplitude still climbing as dt halves. The independently coded explicit
finite-difference solver converged to 102.60008 at dt=1e-4 and 5e-5 (identical
to eight digits), consistent with this trend continuing.

So the Dirichlet dynamics genuinely requires dt ~1e-4. The stiffness is real,
not an artifact.

Note also that min Y falls as the spike sharpens (0.061 → 0.035). Y is being
depleted toward zero at the core. If it reaches zero the system becomes
singular, and that is worth watching.

---

## 4. A retraction

The earlier status document explained the Dirichlet/periodic difference as the
boundary acting as an infinite Y reservoir, continuously feeding the spikes.

**That is wrong.** At fixed dx=0.25 and dt=0.01:

| L | N | amplitude | min Y | spikes |
|---|---|---|---|---|
| 128 | 511 | 43.2176 | 0.10690 | 3 |
| 256 | 1023 | 43.2172 | 0.10694 | 6 |
| 512 | 2047 | 43.2147 | 0.10709 | 11 |
| 1024 | 4095 | 43.2229 | 0.10673 | 21 |

Amplitude identical to five digits across an eightfold range of domain size,
with spike count scaling proportionally at fixed spacing ~45. The boundary is
not driving the amplitude; the spikes are set locally.

The periodic/Dirichlet difference therefore remains **unexplained**. It is not a
boundary-feeding effect and it is not a domain-size effect.

---

## 5. A test error worth recording

The first Rosenbrock soliton runs all collapsed, which looked like a solver bug.
It was a bug in my test: I seeded the target state with the donor's deviation
`ms.pY`, but donor and target sit at different B, hence different Y₀ (2.88 vs
2.03). The mismatch drove Y strongly negative in the core. The working Heun
recipe subtracted the donor's *mean* instead. Matching the recipe fixed it.

Lesson, consistent with the rest of this project: when a new implementation
disagrees with a validated one, test the implementations against each other on
identical input before concluding anything about either. The unit test
(`inv3_apply` residual 1e-15) and the reaction-only comparison located the fault
in minutes; staring at the collapsed soliton would not have.

---

## 6. Status and next

**Resolved this session:**
- ∫φ_G = 0 is forced by periodic boundaries — proved and numerically confirmed
- a stiff-capable integrator exists and is validated
- Dirichlet spikes are spatially resolved and domain-independent
- the boundary-reservoir explanation is retracted

**Open:**
1. **Why do periodic and Dirichlet differ so much** (amp ~4 vs ~100)? No current
   explanation survives.
2. **Dirichlet at dt ~1e-4**, long enough to reach a steady state, then measure
   ∫φ_G — the first setting in which the mass question is askable at all.
3. **Does min Y reach zero?** If so the Dirichlet solutions may be singular at
   these parameters, which would be a substantive result.
4. **Re-run the k₋₂ test under Dirichlet.** The headline finding is still
   established only under periodic boundaries.
5. Pulver & LaViolette (2013) — still the single highest-value item, and still
   requires institutional access or an email to matt@blue-science.org.

Item 2 is now affordable: ROS2 at dt=1e-3 on dx=0.125 runs in seconds, and a
dt=1e-4 production run is minutes rather than hours.
