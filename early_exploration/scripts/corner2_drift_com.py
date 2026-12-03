#!/usr/bin/env python3
"""Redo the drift check with a center-of-mass position metric instead of
argmax -- the soliton here has a nearly flat top (top grid points differ
by ~1e-4 over a ~12-unit plateau), so argmax hops around on tiny noise
and isn't a trustworthy position signal. Center of mass over the region
above a threshold is robust to that."""
import numpy as np, sys, time
sys.path.insert(0, '/home/claude')
from modelg_rosenbrock import ModelG1D as MR

tpl = np.load('corner2_pos.npz')
L, N, dx = float(tpl['L']), int(tpl['N']), float(tpl['dx'])
bc_B, frac = float(tpl['bc']), float(tpl['frac'])
PARAMS = dict(A=14.0, k1=1.0, k_2r=0.1, k3=1.0, k5=0.9, D_G=1.0, D_X=1.0, D_Y=12.0)
B = frac * bc_B
xg = np.arange(N) * dx


def com_x(pX, thr_frac=0.5):
    thr = pX.max() * thr_frac
    mask = pX > thr
    w = pX[mask] - thr
    # circular (periodic) center of mass using complex-angle trick
    theta = 2 * np.pi * xg[mask] / L
    ang = np.angle(np.sum(w * np.exp(1j * theta)))
    x = (ang / (2 * np.pi)) * L
    return x % L


m = MR(N=N, L=L, dt=0.005, bc='periodic', B=B, **PARAMS)
m.pG[:] = tpl['pG']; m.pX[:] = tpl['pX']; m.pY[:] = tpl['pY']
m.run(400.0)
print(f"post-settle amp={m.pX.max():.5f}", flush=True)

rng = np.random.default_rng(1)
m.pX += 1e-4 * rng.standard_normal(N)

T, check = 1200.0, 60.0
t = 0.0
hist = [(0.0, com_x(m.pX))]
t0 = time.time()
while t < T:
    m.run(check)
    t += check
    x = com_x(m.pX)
    xp = hist[-1][1]
    dxp = x - xp
    if dxp > L / 2: dxp -= L
    if dxp < -L / 2: dxp += L
    hist.append((t, xp + dxp))
    print(f"t={t:6.1f}  com_x={xp+dxp:9.4f}  amp={m.pX.max():+.5f}  wall={time.time()-t0:.0f}s", flush=True)
    if not np.isfinite(m.pX).all():
        print("diverged"); break

ts = np.array([h[0] for h in hist]); xs = np.array([h[1] for h in hist])
half = len(ts) // 2
v_all = np.polyfit(ts, xs, 1)[0]
v_second = np.polyfit(ts[half:], xs[half:], 1)[0]
print(f"v (full) = {v_all:+.8f}   v (second half only) = {v_second:+.8f}")
