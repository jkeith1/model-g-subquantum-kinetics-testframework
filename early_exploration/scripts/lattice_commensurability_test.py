#!/usr/bin/env python3
"""TEST_39: does TEST_38's "two separate wounds lose one peak" effect
depend on this specific ring length's commensurability with the
lattice's natural wavelength (~3.05 units), or does it happen
regardless of L? Rerun the same single-wound vs two-separated-wound
comparison on a DIFFERENT ring length (L=900 instead of 1000) to see
if the effect reproduces, changes sign, or disappears.
"""
import numpy as np, sys, time, json
sys.path.insert(0, '/home/claude')
from modelg_rosenbrock import ModelG1D as MR

L = 900.0
N = int(L / 0.25)   # keep same dx=0.25 as the original experiments
FRAC = 1.05
B_CRIT = 30.044

def make_model():
    return MR(A=14.0, B=FRAC * B_CRIT, k1=1.0, k_2r=0.1, k3=1.0, k5=0.9,
              D_G=1.0, D_X=1.0, D_Y=12.0, N=N, L=L, dt=0.002, bc='periodic')

x = np.linspace(0, L, N, endpoint=False)
dx = L / N

def count_local_peaks(field, thresh=0.5):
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

print(f"=== building locked lattice, L={L} N={N} ===", flush=True)
m = make_model()
BUMP1_X0, BUMP2_X0 = 430.0, 490.0
SEED_HALF = 15.0
bump1 = 0.6 * np.exp(-((x - BUMP1_X0) / SEED_HALF) ** 2)
bump2 = 0.6 * np.exp(-((x - BUMP2_X0) / SEED_HALF) ** 2)
m.pX += bump1 + bump2
rng = np.random.default_rng(3)
m.pX += 1e-5 * rng.standard_normal(N)
m.pG += 1e-5 * rng.standard_normal(N)
m.pY += 1e-5 * rng.standard_normal(N)

t = 0.0
t0 = time.time()
CHECK = 0.5
while t < 200.0:
    m.run(CHECK)
    t += CHECK
npeaks0, pos0 = count_local_peaks(m.pX)
spacings0 = np.diff(np.sort(pos0))
wrap0 = (np.sort(pos0)[0] + L) - np.sort(pos0)[-1]
mean_spacing0 = np.append(spacings0, wrap0).mean()
print(f"locked at t={t}: npeaks={npeaks0}, mean_spacing={mean_spacing0:.4f}, wall={time.time()-t0:.0f}s", flush=True)

pG_base, pX_base, pY_base = m.pG.copy(), m.pX.copy(), m.pY.copy()

def wipe_site(pG, pX, pY, center_x, half=15.0):
    mask = np.abs(((x - center_x + L/2) % L) - L/2) < half
    pG[mask] = 0.0; pX[mask] = 0.0; pY[mask] = 0.0

def run_branch(name, defect_centers, T_EXTRA=250.0):
    print(f"=== branch '{name}', defects at {defect_centers} ===", flush=True)
    pG = pG_base.copy(); pX = pX_base.copy(); pY = pY_base.copy()
    for c in defect_centers:
        wipe_site(pG, pX, pY, c)
    mb = make_model()
    mb.pG[:] = pG; mb.pX[:] = pX; mb.pY[:] = pY

    t = 0.0
    t0 = time.time()
    history = []
    while t < T_EXTRA:
        mb.run(CHECK)
        t += CHECK
        npeaks, positions = count_local_peaks(mb.pX)
        if t % 25 < CHECK:
            history.append((t, npeaks, positions))
            print(f"  [{name}] t={t:6.1f}  npeaks={npeaks}", flush=True)
    print(f"  [{name}] done, wall={time.time()-t0:.0f}s", flush=True)
    with open(f'/home/claude/commensurability_{name}.json', 'w') as f:
        json.dump({'defect_centers': defect_centers, 'history': history, 'L': L, 'baseline_npeaks': npeaks0}, f)

run_branch('L900_single', [450.0])
run_branch('L900_far', [350.0, 580.0])

print("ALL DONE")
