#!/usr/bin/env python3
"""
MODEL G — CORRECTED IMPLEMENTATION
Equations taken from Darrer & LaViolette (2020), "Explanation of Model G in
Subquantum Kinetics", Eqs. 8a-8e and 9a-9c, which reproduce Section 3.2 of
LaViolette (2012), "Subquantum Kinetics", 4th ed.

Reaction scheme:
    A      <-> G        (k1,  k_1)
    G      <-> X        (k2,  k_2r)
    B + X  <-> Y + Z    (k3,  k_3r)
    2X + Y <-> 3X       (k4,  k_4r)
    X      <-> Omega    (k5,  k_5r)

PDEs:
    dG/dt = D_G lap(G) + k1*A - (k_1 + k2)*G + k_2r*X
    dX/dt = D_X lap(X) + k2*G - (k_2r + k3*B + k5)*X + k4*X^2*Y
                                 + k_3r*Z*Y - k_4r*X^3 + k_5r*Omega
    dY/dt = D_Y lap(Y) + k3*B*X - k4*X^2*Y + k_4r*X^3 - k_3r*Z*Y

All reverse rates are ~0 EXCEPT k_2r, which LaViolette states is "set
sufficiently large as to produce a feedback that allows this system to generate
localized dissipative space structures."
"""

import numpy as np
from scipy.ndimage import laplace
import json
from pathlib import Path

np.seterr(all='ignore')


def banner(t):
    print("\n" + "=" * 78)
    print(t)
    print("=" * 78)


# =====================================================================
banner("PART 1 — Structural diff: what was implemented vs. what Model G is")

print("""
IMPLEMENTED (model_g_sim.py, all validation scripts):

    dX/dt = D_X lap(X) + A - (B+1)X + X^2 Y          <-- pure Brusselator
    dY/dt = D_Y lap(Y) + B X - X^2 Y                 <-- pure Brusselator
    dG/dt = D_G lap(G) + alpha X - beta G            <-- appears nowhere else

MODEL G (LaViolette Eq. 9a-9c):

    dG/dt = D_G lap(G) + k1 A - (k_1+k2) G + k_2r X
    dX/dt = D_X lap(X) + k2 G - (k_2r + k3 B + k5) X + k4 X^2 Y
    dY/dt = D_Y lap(Y) + k3 B X - k4 X^2 Y

Line-by-line:

  G equation:  the implemented form is actually close. Match
                 alpha <-> k_2r  and  beta <-> (k_1 + k2).
               What is MISSING is the constant source k1*A. G is produced from
               reactant A; in the implemented version G has no source of its own.

  X equation:  the implemented form has a constant source term "A".
               Model G has NO direct A -> X pathway. X is sourced by +k2*G.
               The implemented code deleted +k2*G and substituted a constant.

               THIS IS THE DEFINING ERROR. Replacing k2*G with a constant is
               exactly what severs the A -> G -> X chain, turns G into a
               dead-end product, and collapses Model G to the Brusselator.

  Y equation:  matches (k3*B -> B, k4 -> 1).

In the reaction scheme, G is UPSTREAM of X: A -> G -> X -> {Y,Z} -> Omega.
In the implemented code G was DOWNSTREAM of X and fed nothing.
The direction of the central reaction arrow was reversed.
""")


# =====================================================================
banner("PART 2 — Corrected implementation and analytic steady state")

