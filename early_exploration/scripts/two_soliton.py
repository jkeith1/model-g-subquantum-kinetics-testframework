#!/usr/bin/env python3
"""Place two copies of the isolated single soliton (single_pos_isolated.npz)
at separation d, evolve, and track both peak positions over time to see
whether the gap drifts toward a preferred spacing, grows, or stays fixed."""
import numpy as np, sys, time
sys.path.insert(0, '/home/claude')
from modelg_rosenbrock import ModelG1D as MR

d_sep = float(sys.argv[1])
T = float(sys.argv[2])
report_every = float(sys.argv[3]) if len(sys.argv) > 3 else 20.0

tpl = np.load('single_pos_isolated.npz')
L, N, dx = float(tpl['L']), int(tpl['N']), float(tpl['dx'])
bc, frac, k2r = float(tpl['bc']), float(tpl['frac']), float(tpl['k_2r'])
pG0, pX0, pY0 = tpl['pG'], tpl['pX'], tpl['pY']   # peak sits at N//2

half = int(round((d_sep / 2) / dx))
shift_a = N // 2 - half
shift_b = N // 2 + half

def place(field):
    a = np.roll(field, shift_a - N // 2)
    b = np.roll(field, shift_b - N // 2)
    return a + b   # tails are tiny (e-fold ~5.5 units) at these separations; linear sum is a fine seed

m = MR(A=0.5, k1=1.0, k_2r=k2r, k3=1.0, k5=1.0, D_G=1.0, D_X=1.0, D_Y=50.0,
       N=N, L=L, dt=0.01, bc='periodic', B=frac * bc)
m.pG[:] = place(pG0); m.pX[:] = place(pX0); m.pY[:] = place(pY0)

x = m.xg
t = 0.0
t0 = time.time()
print(f"d0={d_sep}  N={N} L={L}", flush=True)
while t < T:
    m.run(report_every)
    t += report_every
    pX = m.pX
    # find the two tallest well-separated local maxima
    loc = np.where((pX[1:-1] > pX[:-2]) & (pX[1:-1] > pX[2:]) & (pX[1:-1] > 0.3))[0] + 1
    if len(loc) < 2:
        print(f"t={t:7.1f}  <2 peaks found (merged or decayed), peaks={len(loc)}", flush=True)
        if len(loc) == 0 or float(pX.max()) < 1e-6:
            print("DECAYED/MERGED"); break
        continue
    amps = pX[loc]
    top2 = loc[np.argsort(amps)[-2:]]
    top2 = np.sort(top2)
    gap = (top2[1] - top2[0]) * dx
    gap = min(gap, L - gap)  # periodic wraparound
    print(f"t={t:7.1f}  peaks at x={top2[0]*dx:7.2f},{top2[1]*dx:7.2f}  "
          f"gap={gap:7.3f}  amps={pX[top2[0]]:.4f},{pX[top2[1]]:.4f}  "
          f"wall={time.time()-t0:.0f}s", flush=True)
    if not np.isfinite(pX).all():
        print("diverged"); break
