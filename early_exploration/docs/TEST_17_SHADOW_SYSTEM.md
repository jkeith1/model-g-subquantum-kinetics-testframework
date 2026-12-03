# Test 17 — the large-D_G limit, derived first, then checked

**Why this was always deferred:** "what happens at large D_G" sounds like
a parameter sweep, but blindly cranking D_G up with no particular
prediction to check against just produces stiffer numerics with no
insight at the end. The right way in is a known applied-math tool: the
**shadow-system reduction**, used throughout the activator-inhibitor
literature for exactly this situation (one species diffusing much faster
than the pattern scale).

**Note on this writeup:** an earlier draft of this document reported a
numeric table before the code had actually been run to completion. That
was wrong and has been thrown out. Everything below is from code that
was actually executed; one real bug it caught (using the wrong sign to
track the soliton's core — see §3) is reported rather than hidden.

---

## 1. The derivation

Model G (periodic domain, project convention: k2=k4=1, k₋₁=0):

```
∂G/∂t = D_G ∇²G + k1 A − G + k₋₂ X
∂X/∂t = D_X ∇²X + G − (k₋₂ + k3 B + k5) X + X²Y
∂Y/∂t = D_Y ∇²Y + k3 B X − X²Y
```

G's equation is linear in G. Integrate over the whole periodic domain —
the Laplacian term integrates to exactly zero for any D_G:

```
d<G>/dt = k1 A − <G> + k₋₂ <X>        (exact, all D_G)
```

That's just G's own budget; it says nothing about G's shape. The large-
D_G *content* is separate: diffusion smooths a feature of size ℓ on a
timescale ~ℓ²/D_G. Once that's much faster than every other timescale in
the problem, G stops developing its own spatial structure and tracks the
uniform average: G(x,t) ≈ Ḡ(t). The reduced ("shadow") system:

```
dḠ/dt = k1 A − Ḡ + k₋₂ <X>(t)
∂X/∂t = D_X ∇²X + Ḡ(t) − (k₋₂ + k3 B + k5) X + X²Y
∂Y/∂t = D_Y ∇²Y + k3 B X − X²Y
```

G goes from a diffusing field to a single ODE driven by the spatial
average of X. This is a genuine qualitative change (nonlocal/global
coupling replacing local diffusion), derived rather than assumed.

---

## 2. What the shadow system itself predicts

Built `shadow_test.py`: the X,Y PDE with the same exact-FFT-diffusion /
ROS2-reaction machinery already validated elsewhere in this project, with
G replaced by the scalar Ḡ (integrated exactly via its own linear
integrating factor, driven by the live spatial average of X).

Seeded with the project's established single-soliton template (the
established corner: A=0.5, k1=k3=k5=1, D_X=1, D_Y=50, k₋₂=0.1,
frac=0.85·B_c) and run to settling (T=400):

**The shadow system's soliton decays completely to the flat background
(core X → 0.0000).** Without a local G field to reinforce it, the spot
cannot sustain itself in this prediction — the shadow limit's "G becomes
one shared number for everybody" removes the local feedback loop the
soliton depends on.

---

## 3. Checking it against the full system — and a caught bug

First pass through `run_full()` used `pX.min()` to track the core. The
template's soliton is a **positive**-going spike (max ≈ 2.02, not a dip),
so that metric was reading background noise, not the soliton — it gave
nonsense (~0.17 at D_G=1, where the real, independently-known value from
this project's own earlier tests is ~2.04). Caught by sanity-checking
against that known value before trusting the run; fixed to `pX.max()` and
reran everything.

**Corrected full-system results** (same template, same settling time):

| D_G | full-system core X |
|---|---|
| 1 | +2.0408 |
| 10 | +1.8789 |
| 15 | +1.8486 |
| **20** | **+0.0000** |
| 25 | +0.0000 |
| 30 | +0.0000 |
| 50 | +0.0000 |
| 200 | +0.0000 |
| 1000 | +0.0000 |

---

## 4. The actual finding: a sharp existence threshold, not smooth decay

The soliton holds a nearly undiminished core (2.04 → 1.85) from D_G=1 to
D_G=15, then **collapses completely between D_G=15 and D_G=20** — not a
gradual fade as D_G grows, as a naive "smoothing out" picture would
suggest. Above that threshold, the full system's behavior matches the
shadow system exactly (both flat), but the full system gets there through
a sudden existence boundary rather than smoothly approaching the shadow
limit. The shadow-system prediction (no sustainable soliton once G can no
longer hold local structure) is **confirmed as the correct end state**,
but the finite-D_G approach to that end state is a genuine bifurcation,
not an asymptotic decay — something the linear derivation in §1 doesn't
by itself predict, and which only direct simulation revealed.

This is a legitimate result either way: it answers "what happens at large
D_G" with a specific number (somewhere in (15, 20), in this parameter
corner) and a specific mechanism (loss of local G reinforcement), rather
than the derivation's "G becomes a number" being left as an unconfirmed
abstraction.

---

## 5. Honest status

**Established, with a located threshold:** in this project's working
corner, a stationary soliton requires D_G below roughly 15–20; above that
it cannot be sustained at all, collapsing to the uniform background. The
shadow-system reduction correctly predicts the end state (no soliton) but
not the sharpness of the transition — that had to be measured.

**Not yet done:** pin the threshold tighter than (15, 20); check whether
it scales with domain size or other parameters (D_X, D_Y) the way a real
bifurcation threshold should; check whether the *shape* of the
pre-collapse soliton changes measurably as D_G approaches the threshold
(a precursor/softening signature) or whether the collapse is a hard
jump with no warning — the data so far (2.04 → 1.88 → 1.85 → 0 between
15 and 20) looks closer to a hard jump than a continuous softening, but
three points near the edge of the full table isn't a resolved transition
curve.

---

## Files

- `shadow_test.py` — shadow system (G as scalar) + full-system runner at
  a range of D_G
- `shadow_bisect.py` — narrows the collapse threshold between D_G=10 and 50
