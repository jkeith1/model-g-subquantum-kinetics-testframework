#!/usr/bin/env python3
"""Map the close-range outcome of two same-polarity solitons as a function
of separation: do they merge into one survivor, or mutually annihilate to
flat? TEST_12 found merging below ~50 on the open line; TEST_13 found that
a *symmetric* squeeze on a ring annihilates instead. This checks whether
that's really about symmetry, or just about how close they start, on the
same open-line setup TEST_12 used (not the ring)."""
import numpy as np, sys, time
sys.path.insert(0, '/home/claude')
from modelg_rosenbrock import ModelG1D as MR

tpl = np.load('single_pos_isolated.npz')
L, N, dx = float(tpl['L']), int(tpl['N']), float(tpl['dx'])
bc_, frac, k2r = float(tpl['bc']), float(tpl['frac']), float(tpl['k_2r'])
pG0, pX0, pY0 = tpl['pG'], tpl['pX'], tpl['pY']

T = 400.0


def run_pair(d_sep, asym=0.0):
    """asym: fractional offset of the midpoint between the two solitons,
    as a fraction of d_sep (0 = perfectly symmetric)."""
    half = (d_sep / 2.0) / dx
    off = (asym * d_sep) / dx
    shift_a = int(round(off - half))
    shift_b = int(round(off + half))

    def place(field):
        a = np.roll(field, shift_a)
        b = np.roll(field, shift_b)
        return a + b

    m = MR(A=0.5, k1=1.0, k_2r=k2r, k3=1.0, k5=1.0, D_G=1.0, D_X=1.0, D_Y=50.0,
           N=N, L=L, dt=0.01, bc='periodic', B=frac * bc_)
    m.pG[:] = place(pG0); m.pX[:] = place(pX0); m.pY[:] = place(pY0)
    m.run(T)
    pX = m.pX
    loc = np.where((pX[1:-1] > pX[:-2]) & (pX[1:-1] > pX[2:]) & (pX[1:-1] > 0.3))[0] + 1
    peak_amp = float(pX.max())
    if peak_amp < 1e-6:
        return 'annihilated', 0, peak_amp
    return ('survived', len(loc), peak_amp)


if __name__ == '__main__':
    print("--- symmetric (asym=0) ---", flush=True)
    for d in (5, 10, 15, 20, 25, 30, 35, 40, 45, 50, 55):
        t0 = time.time()
        outcome, npk, amp = run_pair(d, asym=0.0)
        print(f"d={d:5.1f}  {outcome:11s}  peaks={npk}  max X={amp:+.4f}  wall={time.time()-t0:.0f}s", flush=True)

    print("--- slightly asymmetric (asym=0.05) ---", flush=True)
    for d in (15, 25, 35, 45):
        t0 = time.time()
        outcome, npk, amp = run_pair(d, asym=0.05)
        print(f"d={d:5.1f}  {outcome:11s}  peaks={npk}  max X={amp:+.4f}  wall={time.time()-t0:.0f}s", flush=True)
