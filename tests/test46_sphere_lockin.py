#!/usr/bin/env python3
"""TEST_46: does curvature (a closed spherical surface instead of the open
periodic ring) make the unstable Model G mode lock into a discrete
spherical-harmonic degree l, producing a small number of lobes -- the
direct computational test of "what if we changed the ring into a sphere
... maybe we'd get multiple lattices"?

Same corner as every ring test (A=14, B=1.05*B_CRIT, standard k's/D's).
Sphere radius R=4.5 chosen so the flat-space most-unstable wavenumber
k*=2.236 maps to spherical degree l*=k*R~10 (l(l+1)/R^2 matches k*^2),
landing comfortably inside the Lmax=16 truncation this dense hand-built
SHT can afford (a fast O(N log N) SHT library isn't installable here --
see run notes). Seeded with pure small broadband noise (no preferred
location), so where lobes land and which l dominates is NOT seeded in --
it has to emerge.
"""
import numpy as np, time, json, os, sys
sys.path.insert(0, '/home/claude')
from modelg_sphere import ModelGSphere

FRAC = 1.05
B_CRIT = 30.044
R = 4.5
LMAX, NTHETA, NPHI = 16, 24, 48
T_TOTAL = 160.0
CHECK = 1.0
CKPT_EVERY = 20.0
CKPT_PATH = '/home/claude/test46_checkpoint.npz'
HIST_PATH = '/home/claude/test46_history.json'
FINAL_PATH = '/home/claude/test46_result.json'

def make_model():
    return ModelGSphere(A=14.0, B=FRAC*B_CRIT, k1=1.0, k_2r=0.1, k3=1.0, k5=0.9,
                         D_G=1.0, D_X=1.0, D_Y=12.0, Lmax=LMAX, Ntheta=NTHETA,
                         Nphi=NPHI, R=R, dt=0.002)

def l_power_spectrum(m, field_coeffs):
    """Sum |coeff|^2 over m for each degree l -- shows which degree(s)
       dominate the pattern."""
    Lmax = m.Lmax
    p = np.zeros(Lmax + 1)
    for idx, (l, mm) in enumerate(m.lm_list):
        p[l] += field_coeffs[idx] ** 2
    return p

def count_lobes_grid(m, field, thresh_frac=0.5):
    """Rough local-maximum count on the (theta,phi) grid -- a stand-in
       for 'number of peaks' the way the ring tests counted lattice sites,
       adapted to a 2D grid (4-neighbor comparison, periodic in phi,
       non-periodic in theta)."""
    Nt, Np = NTHETA, NPHI
    F = field.reshape(Nt, Np)
    thresh = thresh_frac * F.max()
    count = 0
    for i in range(Nt):
        for j in range(Np):
            if F[i, j] < thresh:
                continue
            neighbors = [F[i, (j-1) % Np], F[i, (j+1) % Np]]
            if i > 0: neighbors.append(F[i-1, j])
            if i < Nt-1: neighbors.append(F[i+1, j])
            if F[i, j] >= max(neighbors):
                count += 1
    return count

if os.path.exists(FINAL_PATH):
    print("already complete", flush=True)
    sys.exit(0)

m = make_model()
t = 0.0
history = []
if os.path.exists(CKPT_PATH):
    ck = np.load(CKPT_PATH)
    m.pG[:] = ck['pG']; m.pX[:] = ck['pX']; m.pY[:] = ck['pY']
    t = float(ck['t'])
    history = json.load(open(HIST_PATH))
    print(f"resumed at t={t}", flush=True)
else:
    rng = np.random.default_rng(7)
    m.pX += 1e-3 * rng.standard_normal(m.Ngrid)
    m.pG += 1e-5 * rng.standard_normal(m.Ngrid)
    m.pY += 1e-5 * rng.standard_normal(m.Ngrid)
    print(f"starting fresh: Ngrid={m.Ngrid} Nlm={m.Nlm} R={R} Lmax={LMAX}", flush=True)

t0 = time.time()
last_ckpt = t
while t < T_TOTAL:
    m.run(CHECK)
    t += CHECK
    if t % 5 < CHECK:
        amp = m.amp()
        history.append((t, amp))
    if t % 10 < CHECK:
        print(f"t={t:6.1f}  amp={amp:.5f}  wall={time.time()-t0:.0f}s", flush=True)
    if t - last_ckpt >= CKPT_EVERY:
        np.savez(CKPT_PATH, pG=m.pG, pX=m.pX, pY=m.pY, t=t)
        json.dump(history, open(HIST_PATH, 'w'))
        last_ckpt = t
        print(f"  [checkpoint saved at t={t}]", flush=True)

coeffs_X = m._T(m.pX)
pspec = l_power_spectrum(m, coeffs_X)
nlobes = count_lobes_grid(m, m.pX)
dominant_l = int(np.argmax(pspec[1:]) + 1)  # skip l=0 (uniform mode)

result = dict(R=R, Lmax=LMAX, Ntheta=NTHETA, Nphi=NPHI, T=T_TOTAL,
              history=history, l_power_spectrum=pspec.tolist(),
              dominant_l=dominant_l, n_lobes_grid=nlobes,
              final_pX=m.pX.tolist(), theta=m.theta.tolist(), phi=m.phi.tolist())
with open(FINAL_PATH, 'w') as f:
    json.dump(result, f)
for p in (CKPT_PATH, HIST_PATH):
    if os.path.exists(p):
        os.remove(p)
print(f"DONE. dominant l={dominant_l}  n_lobes(grid)={nlobes}  expected 2l+1={2*dominant_l+1}", flush=True)
