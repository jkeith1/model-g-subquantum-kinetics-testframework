#!/usr/bin/env python3
"""Measure the REAL pairwise outcome in genuine 2D (no imposed symmetry),
at a given separation and angle, using the already-validated modelg_2d.py
solver and the known radial soliton profile from TEST_10/16. This tests
the two assumptions behind the N-body 3D map directly:
  - ISOTROPY: does the merge/survive outcome depend on angle, not just distance?
  - (a separate script tests pairwise additivity with 3 bodies)
"""
import numpy as np, sys, time
sys.path.insert(0, '/home/claude')
from modelg_2d import ModelG2D

N, L, dt = 96, 40.0, 0.001
PARAMS = dict(A=14.0, B=29.0, k1=1.0, k_2r=0.1, k3=1.0, k5=0.9, D_G=1.0, D_X=1.0, D_Y=12.0)
a = (1.50, -0.308, -13.6); s = (0.665, 0.739, 0.634)
sg = lambda rms: rms / np.sqrt(2)

def seed_gaussian(m, cx, cy):
    X, Y = np.meshgrid(m.xg, m.xg, indexing='ij')
    dx = (X - cx + L/2) % L - L/2   # periodic-aware offset
    dy = (Y - cy + L/2) % L - L/2
    r = np.sqrt(dx**2 + dy**2)
    gY = a[0] * np.exp(-0.5 * (r / sg(s[0]))**2)
    gG = a[1] * np.exp(-0.5 * (r / sg(s[1]))**2)
    gX = a[2] * np.exp(-0.5 * (r / sg(s[2]))**2)
    return gG, gX, gY

def count_cores(pX, dx_grid, N, thr=-5.0):
    mask = pX < thr
    if not mask.any():
        return 0, []
    visited = np.zeros_like(mask)
    n, locs = 0, []
    for i in range(N):
        for j in range(N):
            if mask[i, j] and not visited[i, j]:
                n += 1
                stack = [(i, j)]; comp = []
                while stack:
                    ci, cj = stack.pop()
                    if visited[ci, cj]: continue
                    visited[ci, cj] = True
                    comp.append((ci, cj))
                    for di, dj in ((1,0),(-1,0),(0,1),(0,-1)):
                        ni, nj = (ci+di) % N, (cj+dj) % N
                        if mask[ni, nj] and not visited[ni, nj]:
                            stack.append((ni, nj))
                best = min(comp, key=lambda p: pX[p])
                locs.append(best)
    return n, locs

def run_pair(r_sep, angle_deg, T=100.0):
    m = ModelG2D(N=N, L=L, dt=dt, **PARAMS)
    cx, cy = L/2, L/2
    th = np.radians(angle_deg)
    dx_, dy_ = (r_sep/2)*np.cos(th), (r_sep/2)*np.sin(th)
    gG1, gX1, gY1 = seed_gaussian(m, cx-dx_, cy-dy_)
    gG2, gX2, gY2 = seed_gaussian(m, cx+dx_, cy+dy_)
    m.pG[:] = gG1 + gG2
    m.pX[:] = gX1 + gX2
    m.pY[:] = gY1 + gY2
    m.run(T)
    ncores, locs = count_cores(m.pX, m.dx, N)
    minX = float(m.pX.min())
    return ncores, minX, locs

if __name__ == '__main__':
    r = float(sys.argv[1])
    ang = float(sys.argv[2])
    T = float(sys.argv[3]) if len(sys.argv) > 3 else 100.0
    t0 = time.time()
    ncores, minX, locs = run_pair(r, ang, T)
    print(f"r={r:5.2f}  angle={ang:5.1f}deg  cores={ncores}  minX={minX:+.3f}  wall={time.time()-t0:.0f}s", flush=True)
