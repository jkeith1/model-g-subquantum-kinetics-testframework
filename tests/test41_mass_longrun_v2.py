#!/usr/bin/env python3
"""TEST_41: push TEST_37 much further. TEST_37 ran the locked lattice
with zero advection for ~2080 time units and found the mean pX flatten
at -0.010624 to 6 decimals -- but min/max were STILL drifting at the
3rd decimal (max: 7.176->7.175, min: -11.829->-11.816 over that span).
"Looks frozen to 6 decimals" is not the same claim as "has actually
stopped," so this reruns the identical setup for much longer (target
12000 time units, checkpointed every 500 so it can be resumed/extended
and so partial progress survives if interrupted), at higher output
precision (8 decimals on the mean, not 6), specifically to see whether
the residual drift in mean/max/min is genuinely decaying toward a
fixed point (consistent with TEST_28's theorem on a longer timescale
than TEST_37 could show) or has itself stopped changing (a real
counterexample-shaped result).
"""
import numpy as np, sys, time, json
sys.path.insert(0, '/home/claude')
from modelg_rosenbrock import ModelG1D as MR

N, L = 4000, 1000.0
FRAC = 1.05
B_CRIT = 30.044
CKPT_PATH = '/home/claude/test41_checkpoint.npz'
HIST_PATH = '/home/claude/test41_history.json'
T_TOTAL = 12000.0
CHECK = 2.0

def make_model():
    return MR(A=14.0, B=FRAC * B_CRIT, k1=1.0, k_2r=0.1, k3=1.0, k5=0.9,
              D_G=1.0, D_X=1.0, D_Y=12.0, N=N, L=L, dt=0.002, bc='periodic')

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

m = make_model()
x = np.linspace(0, L, N, endpoint=False)
t = 0.0
history = []

if __import__('os').path.exists(CKPT_PATH):
    ck = np.load(CKPT_PATH)
    m.pG[:] = ck['pG']; m.pX[:] = ck['pX']; m.pY[:] = ck['pY']
    t = float(ck['t'])
    history = json.load(open(HIST_PATH))
    print(f"resumed from checkpoint at t={t}", flush=True)
else:
    BUMP1_X0, BUMP2_X0 = 480.0, 540.0
    SEED_HALF = 15.0
    bump1 = 0.6 * np.exp(-((x - BUMP1_X0) / SEED_HALF) ** 2)
    bump2 = 0.6 * np.exp(-((x - BUMP2_X0) / SEED_HALF) ** 2)
    m.pX += bump1 + bump2
    rng = np.random.default_rng(3)
    m.pX += 1e-5 * rng.standard_normal(N)
    m.pG += 1e-5 * rng.standard_normal(N)
    m.pY += 1e-5 * rng.standard_normal(N)
    print("starting fresh", flush=True)

t0 = time.time()
last_ckpt = t
while t < T_TOTAL:
    m.run(CHECK)
    t += CHECK
    mean_pX = float(m.pX.mean())
    maxv, minv = float(m.pX.max()), float(m.pX.min())
    if t % 20 < CHECK:
        npeaks = count_local_peaks(m.pX)
        history.append((t, mean_pX, maxv, minv, npeaks))
        print(f"t={t:8.1f}  <pX>={mean_pX: .8f}  max={maxv:9.5f}  min={minv:10.5f}  npeaks={npeaks}  wall={time.time()-t0:.0f}s", flush=True)
    if t - last_ckpt >= 60.0:
        np.savez(CKPT_PATH, pG=m.pG, pX=m.pX, pY=m.pY, t=t)
        json.dump(history, open(HIST_PATH, 'w'))
        last_ckpt = t
        print(f"  [checkpoint saved at t={t}]", flush=True)
    if not np.isfinite(m.pX).all():
        print("diverged", flush=True)
        break

np.savez(CKPT_PATH, pG=m.pG, pX=m.pX, pY=m.pY, t=t)
json.dump(history, open(HIST_PATH, 'w'))
print(f"DONE at t={t}, wall time: {time.time()-t0:.1f}s", flush=True)
