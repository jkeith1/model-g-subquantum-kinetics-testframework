#!/usr/bin/env python3
"""Build single-soliton templates (positive X-spike, and an attempted
negative X-hole) in the TEST_8/9 parameter regime, on a domain big enough
to later hold two of them with real separation. Saves converged profiles
(centered) to .npz so the interaction test can place copies anywhere."""
import numpy as np, sys, time
sys.path.insert(0, '/home/claude')
from modelg_rosenbrock import ModelG1D as MR

L, N, DT = 1536.0, 6144, 0.01   # dx = 0.25, same resolution as TEST_8/9
K2R = 0.1
FRAC = 0.85                      # inside the TEST_9 pinning band [0.84, 0.86]
SEED_HW = 60.0

def base():
    return dict(A=0.5, k1=1.0, k_2r=K2R, k3=1.0, k5=1.0,
                D_G=1.0, D_X=1.0, D_Y=50.0)

def donor_pattern(sign=1, seed=3):
    """Grow a real supercritical pattern from SIGN-BIASED noise (not a
    mirrored copy of the opposite polarity's result), then envelope it.
    This lets the nonlinear dynamics decide what's actually reachable from
    a negative-biased vacuum, rather than assuming mirror symmetry (which
    the X^2*Y nonlinearity breaks)."""
    b = base()
    bc = MR(N=N, L=L, bc='periodic', **b).B_crit()
    ms = MR(N=N, L=L, dt=DT, bc='periodic', B=1.25 * bc, **b)
    ms.pX[:] = sign * 1e-3 * np.random.default_rng(seed).standard_normal(N)
    ms.run(300.0)
    env = np.exp(-((ms.xg - L / 2) / SEED_HW) ** 8)
    sG = (ms.G - ms.G.mean()) * env
    sX = (ms.X - ms.X.mean()) * env
    sY = (ms.Y - ms.Y.mean()) * env
    return bc, sG, sX, sY

def relax(sign, T=1500.0, report_every=100.0):
    b = base()
    bc, sG, sX, sY = donor_pattern(sign=sign)
    m = MR(N=N, L=L, dt=DT, bc='periodic', B=FRAC * bc, **b)
    m.pG[:] = sG
    m.pX[:] = sX
    m.pY[:] = sY
    t = 0.0
    t0 = time.time()
    while t < T:
        m.run(report_every)
        t += report_every
        a = float(m.pX[N//2])
        g = float(m.pG[N//2])
        print(f"sign={sign:+d} t={t:7.1f}  core X={a:+9.4f}  core G={g:+8.4f}  wall={time.time()-t0:.0f}s", flush=True)
        if not np.isfinite(a):
            print("diverged"); return None, None, None, None
        if abs(a) < 1e-8:
            print("decayed to flat background"); return None, None, None, None
    return bc, m.pG.copy(), m.pX.copy(), m.pY.copy()

if __name__ == '__main__':
    which = sys.argv[1]  # 'pos' or 'neg'
    sign = 1 if which == 'pos' else -1
    bc, pG, pX, pY = relax(sign)
    if pG is not None:
        np.savez(f'/home/claude/template_{which}.npz', bc=bc, pG=pG, pX=pX, pY=pY,
                  L=L, N=N, dx=L/N, frac=FRAC, k_2r=K2R)
        print(f"saved template_{which}.npz, core X={pX[N//2]:+.4f} core G={pG[N//2]:+.4f}")
