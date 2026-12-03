# Test 9 — The pinning band, and the first genuinely stationary soliton

Everything measured in this project before now was either an expanding front or
an artifact. This locates the parameter range where localized states are exactly
stationary, and re-measures φ_G there.

---

## 1. Why front velocity, not amplitude

TEST_8 found that every surviving structure had a small positive amplitude rate
(~1e-5) and was slowly widening. Amplitude is the wrong observable: it plateaus
while the structure keeps growing sideways. The right one is the **span** of the
structure and its late-time rate of change.

    d(span)/dt > 0  pattern invades
    d(span)/dt = 0  PINNED — a genuine stationary localized state
    d(span)/dt < 0  pattern retreats

Setup as validated in TEST_8: seed flat-top half-width 60 (above the ~55–60
critical nucleus), L=512, N=2048, dx=0.25, dt=0.01, k₋₂=0.1, run to t=1500,
velocity fitted on the last 45% of the trajectory.

---

## 2. Result

| frac | front velocity | span | amp | peaks | state |
|---|---|---|---|---|---|
| 0.82 | — | — | — | — | DEAD |
| 0.84 | +3.999e-19 | 4.8 | 1.9584 | 1 | **PINNED** |
| 0.86 | +1.823e-17 | 99.2 | 2.1182 | 2 | **PINNED** |
| 0.88 | +4.709e-03 | 119.0 | 2.2159 | 3 | invades |
| 0.90 | +4.863e-03 | 120.8 | 2.3555 | 3 | invades |
| 0.92 | +5.000e-03 | 122.2 | 2.4894 | 3 | invades |
| 0.94 | +5.275e-03 | 124.0 | 2.6178 | 3 | invades |

**The pinning band is 0.84–0.86 of B_c**, bounded below by collapse (0.82 dead)
and above by front invasion (0.88 onward).

Velocities inside the band are 1e-17 and 1e-19 — zero to machine precision, four
orders of magnitude below the DEAD/invading cases, not merely small. The
transition at the upper edge is sharp: 1.8e-17 at frac=0.86 to 4.7e-03 at 0.88.

### This is homoclinic snaking

The peak counts are the signature: **1 peak at frac=0.84, 2 at 0.86, 3 above**.
A subcritical Turing bifurcation produces a discrete ladder of stable localized
states differing by peak number, each existing over a sub-range inside the
pinning region. That is exactly the structure here.

It also explains, retrospectively, the multi-peak states that kept appearing
throughout this project and were repeatedly mistaken for artifacts or for failed
single solitons. They are legitimate members of the snaking family.

---

## 3. φ_G measured on a pinned soliton

TEST_6 measured the φ_G core-and-halo structure on what is now known to have been
an expanding front. Re-measured at frac=0.84, single pinned peak, t=900:

| k₋₂ | peak φ_X | φ_G core | φ_G min | ∫φ_G core (≤4) | ∫φ_G halo (4–80) | **total** |
|---|---|---|---|---|---|---|
| 0.0 | 2.03285 | +0.000000 | +0.000000 | +0.000000 | +0.000000 | 0.0 |
| 0.1 | 1.95837 | +0.143603 | −0.015880 | **+0.597673** | **−0.597682** | −1.05e-05 |

Profile of the pinned soliton (k₋₂ = 0.1):

| x − x₀ | φ_G | φ_X |
|---|---|---|
| 0 | +0.143603 | +1.958366 |
| 1 | +0.123193 | +1.514117 |
| 2 | +0.075348 | +0.673718 |
| 3 | +0.032978 | +0.155937 |
| 5 | −0.006493 | −0.135895 |
| 8 | −0.015808 | −0.165212 |
| 12 | −0.014548 | −0.145777 |
| 20 | −0.009907 | −0.099049 |
| 30 | −0.004415 | −0.043941 |

**Core and halo cancel to five significant figures.** The zero net ∫φ_G is not an
artifact of measuring an unsteady object — it holds for a genuinely stationary,
pinned soliton.

At k₋₂ = 0, φ_G is identically zero everywhere, as the equations require.

---

## 4. Status of the φ_G findings

| claim | status |
|---|---|
| ∫φ_G = 0 for an isolated soliton | **holds on a pinned state**, confirmed |
| core is a G-peak, not a G-well | **holds** — +0.1436 core, −0.0159 minimum |
| k₋₂ builds the core-and-halo structure | **holds** — core integral 0 → 0.598 as k₋₂ goes 0 → 0.1 |
| k₋₂ reduces soliton amplitude | **holds** — 2.033 → 1.958 here; sixth independent setting |

The G-peak result has now survived periodic boundaries, Dirichlet boundaries, and
a pinned state. It was the one "discrepancy with the theory" I expected to
dissolve and it has not.

---

## 5. What this means for the mass question

A genuinely stationary, pinned, isolated soliton in Model G has **zero net ∫φ_G**,
decomposed into a positive core of +0.598 exactly cancelled by a negative halo of
−0.598.

If subquantum kinetics identifies particle mass with the full integral of φ_G,
these solitons are massless. If it identifies it with the core — or with a
weighted integral, or |φ_G|, or the core before screening — then k₋₂ controls it
directly and the quantity is nonzero and well defined.

**This distinction is now the single most load-bearing unverified fact in the
project**, and it rests on a truncated search snippet rather than the source. The
numerical work has gone as far as it usefully can without resolving it.

---

## 6. Files

- `pinning_scan.py` — the scan, checkpointed and resumable
- `PINNING_SCAN.json` — all 7 runs with full span and amplitude trajectories
- `PINNED_SOLITON_PHI_G.json` — φ_G decomposition on the pinned state

---

## 7. Next

1. **Resolve the mass definition** (Pulver & LaViolette 2013, corresponding
   author matt@blue-science.org). Everything else is now downstream of it.
2. **Map the snaking ladder**: finer frac resolution inside 0.83–0.87 to find
   where each peak-number branch begins and ends. This is a standard, publishable
   characterisation and the system is clearly exhibiting it.
3. **k₋₂ dependence of the pinning band** — the band location was measured only
   at k₋₂ = 0.1. Does the feedback move it? This is the properly-posed version of
   the question TEST_7 asked badly twice.
4. dt/dx refinement on the pinned soliton — the one convergence check still
   outstanding.
