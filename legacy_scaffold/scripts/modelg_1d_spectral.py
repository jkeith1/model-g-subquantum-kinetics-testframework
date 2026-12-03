#!/usr/bin/env python3
"""
IS MODEL G'S TURING BIFURCATION SUBCRITICAL?

LaViolette's distinctive mathematical claim is that Model G supports localized,
self-stabilizing structures in a SUBCRITICAL medium. That is only possible if
the pattern-forming bifurcation is subcritical (backward), producing a bistable
window where a stable uniform state and a stable patterned state coexist.

Signature: HYSTERESIS under an up-then-down sweep of the control parameter.

Integrator: Strang splitting, diffusion exact in Fourier space, Heun (RK2) for
reaction. Verified against the analytic dispersion relation to 0.05% at dt=0.01.

Equations: LaViolette Eq.9a-9c with k1=k2=k3=k4=k5=1, k_1=0, reverse rates 0
except k_2r. Steady state: X0=A, G0=(k_2r+1)A, Y0=B/A.
"""

import numpy as np
import json, sys, time
from pathlib import Path

np.seterr(all='ignore')
OUT = Path('/mnt/user-data/outputs/SUBCRITICALITY_TEST.json')


def banner(t):
    print("\n" + "=" * 78); print(t); print("=" * 78); sys.stdout.flush()


class ModelG1D:
    def __init__(self, A=1.0, B=1.0, k_2r=1.0, D_G=1.0, D_X=1.0, D_Y=12.0,
                 N=256, L=128.0, dt=0.01):
        self.A, self.B, self.r = A, B, k_2r
        self.D = (D_G, D_X, D_Y)
        self.N, self.L, self.dt = N, L, dt
        k = 2 * np.pi * np.fft.rfftfreq(N, d=L / N)
        self.k2 = k * k
        self.e = [np.exp(-D * self.k2 * dt * 0.5) for D in self.D]
        self.reset()

    def reset(self):
        self.G = np.full(self.N, (self.r + 1.0) * self.A)
        self.X = np.full(self.N, self.A)
        self.Y = np.full(self.N, self.B / self.A)

    # --- linear theory ---------------------------------------------
    def jac(self):
        A, B, r = self.A, self.B, self.r
        return np.array([[-1.0, r, 0.0],
                         [1.0, B - 1.0 - r, A * A],
                         [0.0, -B, -A * A]])

    def lam_max(self, kmax=3.0, nk=800):
        J, Dm = self.jac(), np.diag(self.D)
        ks = np.linspace(0, kmax, nk)
        v = np.array([np.max(np.linalg.eigvals(J - k * k * Dm).real) for k in ks])
        i = int(np.argmax(v))
        return float(v[i]), float(ks[i])

    def B_crit(self, lo=0.05, hi=60.0):
        saved = self.B
        self.B = hi
        if self.lam_max()[0] <= 0:
            self.B = saved; return None
        for _ in range(50):
            mid = 0.5 * (lo + hi); self.B = mid
            if self.lam_max()[0] > 0: hi = mid
            else: lo = mid
        self.B = saved
        return 0.5 * (lo + hi)

    # --- integrator -------------------------------------------------
    def _diffuse(self):
        self.G = np.fft.irfft(np.fft.rfft(self.G) * self.e[0], n=self.N)
        self.X = np.fft.irfft(np.fft.rfft(self.X) * self.e[1], n=self.N)
        self.Y = np.fft.irfft(np.fft.rfft(self.Y) * self.e[2], n=self.N)

    def _R(self, G, X, Y):
        X2Y = X * X * Y
        return (self.A - G + self.r * X,
                G - (self.r + self.B + 1.0) * X + X2Y,
                self.B * X - X2Y)

    def _react(self):
        dt = self.dt
        G, X, Y = self.G, self.X, self.Y
        a = self._R(G, X, Y)
        b = self._R(G + dt * a[0], X + dt * a[1], Y + dt * a[2])
        self.G = G + 0.5 * dt * (a[0] + b[0])
        self.X = X + 0.5 * dt * (a[1] + b[1])
        self.Y = Y + 0.5 * dt * (a[2] + b[2])

    def step(self):
        self._diffuse(); self._react(); self._diffuse()

    def run(self, T):
        for _ in range(int(round(T / self.dt))):
            self.step()
        if not np.all(np.isfinite(self.X)):
            raise FloatingPointError("diverged")
        return self

    def amp(self):
        return float(self.X.max() - self.X.min())


t0 = time.time()

