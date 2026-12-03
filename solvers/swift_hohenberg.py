#!/usr/bin/env python3
"""
Swift-Hohenberg equation, 1D periodic domain:

    du/dt = r*u - (1 + d^2/dx^2)^2 u - u^3

This is structurally different from Model G / Brusselator: a single field,
fourth-order spatial operator, not a two-species reaction-diffusion system.
It is also the canonical equation amplitude-equation theory was derived
FROM, so unlike the previous two systems (where we only had the functional
form amp~sqrt(mu) to fit), here there's an exact analytic coefficient to
check against.

Linear operator in Fourier space: L(k) = r - (1-k^2)^2.
Max over k is at k=1 (for any r), where L(1) = r exactly (the (1-k^2)^2
term vanishes at k=1). So the critical point is EXACTLY r_c = 0 -- no
bisection needed, it's analytic. mu = r directly.

Weakly-nonlinear (single-mode Galerkin) prediction for the saturated
stripe pattern u = A*cos(x) (projecting -u^3 onto cos(x), dropping the
generated 3rd harmonic): 0 = r*A - (3/4)*A^3  =>  A = sqrt(4r/3).
std(A*cos(x)) over one period = A/sqrt(2), so:

    amp_predicted(r) = sqrt(4r/3) / sqrt(2) = sqrt(2r/3) ~= 0.8165*sqrt(r)

Numerical scheme: exact exponential propagation of the (diagonal, linear)
4th-order operator in Fourier space via Strang splitting, explicit forward
Euler for the -u^3 term in between -- same split-step architecture as
modelg_rosenbrock.py / brusselator_rosenbrock.py for consistency.
"""
import numpy as np

class SwiftHohenberg1D:
    def __init__(self, r=1.0, N=1024, L=40*np.pi, dt=0.02):
        self.N, self.L, self.dt = N, L, dt
        self.dx = L/N
        k = 2*np.pi*np.fft.rfftfreq(N, d=self.dx)
        self.k = k
        self.ksq = k*k
        self._r = r
        self._update_propagator()
        self.reset()

    @property
    def r(self):
        return self._r

    @r.setter
    def r(self, val):
        self._r = val
        self._update_propagator()

    def _update_propagator(self):
        Lk = self._r - (1.0 - self.ksq)**2
        self.Lk = Lk
        self.expL_half = np.exp(Lk*self.dt*0.5)

    def reset(self, seed=0, amp=1e-3):
        rng = np.random.default_rng(seed)
        self.u = amp*rng.standard_normal(self.N)

    def lam_max(self):
        """Return (growth rate, k) at the fastest-growing mode -- for
        verification that the instability is exactly at k=1 with onset
        exactly at r=0."""
        i = int(np.argmax(self.Lk))
        return float(self.Lk[i]), float(self.k[i])

    def _T(self, a): return np.fft.rfft(a)
    def _Ti(self, a): return np.fft.irfft(a, n=self.N)

    def step(self):
        U = self._T(self.u)
        U *= self.expL_half
        self.u = self._Ti(U)
        self.u += -self.dt*self.u**3
        U = self._T(self.u)
        U *= self.expL_half
        self.u = self._Ti(U)

    def run(self, T):
        nsteps = int(round(T/self.dt))
        for _ in range(nsteps):
            self.step()

    def amp(self):
        return float(np.std(self.u))

    def dominant_k(self):
        U = np.abs(self._T(self.u - self.u.mean()))
        i = int(np.argmax(U))
        return float(self.k[i])


if __name__ == "__main__":
    # quick self-check: confirm onset is exactly at r=0, k=1
    m = SwiftHohenberg1D(r=0.0)
    lam0, k0 = m.lam_max()
    print(f"r=0.0:  lam_max={lam0:+.6f} at k={k0:.4f}  (expect ~0.0 at k=1.0)")
    m.r = -0.1
    lamneg, kneg = m.lam_max()
    print(f"r=-0.1: lam_max={lamneg:+.6f} at k={kneg:.4f}  (expect <0, stable)")
    m.r = 0.1
    lampos, kpos = m.lam_max()
    print(f"r=+0.1: lam_max={lampos:+.6f} at k={kpos:.4f}  (expect ~0.1 at k=1.0)")
