#!/usr/bin/env python3
"""TEST_34: the control TEST_33 asked for. Identical setup to
loop_two_bumps_test.py (same seeds, same supercritical corner, same
bulk advection) but with the feed-gate kick DISABLED entirely. If the
328-site lattice still locks in and holds without ever coarsening,
that means 1D coarsening is just slow (confirms hypothesis 1). If it
coarsens down from 328 over the same time window instead, that means
TEST_33's periodic feeding was actively arresting the coarsening
(confirms hypothesis 2).
"""
import numpy as np, sys, time, json
sys.path.insert(0, '/home/claude')
from modelg_rosenbrock import ModelG1D as MR

N, L = 4000, 1000.0
FRAC = 1.05
B_CRIT = 30.044

m = MR(A=14.0, B=FRAC * B_CRIT, k1=1.0, k_2r=0.1, k3=1.0, k5=0.9,
       D_G=1.0, D_X=1.0, D_Y=12.0, N=N, L=L, dt=0.002, bc='periodic')

x = np.linspace(0, L, N, endpoint=False)
dx = L / N
k = 2 * np.pi * np.fft.fftfreq(N, d=dx)

BUMP1_X0, BUMP2_X0 = 480.0, 540.0
SEED_HALF = 15.0
bump1 = 0.6 * np.exp(-((x - BUMP1_X0) / SEED_HALF) ** 2)
bump2 = 0.6 * np.exp(-((x - BUMP2_X0) / SEED_HALF) ** 2)
m.pX += bump1 + bump2
rng = np.random.default_rng(3)   # SAME seed as TEST_33 -- identical noise realization
m.pX += 1e-5 * rng.standard_normal(N)
m.pG += 1e-5 * rng.standard_normal(N)
m.pY += 1e-5 * rng.standard_normal(N)

V_LOOP = 15.0
CHECK = 0.5
shift_phase_factor = np.exp(-1j * k * V_LOOP * CHECK)

def advect(field):
    return np.real(np.fft.ifft(np.fft.fft(field) * shift_phase_factor))

def count_local_peaks(field, thresh=0.5):
    above = field > thresh
    if not above.any():
        return 0, []
    idx = np.where(above)[0]
    breaks = np.where(np.diff(idx) > 1)[0]
    runs = np.split(idx, breaks + 1)
    if len(runs) > 1 and runs[0][0] == 0 and runs[-1][-1] == N - 1:
        runs[0] = np.concatenate([runs[-1], runs[0]])
        runs.pop()
    peak_positions = [float(x[r[np.argmax(field[r])]]) for r in runs]
    return len(runs), peak_positions

t = 0.0
history = []
t0 = time.time()

while t < 500.0:
    m.run(CHECK)
    m.pX = advect(m.pX)
    m.pG = advect(m.pG)
    m.pY = advect(m.pY)
    t += CHECK

    # NO feed kick at all -- pure advection + natural reaction-diffusion

    npeaks, peak_positions = count_local_peaks(m.pX, thresh=0.5)
    mean_pX = float(m.pX.mean())
    maxv, minv = float(m.pX.max()), float(m.pX.min())

    history.append((t, mean_pX, maxv, minv, npeaks))
    print(f"t={t:6.1f}  <pX>={mean_pX: 9.5f}  max={maxv:9.3f}  min={minv:9.3f}  npeaks={npeaks}")

    if not np.isfinite(m.pX).all() or np.abs(m.pX).max() > 1e5:
        print("  diverged / blew up"); break

print(f"wall time: {time.time()-t0:.1f}s")
with open('/home/claude/loop_no_feed_history.json', 'w') as f:
    json.dump(history, f)
