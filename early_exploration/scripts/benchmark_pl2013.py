#!/usr/bin/env python3
"""
Reproduce Pulver & LaViolette (2013) 1D particle, Table 1 column "1D".
Their dimensionless params (eq.17): dx=1, dy=12, a=14, b=29, g=0.1, p=q=1, s=u=w=0
Mapping to our solver (k2=k4=1, k_-1=0, D_G=1):
  k1*A = a = 14, k3*B = b = 29, k_2r = g = 0.1, k5 = 1-g = 0.9
Domain x in [-50,50] -> [0,100], Dirichlet phi=0 at both ends (eq.14c).
Initial condition: eq.27 gaussians, alpha = 3875/4096.
"""
import numpy as np, sys, json, time
sys.path.insert(0,'/home/claude')
from modelg_rosenbrock import ModelG1D as MR

P = dict(A=14.0, B=29.0, k1=1.0, k_2r=0.1, k3=1.0, k5=0.9, D_G=1.0, D_X=1.0, D_Y=12.0)
L = 100.0

def build(N, dt):
    m = MR(N=N, L=L, dt=dt, bc='dirichlet', **P)
    x = m.xg - L/2
    al = 3875/4096
    m.pG[:] = -0.161*al*np.exp(-0.5*(x/0.363)**2)
    m.pX[:] = -8.37*al*np.exp(-0.5*(x/0.272)**2)
    m.pY[:] =  0.930*al*np.exp(-0.5*(x/0.302)**2)
    return m

def zero_from_center(x, phi):
    c = len(x)//2 + int(np.argmin(np.abs(x[len(x)//2-20:len(x)//2+20])))  - 20
    c = int(np.argmin(np.abs(x)))
    s0 = np.sign(phi[c])
    for i in range(c, len(x)-1):
        if np.sign(phi[i+1]) != s0:
            # linear interp
            return x[i] - phi[i]*(x[i+1]-x[i])/(phi[i+1]-phi[i])
    return np.nan

def measure(m):
    x = m.xg - L/2; dx = m.dx
    out = {}
    for name, phi in (('Y', m.pY), ('G', m.pG), ('X', m.pX)):
        c = int(np.argmin(np.abs(x)))
        r0 = zero_from_center(x, phi)
        core = float(np.sum(phi[np.abs(x) <= r0])*dx)
        full = float(np.trapezoid(np.concatenate(([0], phi, [0])), dx=dx))
        # Turing wavelength from zero spacings, 10 < x < 40 on the right
        s = np.sign(phi); zs = []
        for i in range(len(x)-1):
            if 10 < x[i] < 40 and s[i] != s[i+1] and s[i] != 0:
                zs.append(x[i] - phi[i]*(x[i+1]-x[i])/(phi[i+1]-phi[i]))
        lam = 2*float(np.mean(np.diff(zs))) if len(zs) > 2 else float('nan')
        out[name] = dict(amp=float(phi[c]), r0=float(r0), core=core, full=full, lam=lam)
    return out

if __name__ == '__main__':
    N = int(sys.argv[1]); dt = float(sys.argv[2]); times = [float(t) for t in sys.argv[3].split(',')]
    m = build(N, dt)
    print(f"steady state: G0={m.G0:.5f} X0={m.X0:.5f} Y0={m.Y0:.5f}  "
          f"(paper: X0=140/9={140/9:.5f}, Y0=261/140={261/140:.5f})")
    lm, ks = m.lam_max()
    print(f"homogeneous state: max Re(lambda) = {lm:.4f} at k={ks:.3f}  "
          f"({'SUBCRITICAL' if lm<0 else 'supercritical'})")
    t0 = time.time(); prev = 0.0; res = {}
    for T in times:
        m.run(T - prev); prev = T
        r = measure(m); res[T] = r
        print(f"\n--- t = {T:.0f}  (N={N}, dx={m.dx:.4f}, dt={dt}, wall {time.time()-t0:.0f}s) ---")
        print(f"{'':10} {'phi_Y':>11} {'phi_G':>11} {'phi_X':>11}")
        for k, lab in (('amp','core amp'),('r0','core rad'),('core','core int'),('full','full int'),('lam','Turing wl')):
            print(f"{lab:10} " + " ".join(f"{r[v][k]:11.4g}" for v in ('Y','G','X')))
        sys.stdout.flush()
    json.dump({str(k): v for k, v in res.items()},
              open(f'/home/claude/bench_N{N}_dt{dt}.json','w'), indent=1)
