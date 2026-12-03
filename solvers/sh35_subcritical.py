#!/usr/bin/env python3
"""
Subcritical Swift-Hohenberg (the "SH35" model), negative control:

    du/dt = r*u - (1 + d^2/dx^2)^2 u + b*u^3 - u^5      (b > 0)

Same linear operator as the supercritical case (swift_hohenberg.py), so
the linear threshold is still exactly r_c=0 at k=1. The difference is
entirely in the nonlinearity: the cubic term now DESTABILIZES (feeds
growth) instead of saturating it, so a quintic term is needed to arrest
it. This flips the bifurcation from supercritical to subcritical.

Single-mode Galerkin projection (u = A*cos(x), same method used for the
supercritical case) gives the amplitude equation:

    0 = r*A + (3b/4)*A^3 - (5/8)*A^5

Nonzero branch (X=A^2):
    X = [ (3b/4) +/- sqrt((3b/4)^2 + (5/2)*r) ] / (5/4)

Key predictions (b=1.6 used here):
  - Fold (saddle-node) at r_fold = -9*b^2/40 = -0.576. Below this, only
    u=0 is stable -- no pattern exists at any amplitude.
  - At r=0 exactly, the nonzero branch already has FINITE amplitude
    A = sqrt(6*b/5) ~= 1.386 (not zero!) -- a jump, not a continuous
    sqrt(r) onset.
  - Between r_fold and 0: u=0 and the large-amplitude branch are BOTH
    locally stable (bistability/hysteresis) -- final state depends on
    initial condition, not on r alone. This is impossible in a
    supercritical system (Model G, Brusselator, supercritical SH), where
    the final amplitude is a unique function of the control parameter.

This is the complementary proof to TEST_58: the sqrt(mu) universality
law found in Model G / Brusselator / supercritical SH is NOT a property
of "any pattern-forming PDE" -- it is specific to supercritical
bifurcations, and correctly breaks down the moment that assumption is
violated.
"""
import numpy as np

class SH35_1D:
    def __init__(self, r=0.0, b=1.6, N=1024, L=40*np.pi, dt=0.01):
        self.N, self.L, self.dt, self.b = N, L, dt, b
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

    def seed_branch(self, A, k_mode=1.0, phase=0.0, noise=1e-4, seed=0):
        """Seed with a finite-amplitude cosine at the critical wavenumber,
        to test whether the large-amplitude branch is stable (for
        hysteresis checks)."""
        rng = np.random.default_rng(seed)
        self.u = A*np.cos(k_mode*self.xgrid() + phase) + noise*rng.standard_normal(self.N)

    def xgrid(self):
        return np.arange(self.N)*self.dx

    def lam_max(self):
        i = int(np.argmax(self.Lk))
        return float(self.Lk[i]), float(self.k[i])

    def _T(self, a): return np.fft.rfft(a)
    def _Ti(self, a): return np.fft.irfft(a, n=self.N)

    def step(self):
        U = self._T(self.u)
        U *= self.expL_half
        self.u = self._Ti(U)
        self.u += self.dt*(self.b*self.u**3 - self.u**5)
        U = self._T(self.u)
        U *= self.expL_half
        self.u = self._Ti(U)

    def run(self, T):
        nsteps = int(round(T/self.dt))
        for _ in range(nsteps):
            self.step()

    def amp(self):
        return float(np.std(self.u))


def branch_amplitude(r, b=1.6, sign=+1):
    """Analytic nonzero-branch amplitude A from the single-mode Galerkin
    amplitude equation. sign=+1 is the stable upper branch, sign=-1 is the
    unstable middle branch (the basin boundary)."""
    disc = (3*b/4)**2 + 2.5*r
    if disc < 0:
        return None
    X = ((3*b/4) + sign*np.sqrt(disc)) / 1.25
    if X < 0:
        return None
    return np.sqrt(X)


if __name__ == "__main__":
    b = 1.6
    r_fold = -9*b*b/40
    print(f"b={b}:  predicted fold at r_fold={r_fold:.4f}")
    print(f"predicted branch amplitude A(r=0) = sqrt(6b/5) = {np.sqrt(6*b/5):.4f}  (finite, NOT zero)")
    for r in [-0.6, -0.576, -0.5, -0.3, -0.1, 0.0, 0.1, 0.3]:
        Aup = branch_amplitude(r, b, +1)
        Amid = branch_amplitude(r, b, -1)
        print(f"  r={r:+.3f}  upper_branch_A={Aup}  middle_branch_A(basin edge)={Amid}")
