#!/usr/bin/env python3
"""Grow an isolated 1D soliton from scratch in a genuinely different
parameter corner -- the paper-benchmarked regime from TEST_10/16
(A=14, B=29, k_2r=0.1, k5=0.9, D_Y=12), never before grown as a 1D
soliton by nucleation (only copied as known 2D amplitudes). This is a
real new corner, not a variation of the A=0.5 corner used in every
earlier 1D test: B_crit here is 30.04, so B=29 sits at frac=0.965 of
critical -- much closer to onset than the established corner's 0.85."""
import numpy as np, sys, time
sys.path.insert(0, '/home/claude')
from modelg_rosenbrock import ModelG1D as MR

N, L, DT = 1024, 120.0, 0.005
PARAMS = dict(A=14.0, k1=1.0, k_2r=0.1, k3=1.0, k5=0.9, D_G=1.0, D_X=1.0, D_Y=12.0)
SEED_HW = 8.0


def donor_pattern(sign, seed, B_super):
    bc = MR(N=N, L=L, bc='periodic', B=1.0, **PARAMS).B_crit()
    ms = MR(N=N, L=L, dt=DT, bc='periodic', B=B_super * bc, **PARAMS)
    ms.pX[:] = sign * 1e-3 * np.random.default_rng(seed).standard_normal(N)
    ms.run(100.0)
    env = np.exp(-((ms.xg - L / 2) / SEED_HW) ** 8)
    sG = (ms.G - ms.G.mean()) * env
    sX = (ms.X - ms.X.mean()) * env
    sY = (ms.Y - ms.Y.mean()) * env
    return bc, sG, sX, sY


def relax(sign, B_frac, T=300.0, report_every=20.0, seed=3):
    bc, sG, sX, sY = donor_pattern(sign, seed, B_super=1.25)
    m = MR(N=N, L=L, dt=DT, bc='periodic', B=B_frac * bc, **PARAMS)
    m.pG[:] = sG; m.pX[:] = sX; m.pY[:] = sY
    t = 0.0
    t0 = time.time()
    while t < T:
        m.run(report_every)
        t += report_every
        a = float(m.pX.max())
        g = float(m.pG[N // 2])
        print(f"sign={sign:+d}  B_frac={B_frac:.4f}  t={t:6.1f}  core X={a:+9.4f}  "
              f"core G={g:+8.4f}  wall={time.time()-t0:.0f}s", flush=True)
        if not np.isfinite(a):
            print("diverged"); return None
        if abs(a) < 1e-7:
            print("decayed to flat background"); return None
    return m, bc


if __name__ == '__main__':
    which = sys.argv[1] if len(sys.argv) > 1 else 'pos'
    B_frac = float(sys.argv[2]) if len(sys.argv) > 2 else 29.0 / 30.044142010977062
    sign = 1 if which == 'pos' else -1
    result = relax(sign, B_frac)
    if result is not None:
        m, bc = result
        np.savez(f'corner2_{which}.npz', pG=m.pG, pX=m.pX, pY=m.pY,
                 L=L, N=N, dx=m.dx, bc=bc, frac=B_frac, k_2r=PARAMS['k_2r'])
        print(f"saved corner2_{which}.npz")
