#!/usr/bin/env python3
"""Tests the user's idea directly: keep Model G in its actively-changing,
nonzero-net-phi_X burst regime, then try to "freeze" it into something
that KEEPS a nonzero net forever, by quenching k5 -> 0 right at the
moment of maximum departure from zero. TEST_28's theorem shows the
k5 != 0 forcing-to-zero argument structurally disappears when k5 = 0 --
this checks whether that actually lets a nonzero mean survive, or
whether the system just diverges once its one damping term is removed.
"""
import numpy as np, sys, time
sys.path.insert(0, '/home/claude')
from modelg_rosenbrock import ModelG1D as MR

N, L = 4000, 1000.0
FRAC = 1.05
B_CRIT = 30.044
m = MR(A=14.0, B=FRAC * B_CRIT, k1=1.0, k_2r=0.1, k3=1.0, k5=0.9,
       D_G=1.0, D_X=1.0, D_Y=12.0, N=N, L=L, dt=0.002, bc='periodic')
rng = np.random.default_rng(3)
m.pX += 1e-4 * rng.standard_normal(N)
m.pG += 1e-4 * rng.standard_normal(N)
m.pY += 1e-4 * rng.standard_normal(N)

CHECK = 1.0
t = 0.0
history = []
t0 = time.time()
quenched = False
QUENCH_AT_T = 79.0   # measured peak |<pX>| ~0.019 from the un-quenched run

while t < 200.0:
    m.run(CHECK)
    t += CHECK
    mean_pX = float(m.pX.mean())
    maxv, minv = float(m.pX.max()), float(m.pX.min())
    history.append((t, mean_pX, maxv, minv, m.k5))
    print(f"t={t:6.1f}  <pX>={mean_pX: .5f}  max={maxv:7.3f}  min={minv:8.3f}  k5={m.k5}")
    if not quenched and t >= QUENCH_AT_T:
        print(f"  >>> QUENCHING k5 -> 0 at t={t:.1f}, <pX>={mean_pX:.5f}")
        m.k5 = 0.0
        quenched = True
    if not np.isfinite(m.pX).all() or np.abs(m.pX).max() > 1e4:
        print("  diverged / blew up"); break

print(f"wall time: {time.time()-t0:.1f}s")
import json
with open('/home/claude/quench_history.json', 'w') as f:
    json.dump(history, f)
