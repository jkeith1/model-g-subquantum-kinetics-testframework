#!/usr/bin/env python3
"""TEST_45: does ring size change the TEST_44 result? TEST_44 found
NO accretion at L=1000 -- a boosted peak's excess mass dissipates
within ~25 time units and the subsequent trajectory is statistically
identical to an unboosted control. TEST_40 already showed ring length
matters a lot for OTHER things (defect healing outcomes varied
non-monotonically across L=850-1100). So: does the mass-accretion
null result hold at other ring lengths too, or is L=1000 special?

For each L, build a fresh locked lattice (same seed/corner, dx=0.25),
then run a boosted case (1x extra mass on one peak) and an unboosted
control from the IDENTICAL locked state, tracking total mass in a
window around the boost site. If boosted and control match (like
L=1000 did), no accretion at this L either. If they diverge, ring
size matters for this question too.
"""
import numpy as np, sys, time, json, os
sys.path.insert(0, '/home/claude')
from modelg_rosenbrock import ModelG1D as MR

FRAC = 1.05
B_CRIT = 30.044
CHECK = 1.0
T_LOCK = 200.0
T_EXTRA = 400.0
CKPT_EVERY = 60.0

def make_model(L, N):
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

def local_amp(pX_field, x, L, site_x, half=1.5):
    mask = np.abs(((x - site_x + L/2) % L) - L/2) < half
    return float(pX_field[mask].max())

def run_L(L):
    N = int(round(L / 0.25))
    x = np.linspace(0, L, N, endpoint=False)
    baseline_path = f'/home/claude/test45_L{int(L)}_baseline.npz'
    print(f"\n######## L={L}  N={N} ########", flush=True)

    if os.path.exists(baseline_path):
        bl = np.load(baseline_path)
        pG_base, pX_base, pY_base = bl['pG'], bl['pX'], bl['pY']
        print(f"  loaded existing baseline", flush=True)
    else:
        m = make_model(L, N)
        bump1_x0, bump2_x0 = L * 0.48, L * 0.54
        seed_half = 15.0
        bump1 = 0.6 * np.exp(-((x - bump1_x0) / seed_half) ** 2)
        bump2 = 0.6 * np.exp(-((x - bump2_x0) / seed_half) ** 2)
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
        np.savez(baseline_path, pG=pG_base, pX=pX_base, pY=pY_base)

    npeaks0, pos0 = count_local_peaks(pX_base, x, N)
    pos0 = np.array(sorted(pos0))
    x0_boost = L * 0.5
    j0 = np.argmin(np.abs(((pos0 - x0_boost + L/2) % L) - L/2))
    boost_site = pos0[j0]
    window_mask = np.abs(((x - boost_site + L/2) % L) - L/2) < 20.0
    boost_profile = np.exp(-((x - boost_site) / 4.0) ** 2)

    def run_case(name, mult):
        final_path = f'/home/claude/test45_L{int(L)}_{name}.json'
        ckpt_path = f'/home/claude/test45_L{int(L)}_{name}_ckpt.npz'
        hist_path = f'/home/claude/test45_L{int(L)}_{name}_hist.json'
        if os.path.exists(final_path):
            print(f"  [{name}] already complete, skipping", flush=True)
            return
        mb = make_model(L, N)
        t = 0.0
        history = []
        if os.path.exists(ckpt_path):
            ck = np.load(ckpt_path)
            mb.pG[:] = ck['pG']; mb.pX[:] = ck['pX']; mb.pY[:] = ck['pY']
            t = float(ck['t'])
            history = json.load(open(hist_path))
            print(f"  [{name}] resumed at t={t}", flush=True)
        else:
            mb.pG[:] = pG_base; mb.pX[:] = pX_base; mb.pY[:] = pY_base
            mb.pX += mult * boost_profile
            print(f"  [{name}] starting fresh, mult={mult}", flush=True)
        t0 = time.time()
        last_ckpt = t
        while t < T_EXTRA:
            mb.run(CHECK)
            t += CHECK
            if t % 10 < CHECK:
                npeaks, _ = count_local_peaks(mb.pX, x, N)
                mass_window = float(mb.pX[window_mask].sum()) * (L / N)
                history.append((t, npeaks, mass_window))
            if t % 50 < CHECK:
                print(f"  [{name}] t={t:6.1f} npeaks={npeaks} mass_win={mass_window:.4f} wall={time.time()-t0:.0f}s", flush=True)
            if t - last_ckpt >= CKPT_EVERY:
                np.savez(ckpt_path, pG=mb.pG, pX=mb.pX, pY=mb.pY, t=t)
                json.dump(history, open(hist_path, 'w'))
                last_ckpt = t
        npeaks_f, _ = count_local_peaks(mb.pX, x, N)
        result = dict(L=L, name=name, mult=mult, npeaks_locked=npeaks0, npeaks_final=npeaks_f, history=history)
        with open(final_path, 'w') as f:
            json.dump(result, f)
        for p in (ckpt_path, hist_path):
            if os.path.exists(p):
                os.remove(p)

    run_case('control', 0.0)
    run_case('boost1x', 1.0)

for L in [850.0, 950.0, 1050.0, 1100.0]:
    run_L(L)

print("\nALL DONE")
