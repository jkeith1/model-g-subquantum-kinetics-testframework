#!/usr/bin/env python3
"""TEST_43: "playing the lattice." TEST_34 showed that single-sign
feed-gate kicks do nothing to the self-sustaining lattice (fed vs
unfed outcomes were identical). But those kicks were small, synced to
the lattice's own peak crossings, and all the same sign. This asks a
different question: what happens if you keep pushing one fixed point
on the ring back and forth -- alternating positive and negative,
continuously, like plucking a string or striking a drum at one spot --
once the lattice is already locked? Does the disturbance propagate
away as a traveling wave, stay localized and get absorbed (like a
wound healing), or build up into something that disrupts the lattice
if it can't heal between pushes?

Build the lattice once, then branch into several forcing PERIODS
(how fast the push alternates sign) from that identical locked state,
and track (a) total peak count over time, (b) amplitude at the forcing
site and at increasing distances away (to catch wave propagation via
phase lag), (c) periodic full-field snapshots.
"""
import numpy as np, sys, time, json, os
sys.path.insert(0, '/home/claude')
from modelg_rosenbrock import ModelG1D as MR

N, L = 4000, 1000.0
FRAC = 1.05
B_CRIT = 30.044
CHECK = 0.5           # fine enough to resolve the fastest forcing period (T_F=10)
T_LOCK = 200.0
T_EXTRA = 500.0
CKPT_EVERY = 60.0
X0_FORCE = 500.0       # forcing site, ring midpoint
FORCE_HALFWIDTH = 8.0
AMP = 0.5              # push amplitude, same scale as earlier successful kicks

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

if os.path.exists(BASELINE_PATH):
    bl = np.load(BASELINE_PATH)
    pG_base, pX_base, pY_base = bl['pG'], bl['pX'], bl['pY']
    print("loaded existing baseline locked lattice", flush=True)
else:
    print("building baseline locked lattice", flush=True)
    m = make_model()
    BUMP1_X0, BUMP2_X0 = 480.0, 540.0
    SEED_HALF = 15.0
    bump1 = 0.6 * np.exp(-((x - BUMP1_X0) / SEED_HALF) ** 2)
    bump2 = 0.6 * np.exp(-((x - BUMP2_X0) / SEED_HALF) ** 2)
    m.pX += bump1 + bump2
    rng = np.random.default_rng(3)
    m.pX += 1e-5 * rng.standard_normal(N)
    m.pG += 1e-5 * rng.standard_normal(N)
    m.pY += 1e-5 * rng.standard_normal(N)
    t = 0.0
    while t < T_LOCK:
        m.run(CHECK)
        t += CHECK
    npeaks0, _ = count_local_peaks(m.pX, x, N)
    print(f"  locked: npeaks={npeaks0}", flush=True)
    pG_base, pX_base, pY_base = m.pG.copy(), m.pX.copy(), m.pY.copy()
    np.savez(BASELINE_PATH, pG=pG_base, pX=pX_base, pY=pY_base)

force_profile = np.exp(-((x - X0_FORCE) / FORCE_HALFWIDTH) ** 2)
probe_offsets = [0.0, 30.0, 60.0, 120.0, 250.0]  # distance from forcing site
probe_idx = [int(((X0_FORCE + off) % L) / (L / N)) for off in probe_offsets]

def run_case(name, T_F):
    final_path = f'/home/claude/test43_{name}.json'
    ckpt_path = f'/home/claude/test43_{name}_ckpt.npz'
    hist_path = f'/home/claude/test43_{name}_hist.json'

    if os.path.exists(final_path):
        print(f"\n######## {name}: already complete, skipping ########", flush=True)
        return

    print(f"\n######## {name}: forcing period T_F={T_F} ########", flush=True)
    m = make_model()
    t = 0.0
    history = []        # (t, npeaks, [probe values])
    snapshots = []

    if os.path.exists(ckpt_path):
        ck = np.load(ckpt_path)
        m.pG[:] = ck['pG']; m.pX[:] = ck['pX']; m.pY[:] = ck['pY']
        t = float(ck['t'])
        saved = json.load(open(hist_path))
        history = saved['history']
        snapshots = saved['snapshots']
        print(f"  [{name}] resumed from checkpoint at t={t}", flush=True)
    else:
        m.pG[:] = pG_base; m.pX[:] = pX_base; m.pY[:] = pY_base
        print(f"  [{name}] starting fresh from baseline", flush=True)

    t0 = time.time()
    last_ckpt = t
    omega = 2 * np.pi / T_F
    while t < T_EXTRA:
        # inject forcing as a rate term over this CHECK window (explicit, before integrating)
        m.pX += AMP * np.sin(omega * t) * force_profile * CHECK
        m.run(CHECK)
        t += CHECK
        if t % 5 < CHECK:
            npeaks, _ = count_local_peaks(m.pX, x, N)
            probes = [float(m.pX[i]) for i in probe_idx]
            history.append((t, npeaks, probes))
        if t % 20 < CHECK:
            print(f"  [{name}] t={t:7.1f}  npeaks={npeaks}  probes={[f'{p:.3f}' for p in probes]}  wall={time.time()-t0:.0f}s", flush=True)
        if t % 50 < CHECK:
            snapshots.append({'t': t, 'pX': m.pX[::4].tolist()})  # decimated snapshot
        if t - last_ckpt >= CKPT_EVERY:
            np.savez(ckpt_path, pG=m.pG, pX=m.pX, pY=m.pY, t=t)
            json.dump({'history': history, 'snapshots': snapshots}, open(hist_path, 'w'))
            last_ckpt = t
        if not np.isfinite(m.pX).all():
            print(f"  [{name}] diverged", flush=True)
            break

    npeaks_f, positions_f = count_local_peaks(m.pX, x, N)
    print(f"  [{name}] final npeaks={npeaks_f}, wall={time.time()-t0:.0f}s", flush=True)
    result = dict(name=name, T_F=T_F, npeaks_final=npeaks_f, positions_final=positions_f,
                  history=history, snapshots=snapshots, final_pX=m.pX.tolist())
    with open(final_path, 'w') as f:
        json.dump(result, f)
    for p in (ckpt_path, hist_path):
        if os.path.exists(p):
            os.remove(p)

for T_F in [10.0, 30.0, 80.0]:
    run_case(f'TF{int(T_F)}', T_F)

print("\nALL DONE")
