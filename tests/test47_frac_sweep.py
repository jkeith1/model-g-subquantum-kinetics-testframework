#!/usr/bin/env python3
"""TEST_47: step out of the standard corner. Every test so far has used
FRAC=1.05 (5% past the Turing threshold) -- a deliberate choice for a
clean single-wavelength lock, but untested for whether it's WHY TEST_42
found phase mismatch always heals with zero defects. Push deeper
supercritical (wider band of simultaneously-unstable wavenumbers) and
see if persistent defects / multi-wavelength competition appear."""
import numpy as np, sys, time, json, os
sys.path.insert(0, '/home/claude')
from modelg_rosenbrock import ModelG1D as MR

B_CRIT = 30.044
N, L = 4000, 1000.0
T_LOCK = 200.0
CHECK = 1.0
CKPT_EVERY = 30.0

def make_model(FRAC):
    return MR(A=14.0, B=FRAC*B_CRIT, k1=1.0, k_2r=0.1, k3=1.0, k5=0.9,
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

def run_frac(FRAC):
    name = f"frac{FRAC}".replace('.', 'p')
    final_path = f'/home/claude/test47_{name}.json'
    ckpt_path = f'/home/claude/test47_{name}_ckpt.npz'
    hist_path = f'/home/claude/test47_{name}_hist.json'
    if os.path.exists(final_path):
        print(f"[{name}] already complete, skipping", flush=True)
        return
    x = np.linspace(0, L, N, endpoint=False)
    m = make_model(FRAC)
    t = 0.0
    history = []
    if os.path.exists(ckpt_path):
        ck = np.load(ckpt_path)
        m.pG[:] = ck['pG']; m.pX[:] = ck['pX']; m.pY[:] = ck['pY']
        t = float(ck['t'])
        history = json.load(open(hist_path))
        print(f"[{name}] resumed at t={t}", flush=True)
    else:
        bump1_x0, bump2_x0 = L*0.48, L*0.54
        seed_half = 15.0
        bump1 = 0.6*np.exp(-((x-bump1_x0)/seed_half)**2)
        bump2 = 0.6*np.exp(-((x-bump2_x0)/seed_half)**2)
        m.pX += bump1 + bump2
        rng = np.random.default_rng(3)
        m.pX += 1e-5*rng.standard_normal(N)
        m.pG += 1e-5*rng.standard_normal(N)
        m.pY += 1e-5*rng.standard_normal(N)
        print(f"[{name}] starting fresh, FRAC={FRAC}", flush=True)
    t0 = time.time()
    last_ckpt = t
    while t < T_LOCK:
        m.run(CHECK)
        t += CHECK
        if t % 10 < CHECK:
            npeaks, positions = count_local_peaks(m.pX, x, N)
            spacings = np.diff(sorted(positions)) if npeaks > 1 else []
            spac_std = float(np.std(spacings)) if len(spacings) else 0.0
            spac_mean = float(np.mean(spacings)) if len(spacings) else 0.0
            amp = float(m.pX.max() - m.pX.min())
            history.append((t, npeaks, spac_mean, spac_std, amp))
            print(f"[{name}] t={t:6.1f} npeaks={npeaks} spac_mean={spac_mean:.3f} "
                  f"spac_std={spac_std:.3f} amp={amp:.3f} wall={time.time()-t0:.0f}s", flush=True)
        if t - last_ckpt >= CKPT_EVERY:
            np.savez(ckpt_path, pG=m.pG, pX=m.pX, pY=m.pY, t=t)
            json.dump(history, open(hist_path, 'w'))
            last_ckpt = t
    npeaks_f, pos_f = count_local_peaks(m.pX, x, N)
    spacings_f = np.diff(sorted(pos_f)) if npeaks_f > 1 else []
    result = dict(FRAC=FRAC, npeaks_final=npeaks_f,
                  spacings_final=list(spacings_f),
                  history=history, final_pX=m.pX.tolist(), x=x.tolist())
    with open(final_path, 'w') as f:
        json.dump(result, f)
    for p in (ckpt_path, hist_path):
        if os.path.exists(p):
            os.remove(p)
    print(f"[{name}] DONE npeaks={npeaks_f}", flush=True)

for FRAC in [1.2, 1.5, 2.0, 3.0, 5.0]:
    run_frac(FRAC)

print("ALL DONE")
