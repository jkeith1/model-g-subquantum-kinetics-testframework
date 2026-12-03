#!/usr/bin/env python3
"""TEST_37: the lattice as a direct test case for the subquantum kinetics
question. TEST_28 proved any EXACTLY static Model G state has zero net
phi_X. TEST_33/34's lattice locked in (peak count frozen at 328) and sat
at a NONZERO mean (-0.01061) for 400 time units without visibly shrinking
-- unlike TEST_27's 3D case, where the mean was still visibly relaxing
toward zero as it approached its single-survivor static state. Two
explanations: (1) this lattice was advected the whole time, and rigid
translation is exempt from the static-state theorem, so no tension; or
(2) "locked in peak count" isn't the same as "truly static" -- it could
still be relaxing on a much slower timescale than peak-count changes
show. This settles it: run the IDENTICAL lattice-forming setup with NO
advection at all, for much longer, and watch the mean directly.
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
BUMP1_X0, BUMP2_X0 = 480.0, 540.0
SEED_HALF = 15.0
bump1 = 0.6 * np.exp(-((x - BUMP1_X0) / SEED_HALF) ** 2)
bump2 = 0.6 * np.exp(-((x - BUMP2_X0) / SEED_HALF) ** 2)
m.pX += bump1 + bump2
rng = np.random.default_rng(3)
m.pX += 1e-5 * rng.standard_normal(N)
m.pG += 1e-5 * rng.standard_normal(N)
m.pY += 1e-5 * rng.standard_normal(N)

def count_local_peaks(field, thresh=0.5):
    above = field > thresh
    if not above.any():
        return 0
    idx = np.where(above)[0]
    breaks = np.where(np.diff(idx) > 1)[0]
    runs = np.split(idx, breaks + 1)
    if len(runs) > 1 and runs[0][0] == 0 and runs[-1][-1] == N - 1:
        runs[0] = np.concatenate([runs[-1], runs[0]])
        runs.pop()
    return len(runs)

CHECK = 2.0
t = 0.0
t0 = time.time()
history = []
T_TOTAL = 3000.0

while t < T_TOTAL:
    m.run(CHECK)   # NO advection -- pure reaction-diffusion only
    t += CHECK
    mean_pX = float(m.pX.mean())
    maxv, minv = float(m.pX.max()), float(m.pX.min())
    if t % 20 < CHECK:
        npeaks = count_local_peaks(m.pX)
        history.append((t, mean_pX, maxv, minv, npeaks))
        print(f"t={t:7.1f}  <pX>={mean_pX: .6f}  max={maxv:8.3f}  min={minv:9.3f}  npeaks={npeaks}", flush=True)
    if not np.isfinite(m.pX).all():
        print("diverged"); break

print(f"wall time: {time.time()-t0:.1f}s")
with open('/home/claude/lattice_mass_longrun.json', 'w') as f:
    json.dump(history, f)
