#!/usr/bin/env python3
"""TEST_53: the "reluctance pickup" idea. Real device sketch: a steel lug
embedded in a rotating quartz ring sweeps past a fixed stator winding,
modulating local reluctance and inducing a voltage pulse at the fixed
pickup -- without the magnetic circuit itself needing to move. This asks
whether the Model G lattice supports that same strategy: instead of a
global traveling SINUSOID (TEST_51/52, which tries to drag the WHOLE
pattern), use a single narrow, localized bump -- the "lug" -- that moves
around the ring at constant speed, and watch FIXED probe points for a
repeatable pulse each time the lug sweeps past, the way a stator coil
would see a repeated induced-voltage blip from a passing rotor pole.

Two things to measure:
  1) Does a passing localized disturbance drag the lattice (best_shift
     tracks the lug), or does it just produce a local, repeatable
     transient while the lattice itself stays pinned (consistent with
     every other forcing test in this project)?
  2) Is the pulse seen at each fixed probe actually clean/repeatable lap
     over lap -- i.e. is there a usable "generator" signal to tap, even
     though the pattern itself never moves?
"""
import numpy as np, sys, time, json, os
sys.path.insert(0, '/home/claude')
from modelg_rosenbrock import ModelG1D as MR

N, L = 4000, 1000.0
FRAC = 1.05
B_CRIT = 30.044
CHECK = 0.2            # finer than other tests, to resolve the pulse shape in time
T_EXTRA = 300.0         # 3 laps, same as TEST_51
CKPT_EVERY = 20.0
AMP_LUG = 0.5           # same forcing scale as every other point-forcing test
LUG_WIDTH = 6.0         # same halfwidth as TEST_43's point force
V_LUG = 10.0            # units/time; lap_time = L/V_LUG = 100 (same as TEST_51/52)

BASELINE_PATH = '/home/claude/test43_baseline.npz'
FINAL_PATH = '/home/claude/test53_result.json'
CKPT_PATH = '/home/claude/test53_ckpt.npz'
HIST_PATH = '/home/claude/test53_hist.json'

def make_model():
    return MR(A=14.0, B=FRAC * B_CRIT, k1=1.0, k_2r=0.1, k3=1.0, k5=0.9,
              D_G=1.0, D_X=1.0, D_Y=12.0, N=N, L=L, dt=0.002, bc='periodic')

def count_local_peaks(field, x, N, thresh=0.5):
    above = field > thresh
    if not above.any():
        return 0, []
    idx = np.where(above)[0]
    breaks = np.where(np.diff(idx) > 1)[0]
    runs = np.split(idx, breaks + 1)
    if len(runs) > 1 and runs[0][0] == 0 and runs[-1][-1] == N - 1:
        runs[0] = np.concatenate([runs[-1], runs[0]])
        runs.pop()
    positions = [float(x[r[np.argmax(field[r])]]) for r in runs]
    return len(runs), positions

def best_shift(a, b, dx):
    fa, fb = np.fft.rfft(a), np.fft.rfft(b)
    corr = np.fft.irfft(fa * np.conj(fb), n=len(a))
    k = np.argmax(corr)
    if k > len(a) // 2:
        k -= len(a)
    return k * dx, float(corr.max() / (np.linalg.norm(a) * np.linalg.norm(b) + 1e-30))

x = np.linspace(0, L, N, endpoint=False)
bl = np.load(BASELINE_PATH)
pG_base, pX_base, pY_base = bl['pG'], bl['pX'], bl['pY']
npeaks0, _ = count_local_peaks(pX_base, x, N)
print(f"baseline loaded: npeaks={npeaks0}", flush=True)

# four fixed pickup points, quarter-spaced around the ring
PROBE_X = [0.0, 250.0, 500.0, 750.0]
PROBE_IDX = [int((px % L) / (L / N)) for px in PROBE_X]

if os.path.exists(FINAL_PATH):
    print("already complete", flush=True)
    sys.exit(0)

m = make_model()
t = 0.0
history = []  # (t, npeaks, best_shift, corr, lug_pos, [probe values])
if os.path.exists(CKPT_PATH):
    ck = np.load(CKPT_PATH)
    m.pG[:] = ck['pG']; m.pX[:] = ck['pX']; m.pY[:] = ck['pY']
    t = float(ck['t'])
    history = json.load(open(HIST_PATH))
    print(f"resumed at t={t}", flush=True)
else:
    m.pG[:] = pG_base; m.pX[:] = pX_base; m.pY[:] = pY_base
    print("starting fresh from baseline", flush=True)

t0 = time.time()
last_ckpt = t
while t < T_EXTRA:
    lug_pos = (V_LUG * t) % L
    d = np.minimum(np.abs(x - lug_pos), L - np.abs(x - lug_pos))  # periodic distance
    bump = AMP_LUG * np.exp(-(d / LUG_WIDTH) ** 2)
    m.pX += bump * CHECK
    m.run(CHECK)
    t += CHECK
    npeaks, _ = count_local_peaks(m.pX, x, N)
    shift, corr = best_shift(pX_base, m.pX, L / N)
    probes = [float(m.pX[i]) for i in PROBE_IDX]
    history.append((t, npeaks, shift, corr, lug_pos, probes))
    if t % 20 < CHECK:
        print(f"t={t:7.1f} npeaks={npeaks} best_shift={shift:7.2f} corr={corr:.3f} "
              f"lug_pos={lug_pos:7.2f} probes={[f'{p:.3f}' for p in probes]} "
              f"wall={time.time()-t0:.0f}s", flush=True)
    if t - last_ckpt >= CKPT_EVERY:
        np.savez(CKPT_PATH, pG=m.pG, pX=m.pX, pY=m.pY, t=t)
        json.dump(history, open(HIST_PATH, 'w'))
        last_ckpt = t
    if not np.isfinite(m.pX).all():
        print("diverged", flush=True)
        break

npeaks_f, _ = count_local_peaks(m.pX, x, N)
result = dict(amp_lug=AMP_LUG, lug_width=LUG_WIDTH, v_phase=V_LUG,
              probe_x=PROBE_X, npeaks_final=npeaks_f, history=history,
              final_pX=m.pX.tolist())
with open(FINAL_PATH, 'w') as f:
    json.dump(result, f)
for p in (CKPT_PATH, HIST_PATH):
    if os.path.exists(p):
        os.remove(p)
print(f"DONE npeaks={npeaks_f}", flush=True)
