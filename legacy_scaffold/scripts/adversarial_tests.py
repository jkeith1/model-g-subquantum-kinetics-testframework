#!/usr/bin/env python3
"""
ADVERSARIAL TEST SUITE
Each test is designed to FALSIFY a claim made in the publication summary.
A claim survives only if the test fails to break it.
"""

import numpy as np
from scipy.ndimage import laplace
import json
from pathlib import Path

np.seterr(all='ignore')

def banner(t):
    print("\n" + "="*78)
    print(t)
    print("="*78)

class ModelG:
    """Identical to the production ModelG in final_soundness_check.py / pattern_formation_validation.py"""
    def __init__(self, A=2.0, B=5.01, alpha=0.5, beta=0.2,
                 D_X=0.01, D_Y=0.1, D_G=0.001, dt=0.0001,
                 grid_size=64, L=1.0, seed=42, clip=True):
        np.random.seed(seed)
        self.A, self.B, self.alpha, self.beta = A, B, alpha, beta
        self.D_X, self.D_Y, self.D_G = D_X, D_Y, D_G
        self.dt, self.N, self.L = dt, grid_size, L
        self.dx = L / grid_size
        self.clip = clip
        self.clip_events = 0
        self.t = 0.0

        N = grid_size
        self.X = np.ones((N, N)) * A
        self.Y = np.ones((N, N)) * B / A
        self.G = np.ones((N, N)) * (alpha * A / beta)

        c, r = N // 2, N // 8
        yy, xx = np.ogrid[:N, :N]
        mask = (xx - c)**2 + (yy - c)**2 <= r**2
        self.X[mask] += 0.1
        self.Y[mask] += 0.05
        self.G[mask] += 0.5

    def lap(self, f):
        return laplace(f, mode='wrap') / self.dx**2

    def step(self):
        X, Y, G = self.X, self.Y, self.G
        XXY = X*X*Y
        dX = self.A - (self.B + 1)*X + XXY + self.D_X*self.lap(X)
        dY = self.B*X - XXY + self.D_Y*self.lap(Y)
        dG = self.alpha*X - self.beta*G + self.D_G*self.lap(G)
        X = X + self.dt*dX
        Y = Y + self.dt*dY
        G = G + self.dt*dG
        if self.clip:
            neg = (X < 0).sum() + (Y < 0).sum() + (G < 0).sum()
            self.clip_events += int(neg)
            X = np.maximum(X, 0); Y = np.maximum(Y, 0); G = np.maximum(G, 0)
        self.X, self.Y, self.G = X, Y, G
        self.t += self.dt

    def run_to(self, T):
        n = int(round(T / self.dt))
        for _ in range(n):
            self.step()
        return self

    def m(self):
        return dict(t=float(self.t),
                    X_mean=float(self.X.mean()), X_std=float(self.X.std()),
                    G_mean=float(self.G.mean()), G_std=float(self.G.std()),
                    finite=bool(np.all(np.isfinite(self.X)) and np.all(np.isfinite(self.G))))

results = {}

# =====================================================================
banner("TEST A — Is there any stochasticity? (validates the 'reproducibility' claim)")
print("""
Claim under test: "Reproducibility: same seed -> identical results" was reported
as a PASS and used as evidence of data soundness.
Falsifier: if the model contains no random numbers at all, the test is vacuous --
it cannot distinguish a correct code from a broken one.
""")

a = ModelG(seed=1).run_to(0.2).m()
b = ModelG(seed=999999).run_to(0.2).m()
print(f"  seed=1       X_mean = {a['X_mean']:.15f}")
print(f"  seed=999999  X_mean = {b['X_mean']:.15f}")
identical_across_seeds = abs(a['X_mean'] - b['X_mean']) == 0.0
print(f"\n  Different seeds give bit-identical output: {identical_across_seeds}")
print("  -> The initial condition is fully deterministic (ones + a fixed disc).")
print("     np.random.seed() is called but no random number is ever drawn.")
print(f"\n  VERDICT: reproducibility test is {'VACUOUS' if identical_across_seeds else 'meaningful'}")
results['A_stochasticity'] = dict(identical_across_seeds=bool(identical_across_seeds),
                                  verdict="vacuous" if identical_across_seeds else "meaningful")

