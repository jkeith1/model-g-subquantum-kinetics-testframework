#!/usr/bin/env python3
"""A 3D map of many solitons, built as an explicit extrapolation of the
measured pairwise rules (TEST_12, TEST_18), not a direct 3D PDE run.

What this IS: a proxy model. The only things actually measured by the PDE
solver were: pairwise outcomes at specific separations on a 1D LINE
(annihilate below ~30, merge 30-42, a stable bound pair at r0=62.5, no
detectable force past ~70) and the fact that these solitons have NO
inertia (TEST_15) -- they move by pure overdamped relaxation, not
Newtonian dynamics. This script takes those measured facts and extends
them to (a) three dimensions and (b) many bodies at once, under two
assumptions that were never independently tested:

  1. ISOTROPY -- the interaction only depends on separation distance,
     not direction. Plausible (the 1D tails were simple exponential
     decays, nothing directional in the equations), but not checked in
     a true 2D/3D PDE.
  2. PAIRWISE ADDITIVITY -- the force on each soliton is just the sum of
     its pairwise interactions with every other soliton, with no
     three-body effects. Also never checked -- a real 3-soliton PDE run
     could show this is wrong (e.g. two solitons both near a third could
     behave differently than two isolated pairs).

Both assumptions are stated here, not hidden. This is a map of what the
measured RULES predict if extended this way -- not a new PDE result.

Dynamics: overdamped relaxation (dx/dt = mobility * F), matching TEST_15's
finding that these structures have no momentum. A soft spring pulls each
pair toward r0=62.5, vanishing past r_cut=70 (TEST_12's "no force beyond
~70"); pairs that get closer than r_merge=42 are merged into one at their
weighted position; closer than r_kill=30, both are removed (annihilated).
"""
import numpy as np

R0 = 62.5       # measured stable pair separation (TEST_12)
R_CUT = 70.0    # measured range past which no force was detected
R_MERGE = 42.0  # TEST_18: boundary between "merge" and "survive as two"
R_KILL = 30.0   # TEST_18: boundary between "annihilate" and "merge"
K_SPRING = 0.02 # softness of the restoring force (not independently measured --
                # chosen small enough for stable numerical relaxation; only the
                # equilibrium location and cutoff are from real measurements)
MOBILITY = 1.0
AMP_SINGLE = 2.04  # TEST_15's settled single-soliton amplitude


class Soliton:
    __slots__ = ('pos', 'amp', 'alive')

    def __init__(self, pos, amp=AMP_SINGLE):
        self.pos = np.array(pos, dtype=float)
        self.amp = amp
        self.alive = True


def pair_force(r_vec, r):
    """Force on particle i from particle j, along r_vec = pos_i - pos_j."""
    if r < 1e-9 or r > R_CUT:
        return np.zeros(3)
    mag = -K_SPRING * (r - R0)   # restoring toward R0; >0 pushes apart (repulsive) if r<R0
    return mag * (r_vec / r)


def step(solitons, dt=1.0):
    alive = [s for s in solitons if s.alive]
    n = len(alive)
    forces = [np.zeros(3) for _ in range(n)]
    to_merge = []   # list of (i, j)
    to_kill = set()

    for i in range(n):
        for j in range(i + 1, n):
            d = alive[i].pos - alive[j].pos
            r = np.linalg.norm(d)
            if r < R_KILL:
                to_kill.add(i); to_kill.add(j)
            elif r < R_MERGE:
                to_merge.append((i, j))
            else:
                f = pair_force(d, r)
                forces[i] += f
                forces[j] -= f

    # apply merges (weighted center, combined toward single amplitude)
    merged_idx = set()
    for i, j in to_merge:
        if i in merged_idx or j in merged_idx or i in to_kill or j in to_kill:
            continue
        w_i, w_j = alive[i].amp, alive[j].amp
        new_pos = (alive[i].pos * w_i + alive[j].pos * w_j) / (w_i + w_j)
        alive[i].pos = new_pos
        alive[i].amp = AMP_SINGLE
        alive[j].alive = False
        merged_idx.add(i); merged_idx.add(j)

    for i in to_kill:
        alive[i].alive = False

    for i in range(n):
        if alive[i].alive and i not in merged_idx and i not in to_kill:
            alive[i].pos += MOBILITY * forces[i] * dt

    return [s for s in solitons if s.alive]


def relax(solitons, n_steps=4000, dt=1.0, record_every=50):
    history = []
    for step_i in range(n_steps):
        solitons = step(solitons, dt=dt)
        if step_i % record_every == 0:
            history.append((step_i, [s.pos.copy() for s in solitons], len(solitons)))
    return solitons, history


if __name__ == '__main__':
    rng = np.random.default_rng(42)
    N0 = 40
    BOX = 300.0
    solitons = [Soliton(rng.uniform(0, BOX, size=3)) for _ in range(N0)]
    final, history = relax(solitons, n_steps=6000, dt=2.0, record_every=100)
    print(f"started with {N0} solitons, ended with {len(final)}")
    for pos in sorted(final, key=lambda s: s.pos[0] if False else 0):
        pass
    np.savez('nbody_result.npz',
              final_pos=np.array([s.pos for s in final]),
              hist_steps=np.array([h[0] for h in history]),
              hist_counts=np.array([h[2] for h in history]),
              hist_positions=np.array([h[1] for h in history], dtype=object),
              allow_pickle=True)
    print("saved nbody_result.npz")
