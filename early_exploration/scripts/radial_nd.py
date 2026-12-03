#!/usr/bin/env python3
"""Model G, radially symmetric, in GENERAL spatial dimension d (explicit FD,
conservative discretisation). Generalizes delta2d.py (which hardcoded d=2)
so the zero-mass theorem and the delta-operator-artifact finding can be
checked in dimensions the paper never published a soliton for (we use it
for d=4).

Radial Laplacian in d dimensions: (1/r^(d-1)) d/dr( r^(d-1) dphi/dr ).
Modes:
  const           r^(d-1) factor, constant diffusivity
  delta_lap       delta(r) * [radial laplacian]      <- paper's non-conservative substitution
  div_delta_grad  (1/r^(d-1)) d/dr( r^(d-1) delta dphi/dr )   <- genuine variable diffusivity

Neumann at r=0 (zero flux), Dirichlet phi=0 at r=R (far wall).
Fields G,X,Y here are DEVIATIONS from the homogeneous steady state (phiG,
phiX, phiY), using the paper's own dimensionless Model G parameters
(a=14, b=29, g=0.1, p=q=1, dy=12), same as delta2d.py.

Surface area of the unit (d-1)-sphere (boundary of the d-ball):
  S_{d-1} = 2 * pi^(d/2) / Gamma(d/2)
used for the volume element dV = S_{d-1} * r^(d-1) dr in the integrals.
"""
import numpy as np, sys, time
from scipy.special import gamma

mode = sys.argv[1]
dr = float(sys.argv[2])
dt = float(sys.argv[3])
T = float(sys.argv[4])
d = int(sys.argv[5])
seed_set = sys.argv[6] if len(sys.argv) > 6 else 'd2'   # which Table-1-style amplitudes to seed with

R = 50.0
N = int(round(R / dr))
r = (np.arange(N) + 0.5) * dr
rh = np.arange(N + 1) * dr                      # cell faces, rh[0]=0
n1 = d - 1                                       # geometric exponent
Sd1 = 2 * np.pi**(d / 2.0) / gamma(d / 2.0)      # surface area of unit (d-1)-sphere

dl = lambda z: 1 + np.exp(-4 * z**2 / 9)
dc = dl(r)
dh = dl(rh)

rh_n1 = np.where(rh > 0, rh**n1, 0.0)
r_n1 = r**n1

def op(p, D):
    e = np.concatenate((p, [0.0]))               # ghost at outer (Dirichlet 0) boundary
    g = np.empty(N + 1)
    g[0] = 0.0                                    # zero flux at r=0
    w = rh_n1[1:] * (dh[1:] if mode == 'div_delta_grad' else 1.0)
    g[1:] = w * (e[1:] - e[:-1]) / dr
    lap = (g[1:] - g[:-1]) / (r_n1 * dr)
    return D * (dc * lap if mode == 'delta_lap' else lap)

# Seed amplitudes/widths. No published table exists for d=4, so we reuse the
# 2D/3D Table-1-style gaussians as a generic localized seed and let the
# system relax to its own stationary state; the point is whether a
# *stationary* state (once reached) still obeys the theorem, not whether we
# reproduce a specific published number.
SEEDS = {
    'd2':      dict(a=(1.50, -0.308, -13.6),  s=(0.665, 0.739, 0.634)),
    'd2delta': dict(a=(1.53, -0.320, -13.8),  s=(0.929, 1.02, 0.892)),
    'd3':      dict(a=(2.08, -0.710, -16.0),  s=(0.60, 0.70, 0.55)),  # generic 3D-scale seed
}
amp_mult = float(sys.argv[7]) if len(sys.argv) > 7 else 1.0
width_mult = float(sys.argv[8]) if len(sys.argv) > 8 else 1.0
seed = SEEDS.get(seed_set, SEEDS['d2'])
a = tuple(v * amp_mult for v in seed['a'])
s = tuple(v * width_mult for v in seed['s'])
sg = lambda rms: rms / np.sqrt(2)
Y = a[0] * np.exp(-0.5 * (r / sg(s[0]))**2)
G = a[1] * np.exp(-0.5 * (r / sg(s[1]))**2)
X = a[2] * np.exp(-0.5 * (r / sg(s[2]))**2)
X0, Y0 = 140 / 9, 261 / 140

def I(p):
    return float(Sd1 * np.sum(r_n1 * p) * dr)

def coreI(p):
    z = np.where(np.sign(p) != np.sign(p[0]))[0]
    z = z[0] if len(z) else N
    return float(Sd1 * np.sum(r_n1[:z] * p[:z]) * dr), (z * dr)

t0 = time.time()
n = int(round(T / dt))
rep = int(round(25 / dt))
for k in range(1, n + 1):
    nl = (X + X0)**2 * (Y + Y0)
    dG = op(G, 1.0) - G + X / 10
    dX = op(X, 1.0) + G - 30 * X - 4060 / 9 + nl
    dY = op(Y, 12.0) + 29 * X + 4060 / 9 - nl
    G += dt * dG; X += dt * dX; Y += dt * dY
    if k % rep == 0 or k == n:
        ci, cr = coreI(G)
        print(f"d={d} {mode:15} t={k*dt:7.1f} core X={X[0]:+8.3f} Y={Y[0]:+6.3f} G={G[0]:+7.4f} | "
              f"core-int G={ci:+.4f} (r0={cr:.2f}) | FULL int phiG={I(G):+.4e}  int phiX={I(X):+.4e}  "
              f"wall {time.time()-t0:.0f}s", flush=True)
        if not np.isfinite(X[0]):
            print('diverged'); break
