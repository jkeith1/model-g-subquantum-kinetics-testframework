#!/usr/bin/env python3
"""Does Model G converge to the SAME amplitude(FRAC) curve whether it
grows from pure noise (TEST_47) or nucleates from a finite, localized
seeded perturbation (two Gaussian bumps, like the original TEST_43
baseline construction)? If the attractor is unique/robust, these should
land on the same curve regardless of how you got there."""
import numpy as np, sys, time, json
sys.path.insert(0, '/home/claude')
from modelg_rosenbrock import ModelG1D as MR

N, L = 4000, 1000.0
B_CRIT = 30.044
T_TOTAL, CHECK = 150.0, 2.0
x = np.linspace(0, L, N, endpoint=False)

def make_model(frac):
    return MR(A=14.0, B=frac*B_CRIT, k1=1.0, k_2r=0.1, k3=1.0, k5=0.9,
              D_G=1.0, D_X=1.0, D_Y=12.0, N=N, L=L, dt=0.002, bc='periodic')

fracs = [1.05, 1.2, 1.5, 2.0, 3.0, 5.0]
noise_amp_ref = {1.05:19.37, 1.2:22.87, 1.5:27.63, 2.0:33.87, 3.0:43.93, 5.0:62.91}  # TEST_47

results = {}
BUMP1_X0, BUMP2_X0, SEED_HALF = 480.0, 540.0, 15.0
bump = (0.6*np.exp(-((x-BUMP1_X0)/SEED_HALF)**2) +
        0.6*np.exp(-((x-BUMP2_X0)/SEED_HALF)**2))

for frac in fracs:
    m = make_model(frac)
    m.pX += bump
    rng = np.random.default_rng(3)
    m.pX += 1e-5*rng.standard_normal(N)
    m.pG += 1e-5*rng.standard_normal(N)
    m.pY += 1e-5*rng.standard_normal(N)
    t0 = time.time()
    t = 0.0
    while t < T_TOTAL:
        m.run(CHECK)
        t += CHECK
    amp_seeded = float(np.std(m.pX))
    results[frac] = amp_seeded
    noise_amp = noise_amp_ref[frac]
    print(f"FRAC={frac:4.2f}  seeded-nucleation amp={amp_seeded:7.3f}   "
          f"noise-grown amp (TEST_47)={noise_amp:7.3f}   "
          f"diff={100*(amp_seeded-noise_amp)/noise_amp:+6.2f}%   wall={time.time()-t0:.0f}s", flush=True)

json.dump(results, open('/home/claude/seeded_vs_noise_result.json','w'))
print("DONE")