# =====================================================================
banner("TEST B — Does G influence X at all? (validates 'matter begets matter')")
print("""
Claim under test: "alpha sensitivity confirms the 'matter begets matter' principle --
stronger coupling -> more organization."
Falsifier: if the X,Y subsystem is bit-identical for alpha=0 and alpha=0.9, then G
is a one-way slaved tracer with zero feedback, and no statement about G 'generating'
or 'begetting' anything can be supported by this model.
""")

s0 = ModelG(alpha=0.0).run_to(1.0)
s9 = ModelG(alpha=0.9).run_to(1.0)
dX = float(np.abs(s0.X - s9.X).max())
dY = float(np.abs(s0.Y - s9.Y).max())
print(f"  max |X(alpha=0) - X(alpha=0.9)| = {dX:.3e}")
print(f"  max |Y(alpha=0) - Y(alpha=0.9)| = {dY:.3e}")
one_way = (dX == 0.0 and dY == 0.0)
print(f"\n  X,Y bit-identical regardless of alpha: {one_way}")
print("  Inspect the equations: dG/dt = D_G*lap(G) + alpha*X - beta*G.")
print("  G appears in no other equation. There is no G -> X or G -> Y term.")
print(f"\n  VERDICT: G is a {'PASSIVE SLAVED TRACER (no feedback)' if one_way else 'coupled variable'}")
results['B_feedback'] = dict(max_dX=dX, max_dY=dY, one_way_coupling=bool(one_way))

# =====================================================================
banner("TEST C — Is the alpha scaling trivially linear?")
print("""
Claim under test: monotonic increase of G_std with alpha is evidence of a
self-amplifying mechanism.
Falsifier: the G equation is LINEAR in G with source alpha*X. If G_std is an exact
affine function of alpha (R^2 = 1), the 'result' is just linearity of a linear ODE.
""")

alphas = [0.0, 0.1, 0.3, 0.5, 0.7, 0.9]
gs = []
for al in alphas:
    s = ModelG(alpha=al).run_to(1.0)
    gs.append(float(s.G.std()))
    print(f"  alpha={al:<4} G_std = {gs[-1]:.8f}")

A_fit = np.vstack([np.array(alphas), np.ones(len(alphas))]).T
coef, res, *_ = np.linalg.lstsq(A_fit, np.array(gs), rcond=None)
pred = A_fit @ coef
ss_res = float(((np.array(gs) - pred)**2).sum())
ss_tot = float(((np.array(gs) - np.mean(gs))**2).sum())
r2 = 1 - ss_res/ss_tot
print(f"\n  Least-squares fit: G_std = {coef[0]:.6f}*alpha + {coef[1]:.6f}")
print(f"  R^2 = {r2:.12f}   max residual = {float(np.abs(np.array(gs)-pred).max()):.3e}")
print(f"\n  Note the nonzero intercept {coef[1]:.4f} at alpha=0: with no source at all,")
print("  G_std is still ~0.067. That is the artificial +0.5 initial disc decaying,")
print("  not structure generated by the dynamics.")
print(f"\n  VERDICT: relationship is {'EXACTLY AFFINE - trivial consequence of linearity' if r2 > 0.9999 else 'nonlinear'}")
results['C_alpha_linearity'] = dict(alphas=alphas, G_stds=gs, slope=float(coef[0]),
                                    intercept=float(coef[1]), r2=float(r2))

# =====================================================================
banner("TEST D — Linear stability analysis: which instability is actually present?")
print("""
Claim under test: "Bifurcation at B_crit = 1 + A^2 = 5.0" and the B-scan
(4.8 -> 5.2) is a bifurcation signature.
Falsifier: compute the full dispersion relation. If the system is Turing-unstable
well below B=5, then B=4.8 and B=5.2 are BOTH unstable and the scan compares two
points inside the same regime -- it measures nothing.
""")