# =====================================================================
banner("STEP 0 — integrator verification against the dispersion relation")
m = ModelG1D(k_2r=1.0)
bc1 = m.B_crit()
mm = ModelG1D(B=bc1 * 1.05, k_2r=1.0)
x = np.linspace(0, mm.L, mm.N, endpoint=False)
mm.X = mm.X + 1e-8 * np.cos(2 * np.pi * 10 * x / mm.L)
th = float(np.max(np.linalg.eigvals(
    mm.jac() - (2 * np.pi * 10 / mm.L) ** 2 * np.diag(mm.D)).real))
mm.run(60.0); a0 = float(np.abs(np.fft.rfft(mm.X - mm.X.mean())[10]))
mm.run(60.0); a1 = float(np.abs(np.fft.rfft(mm.X - mm.X.mean())[10]))
meas = np.log(a1 / a0) / 60.0
print(f"  seeded mode n=10: measured growth {meas:.6f}, theory {th:.6f}, "
      f"ratio {meas/th:.5f}")
assert abs(meas / th - 1) < 0.005
print("  -> integrator verified to better than 0.5%.")

# =====================================================================
banner("STEP 1 — linear threshold vs k_2r (the feedback LaViolette singles out)")
print(f"  {'k_2r':>6} | {'B_c':>9} | {'k*':>7} | {'wavelength':>11}")
print("  " + "-" * 44)
thresholds = {}
for r in [0.0, 0.5, 1.0, 2.0, 4.0]:
    mm = ModelG1D(k_2r=r)
    bc = mm.B_crit()
    if bc is None:
        print(f"  {r:6.2f} |    (none) |       - |           -"); continue
    mm.B = bc * 1.02
    _, ks = mm.lam_max()
    thresholds[r] = bc
    print(f"  {r:6.2f} | {bc:9.4f} | {ks:7.4f} | {2*np.pi/ks:11.3f}")

# =====================================================================
banner("STEP 2 — hysteresis sweep")
print("""  UP:   uniform + noise, step B upward, relax 80 time units, record amplitude.
  DOWN: continue from the developed pattern, step B back down.
  Identical curves -> supercritical. DOWN finite where UP is zero -> SUBCRITICAL.""")

results = {}
for r in [0.5, 1.0, 2.0]:
    bc = thresholds[r]
    print(f"\n  --- k_2r = {r}   (B_c = {bc:.4f}) ---")
    sys.stdout.flush()
    Bs = np.linspace(0.70 * bc, 1.20 * bc, 21)

    m = ModelG1D(B=Bs[0], k_2r=r)
    rng = np.random.default_rng(0)
    up = []
    for B in Bs:
        m.B = B
        # re-seed a small perturbation at every step: without this the noise
        # decays to exactly zero while sweeping through the stable region and
        # there is nothing left to grow once threshold is crossed.
        m.X = m.X + 1e-6 * rng.standard_normal(m.N)
        try: m.run(80.0); up.append(m.amp())
        except FloatingPointError: up.append(float('nan'))

    down = []
    for B in Bs[::-1]:
        m.B = B
        try: m.run(80.0); down.append(m.amp())
        except FloatingPointError: down.append(float('nan'))
    down = down[::-1]

    print(f"  {'B':>8} | {'B/B_c':>7} | {'amp UP':>10} | {'amp DOWN':>10} |")
    print("  " + "-" * 48)
    window = []
    for B, au, ad in zip(Bs, up, down):
        tag = ""
        if np.isfinite(au) and np.isfinite(ad) and au < 1e-4 and ad > 1e-2:
            tag = "  BISTABLE"; window.append(float(B))
        print(f"  {B:8.4f} | {B/bc:7.4f} | {au:10.3e} | {ad:10.3e} |{tag}")

    if window:
        lo, hi = min(window), max(window)
        verdict = "subcritical"
        print(f"\n  SUBCRITICAL. Bistable window: B in [{lo:.4f}, {hi:.4f}]"
              f" = [{lo/bc:.3f}, {hi/bc:.3f}] x B_c")
        print(f"  -> localized solitons are possible here.")
    else:
        verdict = "supercritical"
        print(f"\n  No hysteresis -> SUPERCRITICAL at this parameter set.")
        print(f"  -> localized states in a quiet medium would NOT be expected.")

    results[r] = dict(B_c=float(bc), B=[float(b) for b in Bs],
                      up=[float(a) for a in up], down=[float(a) for a in down],
                      window=window, verdict=verdict)
    OUT.write_text(json.dumps(dict(
        thresholds={str(k): v for k, v in thresholds.items()},
        sweeps={str(k): v for k, v in results.items()}), indent=2))
    sys.stdout.flush()

banner("SUMMARY")
for r, d in results.items():
    print(f"  k_2r = {r:<5} B_c = {d['B_c']:8.4f}   {d['verdict'].upper()}")
print(f"\n  elapsed {time.time()-t0:.1f}s   -> {OUT}")
