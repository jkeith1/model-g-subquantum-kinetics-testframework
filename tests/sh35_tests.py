#!/usr/bin/env python3
"""Two tests for the subcritical Swift-Hohenberg negative control:

TEST A (noise sweep): seed with tiny noise at a range of r values and see
what amplitude each converges to. If the universality law held here too,
amp(r) would trace a smooth sqrt(r) curve through zero at r=0. The
subcritical prediction is different: for r < 0, noise should decay to 0
(unless r is close enough to 0 that noise exceeds the shrinking basin
boundary); for r > 0, amplitude should JUMP close to the finite upper
branch value immediately, not grow continuously from 0.

TEST B (hysteresis): fix r=-0.3 (strictly between the fold and 0, so BOTH
u=0 and the upper branch are predicted stable). Run once from tiny noise
(should decay to 0) and once seeded near the upper branch (should stay
large). Same r, two different stable outcomes purely from initial
condition -- the direct signature of bistability, impossible in any of
the supercritical systems tested so far.
"""
import numpy as np, json, time, sys
sys.path.insert(0, '/home/claude')
from sh35_subcritical import SH35_1D, branch_amplitude

b = 1.6
T_TOTAL, CHECK = 400.0, 50.0

# ---------------- TEST A: noise sweep ----------------
print("=== TEST A: noise-seeded sweep across r ===")
r_values = [-0.6, -0.5, -0.4, -0.3, -0.2, -0.1, -0.05, 0.0, 0.05, 0.1, 0.2, 0.3]
sweepA = {}
for r in r_values:
    m = SH35_1D(r=r, b=b, N=1024, L=40*np.pi, dt=0.01)
    m.reset(seed=2, amp=1e-3)
    t0 = time.time()
    t = 0.0
    while t < T_TOTAL:
        m.run(CHECK)
        t += CHECK
    amp = m.amp()
    Aup = branch_amplitude(r, b, +1)
    sweepA[r] = {"amp_from_noise": amp, "predicted_upper_branch_A": Aup}
    pred_str = f"{Aup:.4f}" if Aup is not None else "none (below fold)"
    print(f"  r={r:+.3f}  amp_from_tiny_noise={amp:7.4f}   predicted_upper_branch_A={pred_str}   wall={time.time()-t0:.0f}s", flush=True)

# ---------------- TEST B: hysteresis at fixed r ----------------
print("\n=== TEST B: hysteresis check at r=-0.3 (between fold and 0) ===")
r_fixed = -0.3
Aup = branch_amplitude(r_fixed, b, +1)
Amid = branch_amplitude(r_fixed, b, -1)
print(f"  predicted: u=0 stable, upper branch stable at A={Aup:.4f}, basin edge at A={Amid:.4f}")

m1 = SH35_1D(r=r_fixed, b=b, N=1024, L=40*np.pi, dt=0.01)
m1.reset(seed=2, amp=1e-3)   # tiny noise -- inside basin of u=0
t = 0.0
while t < T_TOTAL:
    m1.run(CHECK)
    t += CHECK
amp_from_noise = m1.amp()

m2 = SH35_1D(r=r_fixed, b=b, N=1024, L=40*np.pi, dt=0.01)
m2.seed_branch(A=Aup*0.95, k_mode=1.0, noise=1e-3, seed=3)   # start near the known upper branch
t = 0.0
while t < T_TOTAL:
    m2.run(CHECK)
    t += CHECK
amp_from_branch_seed = m2.amp()

print(f"  from tiny noise      -> final amp = {amp_from_noise:.4f}  (expect ~0, decays)")
print(f"  from branch-seeded IC -> final amp = {amp_from_branch_seed:.4f}  (expect ~{Aup:.4f}, stays large)")
print(f"  SAME r={r_fixed}, two different final states -> {'BISTABLE (confirmed)' if amp_from_branch_seed > 5*max(amp_from_noise,1e-6) else 'not bistable?!'}")

out = {"sweepA": sweepA, "testB": {"r": r_fixed, "amp_from_noise": amp_from_noise,
       "amp_from_branch_seed": amp_from_branch_seed, "predicted_upper_A": Aup, "predicted_basin_edge_A": Amid}}
json.dump(out, open('/home/claude/sh35_tests_result.json', 'w'))
print("\nDONE")
