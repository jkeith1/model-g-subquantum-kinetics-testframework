#!/usr/bin/env python3
"""
Does the paper's negative-mass result depend on a non-conservative operator?

Paper sec 4.2: to get a negative full integral of phi_G (positive mass) they
substitute  lap -> delta(r) lap,  delta = 1 + exp(-4 r^2/9),  in all three eqs.

Integral identity: int lap(phi) = boundary flux ~ 0, so for a stationary
localized solution int phi_G = int phi_X = 0 (theorem).
  - delta*lap(phi) is NOT a divergence: int delta*lap(phi) = -int delta' phi' != 0
    -> theorem broken, nonzero mass possible.
  - div(delta grad phi) IS a divergence (a genuine variable-diffusivity law)
    -> theorem holds, mass must vanish.

Independent solver: explicit finite differences, forward Euler, Dirichlet at
+-50. Shares no code with the spectral/ROS2 solver.
Paper eq.19 (1D):
  dG = lapG - G + X/10
  dX = lapX + G - 30X - 4060/9 + (X+140/9)^2 (Y+261/140)
  dY = 12 lapY + 29X + 4060/9 - (X+140/9)^2 (Y+261/140)
"""
import numpy as np, sys, time
L=100.0; N=int(sys.argv[1]); dt=float(sys.argv[2]); T=float(sys.argv[3]); mode=sys.argv[4]
dx=L/(N+1); x=np.arange(1,N+1)*dx - L/2
xh=np.concatenate(([-L/2], x)) + dx/2          # half points, length N+1
dl=lambda z: 1+np.exp(-4*z**2/9)
d_c=dl(x); d_h=dl(xh)

def op(p,D):
    e=np.concatenate(([0.0],p,[0.0]))
    if mode=='const':
        return D*(e[2:]-2*e[1:-1]+e[:-2])/dx**2
    if mode=='delta_lap':      # paper: delta(x) * lap
        return D*d_c*(e[2:]-2*e[1:-1]+e[:-2])/dx**2
    if mode=='div_delta_grad': # flux form: d/dx (delta d/dx)
        f=d_h*(e[1:]-e[:-1])/dx
        return D*(f[1:]-f[:-1])/dx
al=3875/4096
G=-0.161*al*np.exp(-0.5*(x/0.363)**2)
X=-8.37*al*np.exp(-0.5*(x/0.272)**2)
Y= 0.930*al*np.exp(-0.5*(x/0.302)**2)
X0,Y0=140/9,261/140
I=lambda p: float(np.sum(p)*dx)
t0=time.time(); n=int(round(T/dt)); rep=int(round(20/dt))
for k in range(1,n+1):
    nl=(X+X0)**2*(Y+Y0)
    dG=op(G,1.0)-G+X/10
    dX=op(X,1.0)+G-30*X-4060/9+nl
    dY=op(Y,12.0)+29*X+4060/9-nl
    G+=dt*dG; X+=dt*dX; Y+=dt*dY
    if k%rep==0 or k==n:
        c=N//2
        print(f"{mode:15} t={k*dt:6.1f}  core X={X[c]:+8.4f} G={G[c]:+8.5f}  "
              f"int phiG={I(G):+.4e}  int phiX={I(X):+.4e}  core-int G={I(G[np.abs(x)<0.87]):+.4f}"
              f"  wall {time.time()-t0:.0f}s", flush=True)
    if not np.isfinite(X[N//2]): print("diverged"); break
