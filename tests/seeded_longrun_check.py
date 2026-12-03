#!/usr/bin/env python3
"""Diagnostic: is the seeded-nucleation run at FRAC=1.05 still spreading
at T=150, or has it genuinely plateaued below the noise-grown amplitude?
Track amp(t) out to much longer T, and check spatial fill fraction."""
import numpy as np, sys, time
sys.path.insert(0, '/home/claude')
from modelg_rosenbrock import ModelG1D as MR

N, L = 4000, 1000.0
B_CRIT = 30.044
x = np.linspace(0, L, N, endpoint=False)

m = MR(A=14.0, B=1.05*B_CRIT, k1=1.0, k_2r=0.1, k3=1.0, k5=0.9,
       D_G=1.0, D_X=1.0, D_Y=12.0, N=N, L=L, dt=0.002, bc='periodic')
BUMP1_X0, BUMP2_X0, SEED_HALF = 480.0, 540.0, 15.0
bump = (0.6*np.exp(-((x-BUMP1_X0)/SEED_HALF)**2) +
        0.6*np.exp(-((x-BUMP2_X0)/SEED_HALF)**2))
m.pX += bump
rng = np.random.default_rng(3)
m.pX += 1e-5*rng.standard_normal(N)
m.pG += 1e-5*rng.standard_normal(N)
m.pY += 1e-5*rng.standard_normal(N)

t = 0.0
CHECK = 10.0
T_TOTAL = 400.0
t0 = time.time()
while t < T_TOTAL:
    m.run(CHECK)
    t += CHECK
    # spatial fill: fraction of ring where |pX| exceeds a "pattern-active" threshold
    active_frac = float(np.mean(np.abs(m.pX) > 1.0))
    print(f"t={t:6.1f}  amp={m.amp():7.3f}  active_fraction_of_ring={active_frac:.3f}  wall={time.time()-t0:.0f}s", flush=True)
print("reference noise-grown amp at FRAC=1.05 (TEST_47): 19.370")
