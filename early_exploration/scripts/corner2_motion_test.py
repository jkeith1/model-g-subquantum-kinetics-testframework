#!/usr/bin/env python3
"""Does the new corner's soliton move -- kicked, or spontaneously?
Same two diagnostics as TEST_15 and TEST_19, applied here for the first
time to a genuinely different parameter regime (supercritical onset,
near-critical B, grown from scratch rather than copied)."""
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


def kick_test(eps, T=200.0):
    m = MR(N=N, L=L, dt=0.005, bc='periodic', B=B, **PARAMS)
    m.pG[:] = tpl['pG']; m.pX[:] = tpl['pX']; m.pY[:] = tpl['pY']
    for f in ('pG', 'pX', 'pY'):
        arr = getattr(m, f)
        d = np.gradient(arr, dx)
        arr += eps * d
    x0, a0 = peak_x(m.pX)
    m.run(T)
    x1, a1 = peak_x(m.pX)
    return x0, a0, x1, a1


def drift_test(T=400.0, check=40.0, seed=0):
    m = MR(N=N, L=L, dt=0.005, bc='periodic', B=B, **PARAMS)
    m.pG[:] = tpl['pG']; m.pX[:] = tpl['pX']; m.pY[:] = tpl['pY']
    rng = np.random.default_rng(seed)
    m.pX += 1e-4 * rng.standard_normal(N)
    t = 0.0
    hist = [(0.0, peak_x(m.pX)[0])]
    while t < T:
        m.run(check)
        t += check
        x, a = peak_x(m.pX)
        if a < 1e-6 or not np.isfinite(m.pX).all():
            return None, 'decayed_or_diverged'
        xp = hist[-1][1]
        dxp = x - xp
        if dxp > L / 2: dxp -= L
        if dxp < -L / 2: dxp += L
        hist.append((t, xp + dxp))
    ts = np.array([h[0] for h in hist]); xs = np.array([h[1] for h in hist])
    v = np.polyfit(ts, xs, 1)[0]
    return v, 'ok'


if __name__ == '__main__':
    print("--- kick test ---", flush=True)
    for eps in (0.3, 1.0, 3.0):
        t0 = time.time()
        x0, a0, x1, a1 = kick_test(eps)
        print(f"eps={eps:.1f}  x0={x0:.2f}->x1={x1:.2f}  (shift={x1-x0:+.2f})  "
              f"amp0={a0:.3f}->amp1={a1:.3f}  wall={time.time()-t0:.0f}s", flush=True)

    print("--- unforced drift test ---", flush=True)
    t0 = time.time()
    v, status = drift_test()
    print(f"status={status}  fitted v={v}  wall={time.time()-t0:.0f}s", flush=True)
