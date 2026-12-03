#!/usr/bin/env python3
"""Brusselator analog of TEST_47 (Model G FRAC sweep): sweep B/B_crit
through the same ratios, measure locked pattern amplitude, and test
the sqrt(mu) near-threshold universality prediction independently."""
import numpy as np, time, json
from brusselator_rosenbrock import Brusselator1D

A, Du, Dv, N, L, dt = 4.5, 1.0, 12.0, 1000, 250.0, 0.002
probe = Brusselator1D(A=A, Du=Du, Dv=Dv, N=N, L=L, dt=dt)
B_crit = probe.B_crit()
print(f"B_crit = {B_crit:.5f}", flush=True)

fracs = [1.05, 1.2, 1.5, 2.0, 3.0, 5.0]
results = {}
rng_seed = 7

for frac in fracs:
    m = Brusselator1D(A=A, B=frac*B_crit, Du=Du, Dv=Dv, N=N, L=L, dt=dt)
    rng = np.random.default_rng(rng_seed)
    m.pu += 1e-4*rng.standard_normal(N)
    m.pv += 1e-4*rng.standard_normal(N)
    t0 = time.time()
    t = 0.0
    T_total, CHECK = 120.0, 2.0
    last_amp = None
    while t < T_total:
        m.run(CHECK)
        t += CHECK
        last_amp = m.amp()
    results[frac] = last_amp
    print(f"FRAC={frac:4.2f}  B={frac*B_crit:7.3f}  locked amp={last_amp:.4f}  wall={time.time()-t0:.1f}s", flush=True)

json.dump({'B_crit': B_crit, 'A':A, 'Du':Du, 'Dv':Dv, 'results': results},
          open('/home/claude/brusselator_frac_sweep_result.json','w'))
print("DONE")
