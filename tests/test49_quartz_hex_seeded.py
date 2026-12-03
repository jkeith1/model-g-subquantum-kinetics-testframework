#!/usr/bin/env python3
"""TEST_49: "quartz" as the starting particle -- a hexagonal container
(quartz's own natural crystal habit: trigonal/hexagonal prisms), seeded
not with pure noise (every prior lock-in test) but with a single
localized nucleus carrying 6-fold angular symmetry at its center --
the computational analogue of a real seed crystal, oriented to match
the container's own symmetry, the way real crystal growth starts from
an oriented seed rather than from nothing. Small background noise is
still added everywhere else so the test isn't perfectly deterministic.

This directly tests: does an oriented, symmetry-matched seed produce a
CLEANER / FASTER / MORE SYMMETRIC lock-in than noise-only nucleation
did in every previous test (ring, sphere, octagon)? That's a real,
checkable difference -- not just "a hexagon instead of an octagon."
"""
import numpy as np, time, json, os, sys
sys.path.insert(0, '/home/claude')
from modelg_polygon2d import ModelGPolygon2D

FRAC = 1.05
B_CRIT = 30.044
N_SIDES = 6          # quartz's natural hexagonal/trigonal crystal habit
APOTHEM = 20.0
DX = 0.4
T_TOTAL = 150.0
CHECK = 1.0
CKPT_EVERY = 20.0
CKPT_PATH = '/home/claude/test49_checkpoint.npz'
HIST_PATH = '/home/claude/test49_history.json'
FINAL_PATH = '/home/claude/test49_result.json'

SEED_AMP = 0.6        # same bump strength used for every ring lock-in test
SEED_WIDTH = 6.0      # spatial width of the central nucleus
SEED_HEX_MOD = 0.35   # strength of the 6-fold angular modulation on the seed

def make_model():
    return ModelGPolygon2D(A=14.0, B=FRAC*B_CRIT, k1=1.0, k_2r=0.1, k3=1.0, k5=0.9,
                            D_G=1.0, D_X=1.0, D_Y=12.0, n_sides=N_SIDES,
                            apothem=APOTHEM, dx=DX, dt=0.002)

if os.path.exists(FINAL_PATH):
    print("already complete", flush=True)
    sys.exit(0)

m = make_model()
t = 0.0
history = []
if os.path.exists(CKPT_PATH):
    ck = np.load(CKPT_PATH)
    m.pG[:] = ck['pG']; m.pX[:] = ck['pX']; m.pY[:] = ck['pY']
    t = float(ck['t'])
    history = json.load(open(HIST_PATH))
    print(f"resumed at t={t}", flush=True)
else:
    r = np.sqrt(m.x**2 + m.y**2)
    theta = np.arctan2(m.y, m.x)
    # oriented seed: radial Gaussian nucleus modulated with 6-fold symmetry,
    # aligned with the hexagon's own edges (rotation=0 matches ModelGPolygon2D's
    # default polygon orientation) -- a "quartz seed crystal" placed at center.
    seed = SEED_AMP * np.exp(-(r / SEED_WIDTH) ** 2) * (1.0 + SEED_HEX_MOD * np.cos(6 * theta))
    m.pX += seed
    rng = np.random.default_rng(13)
    m.pX += 1e-5 * rng.standard_normal(m.Ngrid)
    m.pG += 1e-5 * rng.standard_normal(m.Ngrid)
    m.pY += 1e-5 * rng.standard_normal(m.Ngrid)
    print(f"starting fresh: Ngrid={m.Ngrid} n_sides={N_SIDES} apothem={APOTHEM} "
          f"seed_amp={SEED_AMP} hex_mod={SEED_HEX_MOD}", flush=True)

t0 = time.time()
last_ckpt = t
while t < T_TOTAL:
    m.run(CHECK)
    t += CHECK
    if t % 5 < CHECK:
        amp = m.amp()
        history.append((t, amp))
    if t % 10 < CHECK:
        print(f"t={t:6.1f}  amp={amp:.5f}  wall={time.time()-t0:.0f}s", flush=True)
    if t - last_ckpt >= CKPT_EVERY:
        np.savez(CKPT_PATH, pG=m.pG, pX=m.pX, pY=m.pY, t=t)
        json.dump(history, open(HIST_PATH, 'w'))
        last_ckpt = t
        print(f"  [checkpoint saved at t={t}]", flush=True)

result = dict(n_sides=N_SIDES, apothem=APOTHEM, dx=DX, T=T_TOTAL, history=history,
              seed_amp=SEED_AMP, seed_width=SEED_WIDTH, seed_hex_mod=SEED_HEX_MOD,
              final_pX=m.pX.tolist(), x=m.x.tolist(), y=m.y.tolist())
with open(FINAL_PATH, 'w') as f:
    json.dump(result, f)
for p in (CKPT_PATH, HIST_PATH):
    if os.path.exists(p):
        os.remove(p)
print("DONE", flush=True)
