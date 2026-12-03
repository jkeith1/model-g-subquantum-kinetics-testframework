#!/usr/bin/env python3
"""TEST_40: the ideal-loop sweep. For each ring length L, build and
lock the lattice from noise (recording the lock-in trajectory -- does
it overshoot before settling, like L=1000's 111->335->328?), note the
final peak count and mean spacing, then run the same single-wound vs
far-separated-double-wound healing test from TEST_38/39 to see whether
this L loses a peak. Four new lengths: 850, 950, 1050, 1100 (900 and
1000 already measured in TEST_38/39).
"""
import numpy as np, sys, time, json
sys.path.insert(0, '/home/claude')
from modelg_rosenbrock import ModelG1D as MR

FRAC = 1.05
B_CRIT = 30.044
CHECK = 0.5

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

def run_one_L(L):
    N = int(round(L / 0.25))
    x = np.linspace(0, L, N, endpoint=False)
    print(f"\n######## L={L}  N={N} ########", flush=True)

    m = make_model(L, N)
    bump1_x0, bump2_x0 = L * 0.43, L * 0.49
    seed_half = 15.0
    bump1 = 0.6 * np.exp(-((x - bump1_x0) / seed_half) ** 2)
    bump2 = 0.6 * np.exp(-((x - bump2_x0) / seed_half) ** 2)
    m.pX += bump1 + bump2
    rng = np.random.default_rng(3)
    m.pX += 1e-5 * rng.standard_normal(N)
    m.pG += 1e-5 * rng.standard_normal(N)
    m.pY += 1e-5 * rng.standard_normal(N)

    lockin_trace = []
    t = 0.0
    t0 = time.time()
    while t < 200.0:
        m.run(CHECK)
        t += CHECK
        if t % 5 < CHECK:
            npeaks, _ = count_local_peaks(m.pX, x, N)
            lockin_trace.append((t, npeaks))
    npeaks0, pos0 = count_local_peaks(m.pX, x, N)
    pos0s = np.sort(np.array(pos0))
    spacings0 = np.diff(pos0s)
    wrap0 = (pos0s[0] + L) - pos0s[-1]
    mean_spacing0 = np.append(spacings0, wrap0).mean()
    print(f"  locked at t={t}: npeaks={npeaks0}, mean_spacing={mean_spacing0:.4f}, wall={time.time()-t0:.0f}s", flush=True)

    pG_base, pX_base, pY_base = m.pG.copy(), m.pX.copy(), m.pY.copy()

    def wipe(pG, pX, pY, center_x, half=15.0):
        mask = np.abs(((x - center_x + L/2) % L) - L/2) < half
        pG[mask] = 0.0; pX[mask] = 0.0; pY[mask] = 0.0

    def branch(name, centers, T_EXTRA=200.0):
        pG = pG_base.copy(); pX = pX_base.copy(); pY = pY_base.copy()
        for c in centers:
            wipe(pG, pX, pY, c)
        mb = make_model(L, N)
        mb.pG[:] = pG; mb.pX[:] = pX; mb.pY[:] = pY
        t = 0.0
        t0b = time.time()
        while t < T_EXTRA:
            mb.run(CHECK)
            t += CHECK
        npeaks_f, _ = count_local_peaks(mb.pX, x, N)
        print(f"  [{name}] final npeaks={npeaks_f}  (started from {npeaks0})  wall={time.time()-t0b:.0f}s", flush=True)
        return npeaks_f

    single_center = L * 0.5
    far_centers = [L * 0.4, L * 0.65]   # same proportional separation style as before
    npeaks_single = branch('single', [single_center])
    npeaks_far = branch('far', far_centers)

    result = dict(L=L, N=N, npeaks_locked=npeaks0, mean_spacing=mean_spacing0,
                  lockin_trace=lockin_trace,
                  npeaks_single_healed=npeaks_single, npeaks_far_healed=npeaks_far,
                  lost_peak_on_far=(npeaks_far < npeaks0))
    with open(f'/home/claude/ideal_loop_L{int(L)}.json', 'w') as f:
        json.dump(result, f)
    return result

all_results = []
for L in [850.0, 950.0, 1050.0, 1100.0]:
    all_results.append(run_one_L(L))

print("\n======== SUMMARY ========")
for r in all_results:
    print(f"L={r['L']:6.0f}  npeaks={r['npeaks_locked']:4d}  spacing={r['mean_spacing']:.4f}  "
          f"single_healed_to={r['npeaks_single_healed']:4d}  far_healed_to={r['npeaks_far_healed']:4d}  "
          f"lost_peak={r['lost_peak_on_far']}")

with open('/home/claude/ideal_loop_sweep_summary.json', 'w') as f:
    json.dump(all_results, f)
print("ALL DONE")
