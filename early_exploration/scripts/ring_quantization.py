#!/usr/bin/env python3
"""Does a closed ring (true periodic domain, circumference = C) force a
preferred number/spacing of solitons, given the equilibrium spacing (62.5)
found in TEST_12 on an open line?

Builds each ring from the isolated single-soliton template (TEST_12),
placing n copies at specified arc positions (not necessarily symmetric),
and tracks every peak position over time -- same observable as TEST_12,
just on a genuinely small ring where both neighbor-distances matter."""
import numpy as np, sys, time
sys.path.insert(0, '/home/claude')
from modelg_rosenbrock import ModelG1D as MR

tpl = np.load('single_pos_isolated.npz')
L_old, N_old, dx = float(tpl['L']), int(tpl['N']), float(tpl['dx'])
bc, frac, k2r = float(tpl['bc']), float(tpl['frac']), float(tpl['k_2r'])
mid_old = N_old // 2
HW = 180  # index half-width (45 / dx = 180), matches TEST_12 isolation window
unit = {f: tpl[f][mid_old - HW: mid_old + HW + 1].copy() for f in ('pG', 'pX', 'pY')}

def build_ring(C, positions, dt=0.01):
    N = int(round(C / dx))
    m = MR(A=0.5, k1=1.0, k_2r=k2r, k3=1.0, k5=1.0, D_G=1.0, D_X=1.0, D_Y=50.0,
           N=N, L=C, dt=dt, bc='periodic', B=frac * bc)
    for f in ('pG', 'pX', 'pY'):
        field = np.zeros(N)
        for p in positions:
            center = int(round(p / dx)) % N
            idx = (center - HW + np.arange(2 * HW + 1)) % N
            np.add.at(field, idx, unit[f])
        getattr(m, f)[:] = field
    return m

def peaks(m, thr=0.3):
    pX = m.pX
    loc = np.where((pX > np.roll(pX, 1)) & (pX > np.roll(pX, -1)) & (pX > thr))[0]
    return sorted(loc.tolist())

def arcs(peak_idx, N):
    x = sorted(i * dx for i in peak_idx)
    C = N * dx
    return [((x[(i + 1) % len(x)] - x[i]) % C) for i in range(len(x))]

def run_label(label, C, positions, T, report_every=25.0):
    m = build_ring(C, positions)
    N = m.N
    t = 0.0
    t0 = time.time()
    print(f"\n=== {label}  C={C}  N={N} ===", flush=True)
    while t < T:
        m.run(report_every)
        t += report_every
        pk = peaks(m)
        if len(pk) == 0 or float(m.pX.max()) < 1e-6:
            print(f"t={t:7.1f}  DECAYED"); return
        a = arcs(pk, N)
        astr = ", ".join(f"{v:.2f}" for v in a)
        amps = ", ".join(f"{m.pX[i]:.3f}" for i in pk)
        print(f"t={t:7.1f}  n={len(pk)}  arcs=[{astr}]  amps=[{amps}]  "
              f"wall={time.time()-t0:.0f}s", flush=True)
        if not np.isfinite(m.pX).all():
            print("diverged"); return

if __name__ == '__main__':
    which = sys.argv[1]
    T = float(sys.argv[2]) if len(sys.argv) > 2 else 400.0
    if which == 'A1':
        run_label('A1: n=1, C=62.5 (native spacing)', 62.5, [0.0], T)
    elif which == 'A2':
        run_label('A2: n=2, C=125 (2x native, symmetric)', 125.0, [0.0, 62.5], T)
    elif which == 'A3':
        run_label('A3: n=3, C=187.5 (3x native, symmetric)', 187.5, [0.0, 62.5, 125.0], T)
    elif which == 'B1':
        run_label('B1: n=2, C=125, ASYMMETRIC seed (45/80)', 125.0, [0.0, 45.0], T)
    elif which == 'B3':
        run_label('B3: n=2, C=100, symmetric (50/50), below open-line equilibrium', 100.0, [0.0, 50.0], T)
    elif which == 'B4':
        run_label('B4: n=2, C=150, symmetric (75/75), beyond measurable force', 150.0, [0.0, 75.0], T)
    else:
        print('unknown test', which)