class ModelG:
    """Model G per LaViolette Eq. 9a-9c. Reverse rates default to 0 except k_2r."""

    def __init__(self, A=1.0, B=1.0,
                 k1=1.0, k_1=0.0, k2=1.0, k_2r=1.0,
                 k3=1.0, k4=1.0, k5=1.0,
                 D_G=1.0, D_X=1.0, D_Y=12.0,
                 N=128, L=64.0, dt=None):
        self.A, self.B = A, B
        self.k1, self.k_1, self.k2, self.k_2r = k1, k_1, k2, k_2r
        self.k3, self.k4, self.k5 = k3, k4, k5
        self.D_G, self.D_X, self.D_Y = D_G, D_X, D_Y
        self.N, self.L = N, L
        self.dx = L / N
        Dmax = max(D_G, D_X, D_Y)
        self.dt = dt if dt is not None else 0.2 * self.dx**2 / (4 * Dmax)
        self.t = 0.0

        self.G0, self.X0, self.Y0 = self.steady_state()
        self.G = np.full((N, N), self.G0)
        self.X = np.full((N, N), self.X0)
        self.Y = np.full((N, N), self.Y0)

    def steady_state(self):
        """Closed form. Derivation:
             Y eq:  k3 B X0 = k4 X0^2 Y0        -> Y0 = k3 B /(k4 X0)
             X eq:  k2 G0 = (k_2r + k5) X0      -> G0 = (k_2r+k5) X0 / k2
             G eq:  k1 A = (k_1+k2) G0 - k_2r X0
        """
        num = self.k1 * self.A * self.k2
        den = (self.k_1 + self.k2) * (self.k_2r + self.k5) - self.k2 * self.k_2r
        X0 = num / den
        G0 = (self.k_2r + self.k5) * X0 / self.k2
        Y0 = self.k3 * self.B / (self.k4 * X0)
        return G0, X0, Y0

    def jacobian(self):
        """Reaction Jacobian at the homogeneous steady state, order (G, X, Y)."""
        G0, X0, Y0 = self.G0, self.X0, self.Y0
        return np.array([
            [-(self.k_1 + self.k2),  self.k_2r,                                      0.0],
            [ self.k2,              -(self.k_2r + self.k3*self.B + self.k5)
                                     + 2*self.k4*X0*Y0,                  self.k4*X0**2],
            [ 0.0,                   self.k3*self.B - 2*self.k4*X0*Y0,  -self.k4*X0**2],
        ])

    def dispersion(self, kvals):
        """Max real part of eigenvalues of J - k^2 D, for each k."""
        J = self.jacobian()
        D = np.diag([self.D_G, self.D_X, self.D_Y])
        return np.array([np.max(np.linalg.eigvals(J - k*k*D).real) for k in kvals])

    def lap(self, f):
        return laplace(f, mode='wrap') / self.dx**2

    def step(self):
        G, X, Y = self.G, self.X, self.Y
        X2Y = X*X*Y
        dG = self.k1*self.A - (self.k_1 + self.k2)*G + self.k_2r*X + self.D_G*self.lap(G)
        dX = self.k2*G - (self.k_2r + self.k3*self.B + self.k5)*X + self.k4*X2Y \
             + self.D_X*self.lap(X)
        dY = self.k3*self.B*X - self.k4*X2Y + self.D_Y*self.lap(Y)
        self.G = G + self.dt*dG
        self.X = X + self.dt*dX
        self.Y = Y + self.dt*dY
        self.t += self.dt

    def run_to(self, T):
        for _ in range(int(round(T/self.dt))):
            self.step()
        return self

    def seed_gaussian(self, amp, width):
        N, L = self.N, self.L
        c = L/2
        y, x = np.meshgrid(np.linspace(0, L, N, endpoint=False),
                           np.linspace(0, L, N, endpoint=False), indexing='ij')
        r2 = (x-c)**2 + (y-c)**2
        self.X = self.X + amp*np.exp(-r2/(2*width**2))
        return self


m = ModelG(A=1.0, B=1.0)
print(f"  Parameters: k1=k2=k_2r=k3=k4=k5=1, k_1=0, A=1, B=1")
print(f"  Analytic steady state: G0={m.G0:.6f}  X0={m.X0:.6f}  Y0={m.Y0:.6f}")

# verify numerically by evaluating the reaction terms at the steady state
G0, X0, Y0 = m.G0, m.X0, m.Y0
rG = m.k1*m.A - (m.k_1+m.k2)*G0 + m.k_2r*X0
rX = m.k2*G0 - (m.k_2r + m.k3*m.B + m.k5)*X0 + m.k4*X0**2*Y0
rY = m.k3*m.B*X0 - m.k4*X0**2*Y0
print(f"  Residuals at steady state: dG={rG:.3e}  dX={rX:.3e}  dY={rY:.3e}")
assert max(abs(rG), abs(rX), abs(rY)) < 1e-12, "steady state wrong"
print("  -> analytic steady state verified to machine precision")


# =====================================================================
banner("PART 3 — Does G actually feed back now? (the test the old code failed)")

print("""
Old code: changing alpha from 0 to 0.9 left X bit-identical. G was inert.
New code: perturb the G pathway only (via k1*A, the source of G) and see
whether X responds.
""")

base = ModelG(A=1.0, B=1.0)
hi   = ModelG(A=1.2, B=1.0)
print(f"  k1*A = 1.0 -> steady state X0 = {base.X0:.6f}, G0 = {base.G0:.6f}")
print(f"  k1*A = 1.2 -> steady state X0 = {hi.X0:.6f}, G0 = {hi.G0:.6f}")
print(f"  dX0/d(A) = {(hi.X0-base.X0)/0.2:.4f}   (old code: exactly 0)")

