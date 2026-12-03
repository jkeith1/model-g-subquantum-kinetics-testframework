#!/usr/bin/env python3
"""Same run as creation_3d.py, different noise seed only -- to test
whether the dominant lattice directions in TEST_27's settled pattern are
a fixed property of this cubic periodic grid (same directions win every
time) or genuinely random mode-selection (different directions win with
different noise)."""
import numpy as np, sys, time, json
sys.path.insert(0, '/home/claude')
from modelg_3d import ModelG3D

N, L = 32, 32.0
FRAC = 1.05
B_CRIT = 30.044
T_TOTAL = 85.0
SEED = int(sys.argv[1]) if len(sys.argv) > 1 else 7

m = ModelG3D(A=14.0, B=FRAC * B_CRIT, k1=1.0, k_2r=0.1, k3=1.0, k5=0.9,
             D_G=1.0, D_X=1.0, D_Y=12.0, N=N, L=L, dt=0.002)
rng = np.random.default_rng(SEED)
m.pX += 1e-4 * rng.standard_normal((N, N, N))
m.pG += 1e-4 * rng.standard_normal((N, N, N))
m.pY += 1e-4 * rng.standard_normal((N, N, N))

t0 = time.time()
m.run(T_TOTAL)
print(f"seed={SEED}  wall={time.time()-t0:.0f}s  max={m.pX.max():.3f}  min={m.pX.min():.3f}")
np.savez(f'/home/claude/reseed_{SEED}.npz', field=m.pX, N=N, L=L)
