#!/usr/bin/env python3
"""Does a single Model G spot self-replicate in genuine 2D, the way the
plain Brusselator is published to do? Seed the known, benchmarked 2D spot
(TEST_10/delta2d's 'const' values) with a small symmetry-breaking
perturbation, and watch for a second core to appear."""
import numpy as np, sys, time
sys.path.insert(0, '/home/claude')
from modelg_2d import ModelG2D

N, L, dt = 96, 48.0, 0.001
T = float(sys.argv[1]) if len(sys.argv) > 1 else 150.0
seed = int(sys.argv[2]) if len(sys.argv) > 2 else 0

m = ModelG2D(A=14.0, B=29.0, k1=1.0, k_2r=0.1, k3=1.0, k5=0.9, D_G=1.0, D_X=1.0, D_Y=12.0,
             N=N, L=L, dt=dt)
X, Y = np.meshgrid(m.xg - L/2, m.xg - L/2, indexing='ij')
r = np.sqrt(X**2 + Y**2)
a = (1.50, -0.308, -13.6); s = (0.665, 0.739, 0.634)
sg = lambda rms: rms / np.sqrt(2)
m.pY[:] = a[0] * np.exp(-0.5 * (r / sg(s[0]))**2)
m.pG[:] = a[1] * np.exp(-0.5 * (r / sg(s[1]))**2)
m.pX[:] = a[2] * np.exp(-0.5 * (r / sg(s[2]))**2)

rng = np.random.default_rng(seed)
m.pX += 0.02 * rng.standard_normal((N, N))   # small symmetry-breaking noise

def count_cores(pX, thr=-3.0):
    """Count local minima of pX below threshold -- i.e. distinct spot cores."""
    mask = pX < thr
    if not mask.any():
        return 0, []
    # simple connected-component count (4-connectivity), no scipy dependency
    visited = np.zeros_like(mask)
    n = 0
    locs = []
    for i in range(N):
        for j in range(N):
            if mask[i, j] and not visited[i, j]:
                n += 1
                stack = [(i, j)]
                comp = []
                while stack:
                    ci, cj = stack.pop()
                    if visited[ci, cj]:
                        continue
                    visited[ci, cj] = True
                    comp.append((ci, cj))
                    for di, dj in ((1,0),(-1,0),(0,1),(0,-1)):
                        ni, nj = (ci+di) % N, (cj+dj) % N
                        if mask[ni, nj] and not visited[ni, nj]:
                            stack.append((ni, nj))
                # record the minimum location within this component
                best = min(comp, key=lambda p: pX[p])
                locs.append(best)
    return n, locs

t = 0.0
t0 = time.time()
report_every = 10.0
while t < T:
    m.run(report_every)
    t += report_every
    ncores, locs = count_cores(m.pX)
    locstr = ", ".join(f"({i*m.dx:.1f},{j*m.dx:.1f})" for i, j in locs[:6])
    print(f"t={t:6.1f}  cores={ncores}  min X={m.pX.min():+.3f}  [{locstr}]  "
          f"wall={time.time()-t0:.0f}s", flush=True)
    if not np.isfinite(m.pX).all():
        print("diverged"); break
