#!/usr/bin/env python3
"""
SOLITON PROBE for Model G.

Tests the precondition for LaViolette's distinctive claim (localized
self-stabilizing structures in a subcritical medium): is the pattern-forming
bifurcation SUBCRITICAL?

Method (quench test):
  1. find the linear threshold B_c from the 3x3 dispersion relation
  2. saturate a pattern at 1.25*B_c
  3. instantaneously drop B below threshold and hold
  4. amplitude plateaus at nonzero -> SUBCRITICAL, bistable, solitons possible
     amplitude decays to zero     -> SUPERCRITICAL, no localized states

This is decisive and cheap. It is NOT a hysteresis sweep: near threshold the
relaxation rate goes to zero, so sweeps show spurious "bistability" that is
only critical slowing down. The quench holds a fixed parameter long enough for
the transient to resolve.

Integrator: Strang splitting, diffusion exact in Fourier space, Heun for
reaction. Verified against the analytic dispersion relation to 0.05% at dt=0.01.

Usage:
    from soliton_probe import probe
    B_c, amp_saturated, amp_after_quench = probe(D_G=0.1, k_2r=8.0)
"""
import numpy as np
np.seterr(all='ignore')


class ModelG1D:
    """LaViolette Eq.9a-9c, 1D, k1=k2=k3=k4=k5=1, k_1=0, reverse rates 0 but k_2r.
       Homogeneous steady state: X0=A, G0=(k_2r+1)A, Y0=B/A"""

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
            self.B = saved
            return None
        for _ in range(50):
            mid = 0.5 * (lo + hi)
            self.B = mid
            if self.lam_max()[0] > 0:
                hi = mid
            else:
                lo = mid
        self.B = saved
        return 0.5 * (lo + hi)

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


def probe(A=1.0, k_2r=1.0, D_G=1.0, D_X=1.0, D_Y=12.0,
          N=128, L=64.0, dt=0.01, sat=400.0, hold=1200.0, quench=0.93):
    """Returns (B_c, saturated amplitude, amplitude after quench).
       amplitude after quench > ~1e-2 means SUBCRITICAL."""
    m0 = ModelG1D(A=A, k_2r=k_2r, D_G=D_G, D_X=D_X, D_Y=D_Y, N=N, L=L, dt=dt)
    bc = m0.B_crit()
    if bc is None:
        return None, None, None
    m = ModelG1D(A=A, B=1.25 * bc, k_2r=k_2r, D_G=D_G, D_X=D_X, D_Y=D_Y,
                 N=N, L=L, dt=dt)
    rng = np.random.default_rng(1)
    m.X = m.X + 1e-3 * rng.standard_normal(m.N)
    try:
        m.run(sat)
    except FloatingPointError:
        return bc, float('nan'), float('nan')
    a_sat = m.amp()
    m.B = quench * bc
    try:
        m.run(hold)
    except FloatingPointError:
        return bc, a_sat, float('nan')
    return bc, a_sat, m.amp()


def verify_integrator():
    """Growth rate of a seeded mode vs the analytic dispersion relation."""
    m0 = ModelG1D(k_2r=1.0)
    bc = m0.B_crit()
    m = ModelG1D(B=bc * 1.05, k_2r=1.0)
    x = np.linspace(0, m.L, m.N, endpoint=False)
    m.X = m.X + 1e-8 * np.cos(2 * np.pi * 10 * x / m.L)
    th = float(np.max(np.linalg.eigvals(
        m.jac() - (2 * np.pi * 10 / m.L) ** 2 * np.diag(m.D)).real))
    m.run(60.0); a0 = float(np.abs(np.fft.rfft(m.X - m.X.mean())[10]))
    m.run(60.0); a1 = float(np.abs(np.fft.rfft(m.X - m.X.mean())[10]))
    return np.log(a1 / a0) / 60.0, th


if __name__ == "__main__":
    meas, th = verify_integrator()
    print(f"integrator check: measured {meas:.6f} vs theory {th:.6f} "
          f"(ratio {meas/th:.5f})")
    print(f"\n{'D_G':>7} {'k_2r':>6} | {'B_c':>8} | {'amp sat':>8} | "
          f"{'after quench':>13} | verdict")
    print("-" * 66)
    for D_G in [0.1, 1.0, 10.0]:
        for r in [0.5, 2.0, 8.0]:
            bc, a, q = probe(D_G=D_G, k_2r=r)
            if bc is None:
                print(f"{D_G:7.2f} {r:6.2f} |  (no instability)")
                continue
            v = ("diverged" if not np.isfinite(q)
                 else "** SUBCRITICAL **" if q > 1e-2 else "supercritical")
            print(f"{D_G:7.2f} {r:6.2f} | {bc:8.4f} | {a:8.4f} | {q:13.3e} | {v}")
