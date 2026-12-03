#!/usr/bin/env python3
"""TEST_44: LaViolette's subquantum kinetics claims matter is
autocatalytic -- "matter begets matter," the more you have, the more
it attracts. Model G's X^2Y term IS autocatalytic in form, so this is
directly testable: take the locked lattice, boost ONE peak's mass well
above baseline (a stand-in for "dropping a real particle" into the
lattice), and watch what happens over time.

Two possible outcomes:
  (a) dissipation: the excess mass spreads/decays, that peak relaxes
      back to the lattice's normal amplitude, neighbors unaffected --
      no attraction, just damping (consistent with TEST_34/36/43,
      where the lattice resisted or absorbed every perturbation tried
      so far).
  (b) accretion: the boosted peak's excess mass is sustained or grows
      further, and/or neighboring peaks visibly LOSE amplitude/mass as
      if being drawn toward the boosted site -- the Model-G-native
      signature of "matter attracts matter."

Three boost sizes (1x, 2x, 4x extra local mass) from the identical
locked baseline, tracking: amplitude of the boosted peak, amplitude of
its immediate neighbors (ring 1) and next-nearest neighbors (ring 2),
total mass in a window around the boost site vs. total domain mass,
and global peak count.
"""
import numpy as np, sys, time, json, os
sys.path.insert(0, '/home/claude')
from modelg_rosenbrock import ModelG1D as MR

N, L = 4000, 1000.0
FRAC = 1.05
B_CRIT = 30.044
CHECK = 1.0
T_EXTRA = 600.0
CKPT_EVERY = 60.0
X0_BOOST = 500.0
BOOST_HALFWIDTH = 4.0   # narrower than a lattice period (~3.05) -- sits on one peak
BASELINE_PATH = '/home/claude/test44_baseline.npz'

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
    print("loaded existing baseline", flush=True)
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
    while t < 200.0:
        m.run(CHECK)
        t += CHECK
    npeaks0, pos0 = count_local_peaks(m.pX, x, N)
    print(f"  locked: npeaks={npeaks0}", flush=True)
    pG_base, pX_base, pY_base = m.pG.copy(), m.pX.copy(), m.pY.copy()
    np.savez(BASELINE_PATH, pG=pG_base, pX=pX_base, pY=pY_base)

npeaks0, pos0 = count_local_peaks(pX_base, x, N)
pos0 = np.array(sorted(pos0))
# find the peak nearest X0_BOOST, and its ring-1 / ring-2 neighbors by index
j0 = np.argmin(np.abs(((pos0 - X0_BOOST + L/2) % L) - L/2))
ring1_idx = [(j0 - 1) % npeaks0, (j0 + 1) % npeaks0]
ring2_idx = [(j0 - 2) % npeaks0, (j0 + 2) % npeaks0]
boost_site = pos0[j0]
print(f"boost site: peak #{j0} at x={boost_site:.2f}, ring1 at {pos0[ring1_idx]}, ring2 at {pos0[ring2_idx]}", flush=True)

boost_profile = np.exp(-((x - boost_site) / BOOST_HALFWIDTH) ** 2)
window_mask = np.abs(((x - boost_site + L/2) % L) - L/2) < 20.0  # mass-accounting window

def local_amp(pX_field, site_x, half=1.5):
    mask = np.abs(((x - site_x + L/2) % L) - L/2) < half
    return float(pX_field[mask].max())

def run_case(name, boost_mult):
    final_path = f'/home/claude/test44_{name}.json'
    ckpt_path = f'/home/claude/test44_{name}_ckpt.npz'
    hist_path = f'/home/claude/test44_{name}_hist.json'

    if os.path.exists(final_path):
        print(f"\n######## {name}: already complete, skipping ########", flush=True)
        return

    print(f"\n######## {name}: boost_mult={boost_mult} ########", flush=True)
    m = make_model()
    t = 0.0
    history = []

    if os.path.exists(ckpt_path):
        ck = np.load(ckpt_path)
        m.pG[:] = ck['pG']; m.pX[:] = ck['pX']; m.pY[:] = ck['pY']
        t = float(ck['t'])
        history = json.load(open(hist_path))
        print(f"  [{name}] resumed from checkpoint at t={t}", flush=True)
    else:
        m.pG[:] = pG_base; m.pX[:] = pX_base; m.pY[:] = pY_base
        m.pX += boost_mult * boost_profile  # the "real particle" dropped in
        print(f"  [{name}] starting fresh, boosted amplitude at site now {m.pX[np.argmin(np.abs(x-boost_site))]:.3f}", flush=True)

    t0 = time.time()
    last_ckpt = t
    while t < T_EXTRA:
        m.run(CHECK)
        t += CHECK
        if t % 5 < CHECK:
            npeaks, _ = count_local_peaks(m.pX, x, N)
            amp_site = local_amp(m.pX, boost_site)
            amp_r1 = [local_amp(m.pX, pos0[i]) for i in ring1_idx]
            amp_r2 = [local_amp(m.pX, pos0[i]) for i in ring2_idx]
            mass_window = float(m.pX[window_mask].sum()) * (L / N)
            history.append((t, npeaks, amp_site, amp_r1, amp_r2, mass_window))
        if t % 25 < CHECK:
            print(f"  [{name}] t={t:7.1f}  npeaks={npeaks}  site_amp={amp_site:.4f}  "
                  f"ring1={[f'{a:.3f}' for a in amp_r1]}  ring2={[f'{a:.3f}' for a in amp_r2]}  "
                  f"mass_win={mass_window:.4f}  wall={time.time()-t0:.0f}s", flush=True)
        if t - last_ckpt >= CKPT_EVERY:
            np.savez(ckpt_path, pG=m.pG, pX=m.pX, pY=m.pY, t=t)
            json.dump(history, open(hist_path, 'w'))
            last_ckpt = t
        if not np.isfinite(m.pX).all():
            print(f"  [{name}] diverged", flush=True)
            break

    npeaks_f, positions_f = count_local_peaks(m.pX, x, N)
    print(f"  [{name}] final npeaks={npeaks_f}, wall={time.time()-t0:.0f}s", flush=True)
    result = dict(name=name, boost_mult=boost_mult, boost_site=boost_site,
                  npeaks_final=npeaks_f, history=history, final_pX=m.pX.tolist())
    with open(final_path, 'w') as f:
        json.dump(result, f)
    for p in (ckpt_path, hist_path):
        if os.path.exists(p):
            os.remove(p)

for mult in [0.0, 1.0, 2.0, 4.0]:
    run_case(f'boost{int(mult)}x', mult)

print("\nALL DONE")