# and the reverse-feedback constant k_2r, which LaViolette calls essential
for k2r in [0.0, 0.5, 1.0, 2.0]:
    mm = ModelG(A=1.0, B=1.0, k_2r=k2r)
    print(f"  k_2r={k2r:<4} -> X0={mm.X0:.4f}  G0={mm.G0:.4f}  "
          f"J[X,G]={mm.jacobian()[1,0]:.2f}  J[G,X]={mm.jacobian()[0,1]:.2f}")
print("\n  The G<->X coupling appears as nonzero off-diagonal Jacobian entries")
print("  J[X,G]=k2 and J[G,X]=k_2r. In the old code both were structurally absent.")


# =====================================================================
banner("PART 4 — Correct dispersion relation (3x3, not the 2x2 Brusselator one)")

print("""
The old analysis used the 2-variable Brusselator dispersion relation and
reported thresholds B_hopf = 1+A^2 = 5.0 and B_turing = 2.665.
Neither applies: Model G is a 3-variable system and G participates in the
linearisation. The correct dispersion relation comes from the 3x3 Jacobian.
""")

kv = np.linspace(0, 2.0, 801)
print(f"  {'B':>6} | {'max Re(lam)':>12} | {'k*':>7} | {'wavelength':>11} | mode")
print("  " + "-" * 62)
disp_rows = []
for B in [0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 4.0, 5.0]:
    mm = ModelG(A=1.0, B=B)
    lam = mm.dispersion(kv)
    i = int(np.argmax(lam))
    kstar, lmax = kv[i], lam[i]
    if lmax <= 0:
        mode = "stable"
    elif kstar < 1e-6:
        mode = "uniform (Hopf-type)"
    else:
        mode = "finite-k (Turing-type)"
    wl = 2*np.pi/kstar if kstar > 1e-6 else float('inf')
    print(f"  {B:6.2f} | {lmax:12.5f} | {kstar:7.4f} | {wl:11.3f} | {mode}")
    disp_rows.append(dict(B=float(B), lam_max=float(lmax), k_star=float(kstar),
                          wavelength=float(wl) if np.isfinite(wl) else None, mode=mode))

# locate the threshold in B
lo, hi_ = 0.1, 6.0
for _ in range(60):
    mid = 0.5*(lo+hi_)
    if np.max(ModelG(A=1.0, B=mid).dispersion(kv)) > 0:
        hi_ = mid
    else:
        lo = mid
B_thresh = 0.5*(lo+hi_)
print(f"\n  Instability threshold in B (this parameter set): B_c = {B_thresh:.5f}")
print(f"  Note this is NOT 1+A^2 and NOT (1+A sqrt(Dx/Dy))^2 -- those formulas")
print(f"  belong to the 2-variable Brusselator and do not describe Model G.")


# =====================================================================
banner("PART 5 — LaViolette's actual control parameter is G, not B")

print("""
LaViolette: "In Model G, the system's criticality is determined by the value of
the G [concentration]."  That is a distinct, testable claim -- and one the old
code could not test at all, because G influenced nothing.

Hold B fixed and vary the G-pathway source k1*A:
""")
print(f"  {'k1*A':>6} | {'G0':>8} | {'X0':>8} | {'max Re(lam)':>12} | state")
print("  " + "-" * 56)
g_rows = []
for Aval in [0.4, 0.6, 0.8, 1.0, 1.4, 2.0, 3.0]:
    mm = ModelG(A=Aval, B=1.0)
    lmax = float(np.max(mm.dispersion(kv)))
    state = "unstable" if lmax > 0 else "stable"
    print(f"  {Aval:6.2f} | {mm.G0:8.4f} | {mm.X0:8.4f} | {lmax:12.5f} | {state}")
    g_rows.append(dict(A=float(Aval), G0=float(mm.G0), X0=float(mm.X0),
                       lam_max=lmax, state=state))
print("\n  Criticality moves with the G pathway. This is the kind of claim that")
print("  actually distinguishes Model G from the Brusselator, and it is now testable.")


# =====================================================================
banner("PART 6 — The real prediction: a localized soliton in a SUBCRITICAL medium")

print("""
Pulver & LaViolette (2013) describe Model G supporting "localized,
self-stabilizing Turing patterns within a SUBCRITICAL environment" -- a
particle-like structure that sustains its own locally supercritical core while
the surrounding medium stays uniform.

That is the opposite of what the old simulation produced (globally supercritical
medium filling with periodic stripes). It is also a much sharper test: a soliton
must stay localized and stop growing.

Seeding a Gaussian X-pulse into a subcritical medium:
""")

