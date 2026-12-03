#!/usr/bin/env python3
"""TEST_55: oscillating load, not steady load. TEST_54 drew a constant
amount of energy every pass (DC-style load). This asks what happens if
the load strength itself cycles slowly -- peaks and dips rhythmically --
while the lug keeps lapping the ring at its normal (much faster) rate,
so the two periods are deliberately mismatched (lap=100 time units,
load cycle=250 time units -- not a clean multiple of each other, to
avoid accidentally locking them together).

Question: does the extracted-energy signal just track the load envelope
smoothly (kappa(t) up -> more drawn, kappa(t) down -> less drawn, nothing
else happens), or does the mismatch between the fast lap and the slow
load cycle create any beating, resonance, or build-up in how the
lattice responds -- and does cycling the load (vs TEST_54's constant
load) change whether/how fast the pattern degrades?
"""
import numpy as np, sys, time, json, os
sys.path.insert(0, '/home/claude')
from modelg_rosenbrock import ModelG1D as MR

N, L = 4000, 1000.0
FRAC = 1.05
B_CRIT = 30.044
CHECK = 0.2
T_EXTRA = 750.0        # 3 full load cycles (250 each), 7.5 laps
CKPT_EVERY = 20.0
LUG_WIDTH = 6.0
V_LUG = 10.0            # lap_time = 100
KAPPA0 = 0.15           # matches TEST_54's "medium" load
LOAD_DEPTH = 0.9        # swings from 0.1x to 1.9x of KAPPA0
LOAD_PERIOD = 250.0     # deliberately not a clean multiple of lap_time=100

BASELINE_PATH = '/home/claude/test43_baseline.npz'
FINAL_PATH = '/home/claude/test55_result.json'
CKPT_PATH = '/home/claude/test55_ckpt.npz'
HIST_PATH = '/home/claude/test55_hist.json'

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

x = np.linspace(0, L, N, endpoint=False)
bl = np.load(BASELINE_PATH)
pG_base, pX_base, pY_base = bl['pG'], bl['pX'], bl['pY']
npeaks0, _ = count_local_peaks(pX_base, x, N)
print(f"baseline loaded: npeaks={npeaks0}", flush=True)

if os.path.exists(FINAL_PATH):
    print("already complete", flush=True)
    sys.exit(0)

m = make_model()
t = 0.0
history = []  # (t, npeaks, kappa_now, extracted_this_check, cumulative, lug_pos)
cumulative = 0.0
if os.path.exists(CKPT_PATH):
    ck = np.load(CKPT_PATH)
    m.pG[:] = ck['pG']; m.pX[:] = ck['pX']; m.pY[:] = ck['pY']
    t = float(ck['t'])
    saved = json.load(open(HIST_PATH))
    history = saved['history']; cumulative = saved['cumulative']
    print(f"resumed at t={t}", flush=True)
else:
    m.pG[:] = pG_base; m.pX[:] = pX_base; m.pY[:] = pY_base
    print("starting fresh from baseline", flush=True)

t0 = time.time()
last_ckpt = t
while t < T_EXTRA:
    lug_pos = (V_LUG * t) % L
    d = np.minimum(np.abs(x - lug_pos), L - np.abs(x - lug_pos))
    mask = np.exp(-(d / LUG_WIDTH) ** 2)
    kappa_now = KAPPA0 * (1.0 + LOAD_DEPTH * np.sin(2 * np.pi * t / LOAD_PERIOD))
    removed = kappa_now * mask * m.pX
    extracted = float(np.sum(removed * removed) * (L / N) * CHECK)
    m.pX -= removed * CHECK
    m.run(CHECK)
    t += CHECK
    cumulative += extracted
    if t % 2 < CHECK:
        npeaks, _ = count_local_peaks(m.pX, x, N)
        history.append((t, npeaks, kappa_now, extracted, cumulative, lug_pos))
    if t % 25 < CHECK:
        print(f"t={t:7.1f} npeaks={npeaks} kappa={kappa_now:.3f} extracted/step={extracted:.4f} "
              f"cumulative={cumulative:.2f} lug_pos={lug_pos:7.2f} wall={time.time()-t0:.0f}s", flush=True)
    if t - last_ckpt >= CKPT_EVERY:
        np.savez(CKPT_PATH, pG=m.pG, pX=m.pX, pY=m.pY, t=t)
        json.dump({'history': history, 'cumulative': cumulative}, open(HIST_PATH, 'w'))
        last_ckpt = t
    if not np.isfinite(m.pX).all():
        print(f"DIVERGED at t={t}", flush=True)
        break

npeaks_f, _ = count_local_peaks(m.pX, x, N)
result = dict(kappa0=KAPPA0, load_depth=LOAD_DEPTH, load_period=LOAD_PERIOD,
              v_phase=V_LUG, npeaks_final=npeaks_f, cumulative_extracted=cumulative,
              history=history, final_pX=m.pX.tolist())
with open(FINAL_PATH, 'w') as f:
    json.dump(result, f)
for p in (CKPT_PATH, HIST_PATH):
    if os.path.exists(p):
        os.remove(p)
print(f"DONE npeaks={npeaks_f} cumulative_extracted={cumulative:.2f}", flush=True)
