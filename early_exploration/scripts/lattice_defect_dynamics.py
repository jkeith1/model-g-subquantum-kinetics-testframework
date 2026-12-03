#!/usr/bin/env python3
"""TEST_38: defect dynamics. TEST_36 showed one big wound (10 sites)
heals cleanly with or without feeding. This asks the sharper question:
do individual single-site defects on this lattice behave like
independent, non-interacting holes that each heal on their own clock,
or do they interact with each other (attract, repel, change each
other's healing rate) the way real crystal defects or particle-like
excitations would? No advection here -- keep it simple, just the bare
reaction-diffusion lattice, to isolate defect interaction from
transport effects.

Builds the lattice once, locks it, then runs four branches from the
identical locked state:
  A) one single-site defect (baseline healing rate/time)
  B) two defects, close together (~15 units apart -- a few lattice
     spacings)
  C) two defects, medium separation (~45 units)
  D) two defects, far apart (~150 units, should behave independently
     if there's no long-range interaction)
Tracks peak count and, more specifically, the LOCATION of each gap
over time, to see whether gaps drift, merge, or heal in place.
"""
import numpy as np, sys, time, json
sys.path.insert(0, '/home/claude')
from modelg_rosenbrock import ModelG1D as MR

N, L = 4000, 1000.0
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

print("=== building locked lattice ===", flush=True)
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
t0 = time.time()
CHECK = 0.5
while t < 200.0:
    m.run(CHECK)
    t += CHECK
npeaks0, pos0 = count_local_peaks(m.pX)
print(f"locked at t={t}: npeaks={npeaks0}, wall={time.time()-t0:.0f}s", flush=True)

pG_base, pX_base, pY_base = m.pG.copy(), m.pX.copy(), m.pY.copy()

def wipe_site(pG, pX, pY, center_x, half=15.0):
    mask = np.abs(((x - center_x + L/2) % L) - L/2) < half
    pG[mask] = 0.0; pX[mask] = 0.0; pY[mask] = 0.0
    return int(mask.sum())

def run_branch(name, defect_centers, T_EXTRA=250.0):
    print(f"=== branch '{name}', defects at {defect_centers} ===", flush=True)
    pG = pG_base.copy(); pX = pX_base.copy(); pY = pY_base.copy()
    for c in defect_centers:
        n = wipe_site(pG, pX, pY, c)
    mb = make_model()
    mb.pG[:] = pG; mb.pX[:] = pX; mb.pY[:] = pY

    t = 0.0
    t0 = time.time()
    history = []
    while t < T_EXTRA:
        mb.run(CHECK)
        t += CHECK
        npeaks, positions = count_local_peaks(mb.pX)
        if t % 5 < CHECK:
            history.append((t, npeaks, positions))
        if t % 25 < CHECK:
            print(f"  [{name}] t={t:6.1f}  npeaks={npeaks}", flush=True)
    print(f"  [{name}] done, wall={time.time()-t0:.0f}s", flush=True)
    with open(f'/home/claude/defect_dyn_{name}.json', 'w') as f:
        json.dump({'defect_centers': defect_centers, 'history': history}, f)

# baseline: one wound, same size as TEST_36 (half=15, ~30 units wide)
run_branch('single', [500.0])
# two wounds, close -- gap of ~20 units between their edges
run_branch('close', [480.0, 530.0])
# two wounds, medium separation -- gap of ~70 units between edges
run_branch('medium', [460.0, 560.0])
# two wounds, far apart -- gap of ~220 units between edges
run_branch('far', [400.0, 650.0])

print("ALL DONE")