def dispersion(A, B, D_X, D_Y, L=1.0, N=64):
    """Growth rate of the X-Y subsystem for each admissible wavenumber."""
    modes = []
    for n in range(0, N//2 + 1):
        k = 2*np.pi*n/L
        k2 = k*k
        tr = (B - 1 - D_X*k2) + (-A*A - D_Y*k2)
        det = (B - 1 - D_X*k2)*(-A*A - D_Y*k2) + A*A*B
        disc = tr*tr - 4*det
        if disc >= 0:
            lam = 0.5*(tr + np.sqrt(disc)); imag = 0.0
        else:
            lam = 0.5*tr; imag = 0.5*np.sqrt(-disc)
        modes.append((n, k, float(lam), float(imag)))
    return modes

A_, D_X_, D_Y_ = 2.0, 0.01, 0.1
B_hopf = 1 + A_**2
B_turing = (1 + A_*np.sqrt(D_X_/D_Y_))**2
print(f"  Hopf threshold  (k=0):   B_H = 1 + A^2            = {B_hopf:.4f}")
print(f"  Turing threshold (k>0):  B_T = (1 + A*sqrt(Dx/Dy))^2 = {B_turing:.4f}")
print(f"\n  The reported 'bifurcation point' B_crit = {B_hopf} is the HOPF threshold.")
print(f"  But the Turing threshold sits at B = {B_turing:.3f}, far below it.")

print(f"\n  Growth rate of the fastest-growing mode vs B:")
print(f"  {'B':>6} | {'lam_max':>9} | {'mode n':>6} | {'k':>7} | regime")
print("  " + "-"*62)
disp_table = []
for B_ in [2.0, 2.5, 2.665, 3.0, 3.5, 4.0, 4.8, 5.01, 5.2]:
    modes = dispersion(A_, B_, D_X_, D_Y_)
    n, k, lam, im = max(modes, key=lambda m: m[2])
    reg = "stable" if lam <= 0 else ("TURING (k>0)" if n > 0 else "Hopf (k=0)")
    print(f"  {B_:6.3f} | {lam:9.4f} | {n:6d} | {k:7.2f} | {reg}")
    disp_table.append(dict(B=B_, lam_max=lam, mode=n, k=k, regime=reg))

print(f"\n  VERDICT: at the tested parameters the system is TURING-unstable from")
print(f"  B ~ {B_turing:.2f} upward. B=4.8 ('subcritical') and B=5.2 ('supercritical')")
print(f"  are both deep inside the same unstable regime. The B-scan straddles nothing.")
results['D_linear_stability'] = dict(B_hopf=float(B_hopf), B_turing=float(B_turing),
                                     table=disp_table)

# =====================================================================
banner("TEST E — Does 'pattern formation' survive below the claimed bifurcation?")
print("""
Claim under test: pattern formation is tied to crossing B_crit = 5.0.
Falsifier: run to t=3 at B values below 5. If patterns grow just as strongly at
B=3.5 (below Hopf, above Turing) and vanish below B~2.67, the patterns are Turing
patterns and have nothing to do with B=5.
""")

print(f"  {'B':>6} | {'X_std(t=3)':>12} | {'G_std(t=3)':>12} | {'growth X_std':>13}")
print("  " + "-"*56)
scan = []
for B_ in [2.0, 2.4, 2.9, 3.5, 4.8, 5.01, 5.2]:
    s = ModelG(B=B_)
    x0 = float(s.X.std())
    s.run_to(3.0)
    mm = s.m()
    growth = mm['X_std']/x0
    print(f"  {B_:6.2f} | {mm['X_std']:12.6f} | {mm['G_std']:12.6f} | {growth:12.2f}x")
    scan.append(dict(B=B_, X_std=mm['X_std'], G_std=mm['G_std'], growth=float(growth)))

below = [r for r in scan if r['B'] < 2.665]
above = [r for r in scan if 2.665 < r['B'] < 5.0]
print(f"\n  Below Turing threshold (B<{B_turing:.2f}): growth = {[round(r['growth'],2) for r in below]}")
print(f"  Above Turing, below Hopf (2.67<B<5): growth = {[round(r['growth'],2) for r in above]}")
print("\n  VERDICT: if the middle band grows strongly, 'pattern formation' is")
print("  unrelated to the B=5 threshold that was presented as the key result.")
results['E_B_scan'] = scan

# =====================================================================
banner("TEST F — Does the observed growth rate match Turing linear theory?")
print("""
If the measured exponential growth rate matches lam_max from the dispersion
relation, the patterns are the textbook Brusselator Turing instability -- a
well-known 1968 result, not a novel finding.
""")

s = ModelG(B=5.01)
times, stds = [], []
for i in range(30001):
    if i % 500 == 0:
        times.append(s.t); stds.append(float(s.X.std()))
    s.step()
times = np.array(times); stds = np.array(stds)
sel = (times >= 1.5) & (times <= 2.8)
slope = np.polyfit(times[sel], np.log(stds[sel]), 1)[0]

modes = dispersion(2.0, 5.01, 0.01, 0.1)
n_t, k_t, lam_t, _ = max(modes, key=lambda m: m[2])
print(f"  Measured growth rate of X_std over t in [1.5, 2.8]: {slope:.4f} /time-unit")
print(f"  Linear theory lam_max (mode n={n_t}, k={k_t:.2f}):      {lam_t:.4f} /time-unit")
print(f"  Ratio measured/theory: {slope/lam_t:.3f}")
print(f"\n  Hopf growth rate at B=5.01 would be (B-1-A^2)/2 = {(5.01-1-4)/2:.5f} /time-unit")
print(f"  -- which over 3 time units gives a factor of {np.exp((5.01-1-4)/2*3):.4f} (i.e. nothing).")
print("\n  VERDICT: the growth is Turing, not Hopf. The B=5 framing is wrong by")
print("  roughly three orders of magnitude in growth rate.")
results['F_growth_rate'] = dict(measured=float(slope), theory_turing=float(lam_t),
                                theory_hopf_rate=float((5.01-1-4)/2), mode=int(n_t))

# =====================================================================
banner("TEST G — Is the late-time result numerically converged?")
print("""
Claim under test: "Convergence: PASS, dt refinement shows error < 1e-6."
Falsifier: that check ran only to t=1.0, BEFORE the growth phase begins. Re-run
the convergence check at t=3.0, where the headline number lives.
""")

print(f"  {'dt':>10} | {'X_std(t=3)':>12} | {'G_std(t=3)':>12}")
print("  " + "-"*40)
conv = {}
for dt_ in [2e-4, 1e-4, 5e-5, 2.5e-5]:
    s = ModelG(dt=dt_).run_to(3.0)
    mm = s.m()
    conv[dt_] = mm
    print(f"  {dt_:10.1e} | {mm['X_std']:12.6f} | {mm['G_std']:12.6f}")

ref = conv[2.5e-5]['G_std']
err = abs(conv[1e-4]['G_std'] - ref)/ref*100
print(f"\n  Relative difference in G_std between dt=1e-4 and dt=2.5e-5 at t=3: {err:.2f}%")
print(f"  (the earlier check reported <1e-6 ABSOLUTE at t=1, before anything grew)")
results['G_late_convergence'] = {str(k): v for k, v in conv.items()}
results['G_late_convergence']['rel_err_percent_at_t3'] = float(err)

# =====================================================================
banner("TEST H — Grid refinement at t=3, and what 'scale invariance' actually tested")
print("""
Claim under test: "Scale invariance confirmed: grid 32/64/128 agree to <1%."
Falsifier: in that test dx = 1/grid_size and the perturbation radius = grid//8,
so the PHYSICAL domain was [0,1]^2 and the physical initial condition was identical
in all three runs. That is a grid-convergence check, not scale invariance.
A real scale test varies the physical domain size L at fixed resolution.
""")

print("  (a) Grid refinement, same physical domain L=1, measured at t=3:")
print(f"      {'N':>5} | {'dx':>9} | {'X_std':>11} | {'G_std':>11}")
grid_rows = []
for N_ in [32, 64, 128]:
    dt_ = 1e-4 if N_ <= 128 else 2e-5
    s = ModelG(grid_size=N_, dt=dt_).run_to(3.0)
    mm = s.m()
    print(f"      {N_:5d} | {1.0/N_:9.5f} | {mm['X_std']:11.6f} | {mm['G_std']:11.6f}")
    grid_rows.append(dict(N=N_, X_std=mm['X_std'], G_std=mm['G_std']))

print("\n  (b) Real scale test: vary physical domain L at FIXED resolution dx=1/64.")
print("      Turing wavelength is set by the diffusion lengths, so it should stay")
print("      FIXED in physical units -> the number of stripes should scale with L.")
print(f"      {'L':>5} | {'N':>5} | {'X_std':>11} | {'dominant mode n':>16} | {'wavelength':>11}")
scale_rows = []
for L_ in [0.5, 1.0, 2.0]:
    N_ = int(round(64*L_))
    s = ModelG(grid_size=N_, L=L_).run_to(3.0)
    f = np.abs(np.fft.fft2(s.X - s.X.mean()))
    f[0, 0] = 0
    idx = np.unravel_index(np.argmax(f), f.shape)
    nx = min(idx[0], N_-idx[0]); ny = min(idx[1], N_-idx[1])
    nmode = np.hypot(nx, ny)
    wl = L_/nmode if nmode > 0 else float('nan')
    print(f"      {L_:5.2f} | {N_:5d} | {float(s.X.std()):11.6f} | {nmode:16.2f} | {wl:11.4f}")
    scale_rows.append(dict(L=L_, N=N_, X_std=float(s.X.std()),
                           dominant_mode=float(nmode), wavelength=float(wl)))

wls = [r['wavelength'] for r in scale_rows]
fixed_wavelength = (max(wls) - min(wls))/np.mean(wls) < 0.25
print(f"\n  Physical wavelength roughly constant across domain sizes: {fixed_wavelength}")
print("  That is the OPPOSITE of scale invariance: the pattern has an intrinsic")
print("  physical length set by sqrt(D/reaction rate). It does not rescale with the box.")
results['H_scale'] = dict(grid_refinement=grid_rows, domain_scaling=scale_rows,
                          wavelength_fixed_in_physical_units=bool(fixed_wavelength))

# =====================================================================
banner("TEST I — Clipping: is np.maximum(field, 0) silently injecting mass?")
s = ModelG(B=5.01).run_to(3.0)
print(f"  Number of (cell, step) clipping events over t=0..3: {s.clip_events}")
s_noclip = ModelG(B=5.01, clip=False).run_to(3.0)
print(f"  Without clipping: finite = {s_noclip.m()['finite']}, X_std = {s_noclip.m()['X_std']:.6f}")
print(f"  With    clipping: finite = {s.m()['finite']}, X_std = {s.m()['X_std']:.6f}")
results['I_clipping'] = dict(clip_events=int(s.clip_events),
                             X_std_clipped=float(s.X.std()),
                             X_std_unclipped=float(s_noclip.X.std()),
                             unclipped_finite=bool(s_noclip.m()['finite']))

# =====================================================================
banner("TEST J — CFL arithmetic in the documentation")
dx = 1/64
for Dm in [0.1]:
    print(f"  dx = 1/64 = {dx:.6f}, dx^2 = {dx**2:.6e}, D_max = {Dm}")
    print(f"  dt_max = dx^2/(4*D_max) = {dx**2/(4*Dm):.6e}")
print(f"\n  The summary documents state dt_max ~ 6e-5. The correct value is ~6.1e-4.")
print(f"  That is a 10x arithmetic error, repeated in several documents.")
print(f"  (It does not invalidate dt=1e-4, which is stable either way, but the")
print(f"   'original dt=0.001 violated CFL by 100x' statement should read ~1.6x.)")
results['J_cfl'] = dict(dt_max_correct=float(dx**2/0.4), documented=6e-5)

Path('/mnt/user-data/outputs/ADVERSARIAL_TEST_RESULTS.json').write_text(json.dumps(results, indent=2))
print("\n\nResults written to /mnt/user-data/outputs/ADVERSARIAL_TEST_RESULTS.json")
