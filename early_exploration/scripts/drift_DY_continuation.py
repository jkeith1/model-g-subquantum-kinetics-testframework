#!/usr/bin/env python3
"""Drift-bifurcation search along the knob the Purwins/gas-discharge
literature actually ties it to: the diffusion-length ratio between the
fast inhibitor (Y) and the activator (X), not the frac/B knob TEST_19
already ruled out. Decreasing D_Y shrinks that scale separation.

Method: continuation. Start from the known D_Y=50 soliton, step D_Y
downward in increments, each time starting from the previous step's
converged profile (not regrown from noise), settle, then run an extended
unkicked window with tiny generic noise and check for net drift -- same
diagnostic as TEST_19, now as a function of D_Y instead of frac.

B, A, k1, k3, k5, k_2r are all held at their original absolute values
throughout (only D_Y changes) so this is a clean one-parameter scan."""
import numpy as np, sys, time
sys.path.insert(0, '/home/claude')
from modelg_rosenbrock import ModelG1D as MR

tpl = np.load('single_pos_isolated.npz')
L, N, dx = float(tpl['L']), int(tpl['N']), float(tpl['dx'])
bc_B, frac, k2r = float(tpl['bc']), float(tpl['frac']), float(tpl['k_2r'])
B_FIXED = frac * bc_B
PARAMS = dict(A=0.5, k1=1.0, k_2r=k2r, k3=1.0, k5=1.0, D_X=1.0)

SETTLE = 300.0
DRIFT_WINDOW = 300.0
CHECK = 50.0


def peak_x(pX):
    i = int(np.argmax(pX))
    return i * dx, float(pX[i])


def step_DY(D_Y, pG, pX, pY, seed):
    m = MR(D_Y=D_Y, N=N, L=L, dt=0.01, bc='periodic', B=B_FIXED, **PARAMS)
    m.pG[:] = pG; m.pX[:] = pX; m.pY[:] = pY
    m.run(SETTLE)
    if not np.isfinite(m.pX).all() or float(m.pX.max()) < 1e-6:
        return None, None, None, None, 'decayed_or_diverged'

    rng = np.random.default_rng(seed)
    m.pX += 1e-4 * rng.standard_normal(N)
    x0, a0 = peak_x(m.pX)
    t = 0.0
    hist = [(0.0, x0)]
    while t < DRIFT_WINDOW:
        m.run(CHECK)
        t += CHECK
        x, a = peak_x(m.pX)
        if a < 1e-6 or not np.isfinite(m.pX).all():
            return m.pG.copy(), m.pX.copy(), m.pY.copy(), a0, 'decayed_during_drift_check'
        xp = hist[-1][1]
        dxp = x - xp
        if dxp > L / 2: dxp -= L
        if dxp < -L / 2: dxp += L
        hist.append((t, xp + dxp))
    ts = np.array([h[0] for h in hist]); xs = np.array([h[1] for h in hist])
    v = np.polyfit(ts, xs, 1)[0]
    return m.pG.copy(), m.pX.copy(), m.pY.copy(), a0, v


if __name__ == '__main__':
    pG, pX, pY = tpl['pG'].copy(), tpl['pX'].copy(), tpl['pY'].copy()
    DY_sequence = [48, 46, 44, 42, 40, 38, 36, 34, 32, 30, 28, 26, 24, 22, 20]
    for i, D_Y in enumerate(DY_sequence):
        t0 = time.time()
        pG2, pX2, pY2, amp, result = step_DY(D_Y, pG, pX, pY, seed=i)
        if pG2 is None:
            print(f"D_Y={D_Y:5.1f}  {result}  wall={time.time()-t0:.0f}s", flush=True)
            break
        if isinstance(result, str):
            print(f"D_Y={D_Y:5.1f}  amp={amp:+.4f}  {result}  wall={time.time()-t0:.0f}s", flush=True)
            break
        v = result
        print(f"D_Y={D_Y:5.1f}  amp={amp:+.4f}  fitted drift v={v:+.6f}  wall={time.time()-t0:.0f}s", flush=True)
        pG, pX, pY = pG2, pX2, pY2
