#!/usr/bin/env python3
"""TEST_54: the generator-LOAD question. TEST_53 asked what a passing
"lug" induces at a fixed pickup (energy going IN). This asks the real
engineering question: can you actually draw energy OUT of the
self-sustaining lattice through a moving tap, the way a stator coil
loads a real generator -- and if so, does the lattice heal the loss as
it moves on (consistent with every self-healing result in this
project), or does repeated tapping lap after lap visibly erode it?

Mechanism: a localized damping/load term, moving around the ring like
the lug, that REMOVES amplitude proportional to the local field
strength (a resistive-load analog: power drawn ~ coupling * field),
instead of adding forcing. Three load strengths (light/medium/heavy).
Track per-pass "energy extracted" (sum of what was removed), total
cumulative extraction, npeaks, and the field shape, across multiple
laps, to see whether output per pass is steady (usable generator) or
decaying (the structure "fighting back" against being drained) and
whether peaks are lost at the higher loads.
"""
import numpy as np, sys, time, json, os
sys.path.insert(0, '/home/claude')
from modelg_rosenbrock import ModelG1D as MR

N, L = 4000, 1000.0
FRAC = 1.05
B_CRIT = 30.044
CHECK = 0.2
T_EXTRA = 300.0        # 3 laps
CKPT_EVERY = 20.0
LUG_WIDTH = 6.0
V_LUG = 10.0            # lap_time = 100

BASELINE_PATH = '/home/claude/test43_baseline.npz'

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

def run_case(name, kappa):
    final_path = f'/home/claude/test54_{name}.json'
    ckpt_path = f'/home/claude/test54_{name}_ckpt.npz'
    hist_path = f'/home/claude/test54_{name}_hist.json'
    if os.path.exists(final_path):
        print(f"[{name}] already complete, skipping", flush=True)
        return

    print(f"\n######## {name}: KAPPA={kappa} (load strength) ########", flush=True)
    m = make_model()
    t = 0.0
    history = []  # (t, npeaks, extracted_this_check, cumulative_extracted, lug_pos, probe_pX)
    cumulative = 0.0
    if os.path.exists(ckpt_path):
        ck = np.load(ckpt_path)
        m.pG[:] = ck['pG']; m.pX[:] = ck['pX']; m.pY[:] = ck['pY']
        t = float(ck['t'])
        saved = json.load(open(hist_path))
        history = saved['history']; cumulative = saved['cumulative']
        print(f"  [{name}] resumed at t={t}", flush=True)
    else:
        m.pG[:] = pG_base; m.pX[:] = pX_base; m.pY[:] = pY_base
        print(f"  [{name}] starting fresh from baseline", flush=True)

    t0 = time.time()
    last_ckpt = t
    while t < T_EXTRA:
        lug_pos = (V_LUG * t) % L
        d = np.minimum(np.abs(x - lug_pos), L - np.abs(x - lug_pos))
        mask = np.exp(-(d / LUG_WIDTH) ** 2)
        removed = kappa * mask * m.pX          # load draws current proportional to field
        extracted = float(np.sum(removed * removed) * (L / N) * CHECK)  # power-like, I^2-style
        m.pX -= removed * CHECK
        m.run(CHECK)
        t += CHECK
        cumulative += extracted
        if t % 2 < CHECK:
            npeaks, _ = count_local_peaks(m.pX, x, N)
            probe_val = float(m.pX[int(lug_pos / (L / N))])
            history.append((t, npeaks, extracted, cumulative, lug_pos, probe_val))
        if t % 20 < CHECK:
            print(f"  [{name}] t={t:7.1f} npeaks={npeaks} extracted/step={extracted:.4f} "
                  f"cumulative={cumulative:.2f} lug_pos={lug_pos:7.2f} wall={time.time()-t0:.0f}s", flush=True)
        if t - last_ckpt >= CKPT_EVERY:
            np.savez(ckpt_path, pG=m.pG, pX=m.pX, pY=m.pY, t=t)
            json.dump({'history': history, 'cumulative': cumulative}, open(hist_path, 'w'))
            last_ckpt = t
        if not np.isfinite(m.pX).all():
            print(f"  [{name}] DIVERGED at t={t}", flush=True)
            break

    npeaks_f, _ = count_local_peaks(m.pX, x, N)
    result = dict(name=name, kappa=kappa, v_phase=V_LUG, npeaks_final=npeaks_f,
                  cumulative_extracted=cumulative, history=history, final_pX=m.pX.tolist())
    with open(final_path, 'w') as f:
        json.dump(result, f)
    for p in (ckpt_path, hist_path):
        if os.path.exists(p):
            os.remove(p)
    print(f"  [{name}] DONE npeaks={npeaks_f} cumulative_extracted={cumulative:.2f}", flush=True)

for name, kappa in [('light', 0.05), ('medium', 0.15), ('heavy', 0.4)]:
    run_case(name, kappa)

print("\nALL DONE")
