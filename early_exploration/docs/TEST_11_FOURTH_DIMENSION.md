# Test 11 — extending the theorem and operator-artifact check to 4D

**Motivation.** The zero-mass theorem (TEST_10 §3) was derived without reference
to the number of spatial dimensions — it only uses that the Laplacian's
boundary flux vanishes for a localized, decaying solution, which is true in
any dimension. That generality was stated but never tested past d=3 (the
paper's own published cases). This test checks it directly in d=4, and
reruns the delta-operator-artifact comparison there too.

---

## 1. Solver

`radial_nd.py` generalizes `delta2d.py` (previously hardcoded to d=2) to
general dimension d: radial Laplacian (1/r^(d-1)) d/dr(r^(d-1) dphi/dr),
volume element dV = S_{d-1} r^(d-1) dr with S_{d-1} = 2π^(d/2)/Γ(d/2) the
surface area of the unit (d−1)-sphere. Same explicit FD, conservative
(flux-form) discretization, same three operator modes (`const`,
`delta_lap`, `div_delta_grad`), same paper parameters (a=14, b=29, g=0.1,
dy=12), fields as deviations from the homogeneous steady state.

**Validation before trusting d=4:**
- At d=2, reproduces `delta2d.py`'s published numbers exactly (core X
  −13.564/−13.753/−12.937, full ∫φG +2.5e-12/−0.4919/+4.7e-11 for
  const/delta_lap/div_delta_grad) — same code path, same answer.
- At d=3, converges cleanly to a stationary particle with full ∫φG → 0,
  confirming the theorem's machinery at d=3 (no published exact table was
  used here, only a generic seed, since this was a solver check, not a
  benchmark).

---

## 2. Finding a 4D particle

d=4 raises two numerical floors that aren't present at d=2/3, both expected:

1. **Smaller dt.** The (d−1)/r curvature term is stiffer near r=0 in higher
   d. dt=2e-4 (fine at d=2/3) diverges at d=4; dt=5e-5 is stable.
2. **Higher critical nucleus.** The seed that nucleates a particle at d=2/3
   simply decays to the flat background at d=4 — diffusion disperses a
   localized bump faster with more solid angle around it. This is the same
   trap recorded in CLIFF_NOTES (#2: check the seed against the nucleus
   before concluding anything) applied to a new dimension. A seed-amplitude
   scan found the 4D nucleus between 1.5–2× the d=2/3-scale seed; the
   `const`-operator run below used 2×, confirmed converged over t=0→100 with
   the full integral falling 2.5e-2 → 1.7e-7.

**Base (unbroadened) 4D particle**, converged, t=100:
core X=−14.908, core Y=+1.840, core G=−0.5076, core radius 2.30,
core ∫G=−17.096, **full ∫φG = −6.1e-8** (zero, to the precision this run
resolves).

---

## 3. The operator comparison, matched seed

The 2D delta-operator test used the paper's own 2Dδ seed, which happened to
be strong enough for both broadened operators to survive. In 4D the
unbroadened nucleus (above) was not strong enough for either broadened
operator — both decayed to zero at that seed. Raising the seed to 8× found
a strength where all three operators sustain a genuine particle, letting
them be compared on equal footing. All three runs plateau exactly flat from
t=100 to t=150 (shown to confirm stationarity, not just a snapshot):

| operator | core X | core radius | core ∫G | **full ∫φG** |
|---|---|---|---|---|
| const (no broadening) | −14.908 | 2.30 | −17.10 | **+2.5e-8** |
| div_delta_grad (conservative) | −14.769 | 2.50 | −23.63 | **+2.1e-8** |
| delta_lap (paper's, non-conservative) | −14.870 | 2.70 | −32.93 | **−6.70** |

Three points:

1. **The theorem holds exactly in 4D**, both with and without conservative
   broadening. Both conserving operators drive the full integral to ~2e-8
   against core values of order 10–30 — five to six orders of magnitude
   smaller than the structure itself, same pattern as every lower dimension
   tested.
2. **Conservative broadening still broadens the core just like the
   non-conservative version does** (radius 2.30→2.50, core ∫G
   −17.1→−23.6) while keeping the integral at zero — the same decoupling
   found in 1D, 2D and now 4D: core broadening and mass are independent
   under a conserving operator.
3. **The non-conservative operator's mass violation is an order of
   magnitude larger in 4D than in 2D** (−6.70 vs the paper's/TEST_10's
   −0.48–0.49). This is consistent with it being a genuine artifact rather
   than a physical effect: an artifact's size depends on the geometry
   through which the operator fails to conserve G (more solid angle at
   higher d → the local creation/destruction term `−∇δ·∇φ` integrates to a
   larger nonzero residual), which is exactly the kind of dimension
   dependence a real conserved quantity would never show.

---

## 4. What this does and doesn't establish

**Established:** the zero-mass theorem's claimed dimension-independence is
not just an unused clause in the derivation — it was checked and holds
exactly at d=4, on a solver independently validated against d=2 and d=3.
The operator-artifact finding (TEST_10 §4) also generalizes: the paper's
broadening fix fails to conserve G at d=4 too, and more severely than at
d=2.

**Not established:** there is no published d=4 particle to benchmark
against (the paper only goes to d=3, and 4D has no obvious physical
referent in this theory, so this is a mathematical stress-test of the
theorem, not a physics claim about a real 4D soliton). The seed amplitudes
used are self-consistent but arbitrary — chosen to nucleate a particle, not
read off any table.

---

## 5. Files

- `radial_nd.py` — general-dimension radial solver, parameterized by `d`
  (validated against `delta2d.py` at d=2, used here at d=2/3/4)

---

## 6. Next

Same as TEST_10 §7, items 1–2 (write-up, email to authors) are unaffected;
this adds one more data point for the write-up: the theorem's
dimension-independence is now a checked fact, not just an algebraic claim.
If pursued further: d=5 or higher would cost comparatively little extra
code (scan to find the new nucleus at the new dt limit) and would turn
"checked at 2, 3, 4" into "checked at four dimensions and clearly
dimension-independent by induction," which is a stronger claim to make to
the authors than any single additional point.
