#!/usr/bin/env python3
"""Trace the kicked trajectory over time instead of just endpoints, and
use smaller kicks scaled to this corner's actual amplitude (~9, vs ~2 in
the established corner) -- need to check whether a shift is smooth
translation of the same soliton or a reseed/restructuring event."""
import numpy as np, sys, time
sys.path.insert(0, '/home/claude')
from modelg_rosenbrock import ModelG1D as MR

tpl = np.load('corner2_pos.npz')
L, N, dx = float(tpl['L']), int(tpl['N']), float(tpl['dx'])
bc_B, frac = float(tpl['bc']), float(tpl['frac'])
PARAMS = dict(A=14.0, k1=1.0, k_2r=0.1, k3=1.0, k5=0.9, D_G=1.0, D_X=1.0, D_Y=12.0)
B = frac * bc_B


def peak_x(pX):
    i = int(np.argmax(pX))
    return i * dx, float(pX[i])


def kick_trace(eps, T=200.0, check=10.0):
    m = MR(N=N, L=L, dt=0.005, bc='periodic', B=B, **PARAMS)
    m.pG[:] = tpl['pG']; m.pX[:] = tpl['pX']; m.pY[:] = tpl['pY']
    for f in ('pG', 'pX', 'pY'):
        arr = getattr(m, f)
        d = np.gradient(arr, dx)
        arr += eps * d
    x0, a0 = peak_x(m.pX)
    print(f"  immediately after kick: x={x0:.2f} amp={a0:.3f}", flush=True)
    t = 0.0
    hist = [(0.0, x0)]
    while t < T:
        m.run(check)
        t += check
        x, a = peak_x(m.pX)
        xp = hist[-1][1]
        dxp = x - xp
        if dxp > L / 2: dxp -= L
        if dxp < -L / 2: dxp += L
        hist.append((t, xp + dxp))
        print(f"    t={t:6.1f}  x={xp+dxp:7.2f}  amp={a:+.3f}", flush=True)
        if not np.isfinite(m.pX).all():
            print("    diverged"); break
    return hist


if __name__ == '__main__':
    for eps in (0.05, 0.1, 0.2):
        print(f"--- eps={eps} ---", flush=True)
        kick_trace(eps)