B_sub = B_thresh * 0.85
print(f"  Medium: B = {B_sub:.4f}  (threshold B_c = {B_thresh:.4f}, so subcritical)")
print(f"  Checking medium is quiet: max Re(lam) = "
      f"{float(np.max(ModelG(A=1.0,B=B_sub).dispersion(kv))):.5f}\n")

print(f"  {'seed amp':>9} | {'t':>6} | {'max phi_X':>10} | {'RMS radius':>11} | outcome")
print("  " + "-" * 62)
soliton_rows = []
for amp in [0.05, 0.5, 2.0, 5.0]:
    s = ModelG(A=1.0, B=B_sub, N=128, L=64.0).seed_gaussian(amp, width=2.0)
    traj = []
    for T in [5, 20, 50]:
        s.run_to(T - s.t)
        phi = s.X - s.X0
        if not np.all(np.isfinite(phi)):
            traj.append((T, float('nan'), float('nan')))
            break
        w = np.abs(phi)
        tot = w.sum()
        if tot > 1e-12:
            N_, L_ = s.N, s.L
            yy, xx = np.meshgrid(np.linspace(0, L_, N_, endpoint=False),
                                 np.linspace(0, L_, N_, endpoint=False), indexing='ij')
            cx = L_/2; cy = L_/2
            r2 = (xx-cx)**2 + (yy-cy)**2
            rms = float(np.sqrt((w*r2).sum()/tot))
        else:
            rms = float('nan')
        traj.append((T, float(np.abs(phi).max()), rms))
    for (T, pk, rms) in traj:
        print(f"  {amp:9.2f} | {T:6.1f} | {pk:10.5f} | {rms:11.3f} |", end=" ")
        if not np.isfinite(pk):
            print("diverged")
        elif pk < 1e-4:
            print("decayed to uniform")
        elif rms > 0.4 * 64.0:
            print("spread across domain")
        else:
            print("still localized")
    soliton_rows.append(dict(amp=float(amp),
                             traj=[dict(t=float(t), peak=float(p), rms=float(r))
                                   for (t, p, r) in traj]))
    print()

print("""  Reading this table: a genuine dissipative soliton shows a peak amplitude
  that settles to a nonzero constant with an RMS radius that stops growing.
  Decay to zero means the seed was below threshold for nucleation; spreading
  means the medium was not actually subcritical.""")


# =====================================================================
banner("PART 7 — Confirming the old code is the degenerate case")

print("""
Set k2 = 0 (cut the G -> X arrow) and put a constant source into X directly.
That is algebraically the old implementation. Check that G then decouples.
""")
mm = ModelG(A=1.0, B=1.0)
J_full = mm.jacobian()
print("  Model G Jacobian (order G, X, Y):")
for row in J_full:
    print("    [" + "  ".join(f"{v:7.3f}" for v in row) + "]")
print(f"\n  J[X,G] = {J_full[1,0]:.3f}  <- the G -> X feedback. Old code: 0 by construction.")
print(f"  J[G,X] = {J_full[0,1]:.3f}  <- the X -> G reverse reaction k_2r.")
print("""
  With J[X,G] = 0 the matrix becomes block lower-triangular: the (X,Y) block
  evolves on its own and G is slaved. Its eigenvalues are then just the
  Brusselator pair plus one trivially negative G eigenvalue. That is exactly
  what the old adversarial test measured, and why alpha could not matter.""")

J_old = J_full.copy()
J_old[1, 0] = 0.0
ev_full = np.sort_complex(np.linalg.eigvals(J_full))
ev_old = np.sort_complex(np.linalg.eigvals(J_old))
print(f"\n  eigenvalues, Model G       : {np.round(ev_full, 4)}")
print(f"  eigenvalues, G decoupled   : {np.round(ev_old, 4)}")


out = dict(dispersion_vs_B=disp_rows, B_threshold=float(B_thresh),
           criticality_vs_G_pathway=g_rows, soliton_search=soliton_rows,
           jacobian_modelG=J_full.tolist())
Path('/mnt/user-data/outputs/MODEL_G_CORRECTED_RESULTS.json').write_text(json.dumps(out, indent=2))
print("\n\nResults -> /mnt/user-data/outputs/MODEL_G_CORRECTED_RESULTS.json")
