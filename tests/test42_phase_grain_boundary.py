#!/usr/bin/env python3
"""TEST_42: a directly phase-controlled version of the defect-dynamics
question from TEST_38/39/40. Instead of wiping patches of an existing
lattice and seeing what grows back (indirect -- we never actually
chose the phase mismatch, only inferred it after the fact), this seeds
TWO regions of the ring directly with a deliberate cosine of the
lattice's own wavelength, offset by a chosen phase shift between them,
and watches what happens at the two junctions where the domains meet
as the pattern grows in from a small-amplitude linear seed to the full
nonlinear lattice.

v2: checkpoints each case every 60 time units (resumable), since the
sandbox can be torn down and rebuilt after a long idle gap and the
first run (v1) lost all progress at t=360-370 when that happened.
"""
import numpy as np, sys, time, json, os
sys.path.insert(0, '/home/claude')
from modelg_rosenbrock import ModelG1D as MR

N, L = 4000, 1000.0
FRAC = 1.05
B_CRIT = 30.044
CHECK = 2.0
T_TOTAL = 2500.0
LAM = 3.05
K = 2 * np.pi / LAM
AMP = 0.01
W = 10.0
CKPT_EVERY = 60.0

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

def smooth_step(x, x0, w):
    return 0.5 * (1.0 + np.tanh((x - x0) / w))

def run_case(name, phase_shift, x1=250.0, x2=750.0, T=T_TOTAL):
    final_path = f'/home/claude/test42_{name}.json'
    ckpt_path = f'/home/claude/test42_{name}_ckpt.npz'
    hist_path = f'/home/claude/test42_{name}_hist.json'

    if os.path.exists(final_path):
        print(f"\n######## {name}: already complete, skipping ########", flush=True)
        return json.load(open(final_path))

    print(f"\n######## {name}: phase_shift={phase_shift:.4f} rad ########", flush=True)
    m = make_model()
    x = np.linspace(0, L, N, endpoint=False)
    t = 0.0
    history = []
    junction_snapshots = []

    if os.path.exists(ckpt_path):
        ck = np.load(ckpt_path)
        m.pG[:] = ck['pG']; m.pX[:] = ck['pX']; m.pY[:] = ck['pY']
        t = float(ck['t'])
        saved = json.load(open(hist_path))
        history = saved['history']
        junction_snapshots = saved['junction_snapshots']
        print(f"  [{name}] resumed from checkpoint at t={t}", flush=True)
    else:
        phase_field = phase_shift * (smooth_step(x, x1, W) - smooth_step(x, x2, W))
        seed = AMP * np.cos(K * x + phase_field)
        m.pX += seed
        rng = np.random.default_rng(3)
        m.pX += 1e-5 * rng.standard_normal(N)
        m.pG += 1e-5 * rng.standard_normal(N)
        m.pY += 1e-5 * rng.standard_normal(N)
        print(f"  [{name}] starting fresh", flush=True)

    t0 = time.time()
    last_ckpt = t
    while t < T:
        m.run(CHECK)
        t += CHECK
        if t % 10 < CHECK:
            npeaks, positions = count_local_peaks(m.pX, x, N)
            history.append((t, npeaks))
            print(f"  [{name}] t={t:7.1f}  npeaks={npeaks}  wall={time.time()-t0:.0f}s", flush=True)
        if t % 100 < CHECK:
            junction_snapshots.append({
                't': t,
                'pX_near_x1': m.pX[int((x1 - 40) / (L / N)):int((x1 + 40) / (L / N))].tolist(),
                'pX_near_x2': m.pX[int((x2 - 40) / (L / N)):int((x2 + 40) / (L / N))].tolist(),
            })
        if t - last_ckpt >= CKPT_EVERY:
            np.savez(ckpt_path, pG=m.pG, pX=m.pX, pY=m.pY, t=t)
            json.dump({'history': history, 'junction_snapshots': junction_snapshots}, open(hist_path, 'w'))
            last_ckpt = t
        if not np.isfinite(m.pX).all():
            print(f"  [{name}] diverged", flush=True)
            break

    npeaks_final, positions_final = count_local_peaks(m.pX, x, N)
    print(f"  [{name}] final npeaks={npeaks_final}, wall={time.time()-t0:.0f}s", flush=True)
    result = dict(name=name, phase_shift=phase_shift, x1=x1, x2=x2,
                  history=history, npeaks_final=npeaks_final,
                  positions_final=positions_final,
                  junction_snapshots=junction_snapshots,
                  final_pX=m.pX.tolist())
    with open(final_path, 'w') as f:
        json.dump(result, f)
    # clean up checkpoint now that this case is fully done
    for p in (ckpt_path, hist_path):
        if os.path.exists(p):
            os.remove(p)
    return result

results = []
results.append(run_case('zero_shift', 0.0))
results.append(run_case('half_lambda', np.pi))
results.append(run_case('quarter_lambda', np.pi / 2))

print("\n======== SUMMARY ========")
for r in results:
    print(f"{r['name']:16s}  phase_shift={r['phase_shift']:.4f}  final_npeaks={r['npeaks_final']}")

with open('/home/claude/test42_summary.json', 'w') as f:
    json.dump([{'name': r['name'], 'phase_shift': r['phase_shift'], 'npeaks_final': r['npeaks_final']} for r in results], f)
print("ALL DONE")
