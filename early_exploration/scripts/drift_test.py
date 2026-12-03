#!/usr/bin/env python3
"""Search for a drift bifurcation: a parameter value where a stationary
soliton spontaneously starts moving on its own, with no kick -- the kind
of instability documented in real dissipative-soliton systems (Purwins'
gas-discharge filaments). TEST_15 already showed a one-time kick can't
move these solitons at all in the established corner; TEST_9 separately
found "front creep" just outside a pinning band in frac (fraction of
B_c). This scans frac across and beyond that band, tracking peak
position over time with NO kick, to see if genuine sustained drift turns
on at some threshold -- and if so, how the speed scales near it (a sharp
onset usually scales like sqrt(distance from threshold) for this kind of
bifurcation)."""
import numpy as np, sys, time
sys.path.insert(0, '/home/claude')
from modelg_rosenbrock import ModelG1D as MR

tpl = np.load('single_pos_isolated.npz')
L, N, dx = float(tpl['L']), int(tpl['N']), float(tpl['dx'])
bc_B, _, k2r = float(tpl['bc']), float(tpl['frac']), float(tpl['k_2r'])
pG0, pX0, pY0 = tpl['pG'], tpl['pX'], tpl['pY']

T_TOTAL = 600.0
CHECK = 50.0


def peak_x(pX):
    i = int(np.argmax(pX))
    return i * dx, float(pX[i])


def run(frac, seed=0):
    m = MR(A=0.5, k1=1.0, k_2r=k2r, k3=1.0, k5=1.0, D_G=1.0, D_X=1.0, D_Y=50.0,
           N=N, L=L, dt=0.01, bc='periodic', B=frac * bc_B)
    m.pG[:] = pG0.copy(); m.pX[:] = pX0.copy(); m.pY[:] = pY0.copy()
    rng = np.random.default_rng(seed)
    m.pX += 1e-4 * rng.standard_normal(N)  # tiny generic (non-directional) noise

    x0, a0 = peak_x(m.pX)
    t = 0.0
    history = [(0.0, x0, a0)]
    while t < T_TOTAL:
        m.run(CHECK)
        t += CHECK
        x, a = peak_x(m.pX)
        if a < 1e-6:
            history.append((t, None, 0.0))
            break
        # unwrap periodic position relative to previous
        xp = history[-1][1]
        if xp is not None:
            dxp = x - xp
            if dxp > L / 2: dxp -= L
            if dxp < -L / 2: dxp += L
            x = xp + dxp
        history.append((t, x, a))
        if not np.isfinite(m.pX).all():
            history.append((t, None, float('nan')))
            break
    return history


if __name__ == '__main__':
    fracs = [0.80, 0.82, 0.835, 0.84, 0.845, 0.85, 0.855, 0.86, 0.865, 0.88, 0.90]
    for f in fracs:
        t0 = time.time()
        h = run(f)
        tlast, xlast, alast = h[-1]
        if xlast is None:
            print(f"frac={f:.3f}  decayed/diverged by t={tlast:.0f}  wall={time.time()-t0:.0f}s", flush=True)
            continue
        # fit velocity using the last half of the trajectory (let transients settle)
        valid = [(t, x) for t, x, a in h if x is not None]
        n = len(valid)
        half = valid[n // 2:]
        ts = np.array([p[0] for p in half]); xs = np.array([p[1] for p in half])
        v = np.polyfit(ts, xs, 1)[0] if len(ts) > 1 else 0.0
        net = xlast - valid[0][1]
        print(f"frac={f:.3f}  final amp={alast:+.4f}  net shift={net:+7.2f}  "
              f"fitted v={v:+.5f}  wall={time.time()-t0:.0f}s", flush=True)
