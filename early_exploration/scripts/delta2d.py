#!/usr/bin/env python3
"""2D circularly-symmetric Model G (paper eqs 15, 19, 24, 25). Explicit FD,
conservative radial discretisation. Modes:
  const           (1/r)(r phi')'
  delta_lap       delta(r) * (1/r)(r phi')'          <- paper's sec 4.2 substitution
  div_delta_grad  (1/r)(r delta phi')'               <- genuine variable diffusivity
Neumann at r=0 (flux r=0), Dirichlet phi=0 at r=50.
Seed: gaussians from Table 1 (2D or 2D-delta column)."""
import numpy as np, sys, time
mode=sys.argv[1]; dr=float(sys.argv[2]); dt=float(sys.argv[3]); T=float(sys.argv[4])
R=50.0; N=int(round(R/dr)); r=(np.arange(N)+0.5)*dr; rh=np.arange(N+1)*dr  # faces
dl=lambda z: 1+np.exp(-4*z**2/9)
dc=dl(r); dh=dl(rh)
def op(p,D):
    e=np.concatenate((p,[0.0]))                    # ghost at outer boundary
    g=np.empty(N+1); g[0]=0.0                       # zero flux at r=0
    w = rh[1:]*(dh[1:] if mode=='div_delta_grad' else 1.0)
    g[1:]=w*(e[1:]-e[:-1])/dr
    lap=(g[1:]-g[:-1])/(r*dr)
    return D*(dc*lap if mode=='delta_lap' else lap)
if mode=='const': a=(1.50,-0.308,-13.6); s=(0.665,0.739,0.634)
else:             a=(1.53,-0.320,-13.8); s=(0.929,1.02,0.892)
sg=lambda rms: rms/np.sqrt(2)
Y=a[0]*np.exp(-0.5*(r/sg(s[0]))**2); G=a[1]*np.exp(-0.5*(r/sg(s[1]))**2); X=a[2]*np.exp(-0.5*(r/sg(s[2]))**2)
X0,Y0=140/9,261/140
I=lambda p: float(2*np.pi*np.sum(r*p)*dr)
def coreI(p):
    z=np.where(np.sign(p)!=np.sign(p[0]))[0]; z=z[0] if len(z) else N
    return float(2*np.pi*np.sum(r[:z]*p[:z])*dr), (z*dr)
t0=time.time(); n=int(round(T/dt)); rep=int(round(25/dt))
for k in range(1,n+1):
    nl=(X+X0)**2*(Y+Y0)
    dG=op(G,1.0)-G+X/10; dX=op(X,1.0)+G-30*X-4060/9+nl; dY=op(Y,12.0)+29*X+4060/9-nl
    G+=dt*dG; X+=dt*dX; Y+=dt*dY
    if k%rep==0 or k==n:
        ci,cr=coreI(G)
        print(f"{mode:15} t={k*dt:6.1f} core X={X[0]:+8.3f} Y={Y[0]:+6.3f} G={G[0]:+7.4f} | "
              f"core-int G={ci:+.4f} (r0={cr:.2f}) | FULL int phiG={I(G):+.4e}  int phiX={I(X):+.4e}  "
              f"wall {time.time()-t0:.0f}s", flush=True)
        if not np.isfinite(X[0]): print('diverged'); break
