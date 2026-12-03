#!/usr/bin/env python3
"""
Model G, 1D, with DISTANT STEADY-STATE (Dirichlet) boundary conditions.

Pulver & LaViolette specify distant steady-state boundaries, not periodic ones.
This matters for two open questions:
  - whether the core is a G-well or a G-peak
  - whether the integral of phi_G vanishes (interpreted as particle mass)

Implementation: fields are written as u = u0 + phi with phi = 0 at both ends.
The Laplacian with homogeneous Dirichlet conditions is exactly diagonalised by
the type-I discrete sine transform, so the diffusion half-step stays exact and
the Strang splitting carries over unchanged from the periodic solver.

Grid: interior points x_j = j*L/(N+1), j = 1..N. Boundaries at x=0 and x=L are
held at the homogeneous steady state and are not stored.
"""

import numpy as np
from scipy.fft import dst, idst

np.seterr(all='ignore')


class ModelGDirichlet:
    """k2 = k4 = 1, k_1 = 0. Free: A, B, k1, k_2r, k3, k5, D_G, D_X, D_Y."""

    def __init__(self, A=1.0, B=1.0, k1=1.0, k_2r=1.0, k3=1.0, k5=1.0,
                 D_G=1.0, D_X=1.0, D_Y=12.0, N=1023, L=512.0, dt=0.01):
        self.A, self.B = A, B
        self.k1, self.r, self.k3, self.k5 = k1, k_2r, k3, k5
        self.D = (D_G, D_X, D_Y)
        self.N, self.L, self.dt = N, L, dt
        self.dx = L / (N + 1)
        self.x = np.arange(1, N + 1) * self.dx
        self.kn = np.pi * np.arange(1, N + 1) / L          # sine-mode wavenumbers
        self.e = [np.exp(-D * self.kn**2 * dt * 0.5) for D in self.D]
        self.G0, self.X0, self.Y0 = self.steady()
        self.reset()

    # --- analytics -----------------------------------------------------
    def steady(self):
        X0 = self.k1 * self.A / self.k5
        G0 = (self.r + self.k5) * X0
        Y0 = self.k3 * self.B / X0
        return G0, X0, Y0

    def jac(self):
        G0, X0, Y0 = self.steady()
        return np.array([
            [-1.0, self.r, 0.0],
            [1.0, -(self.r + self.k3*self.B + self.k5) + 2*X0*Y0, X0*X0],
            [0.0, self.k3*self.B - 2*X0*Y0, -X0*X0],
        ])

    def lam_max(self, kmax=4.0, nk=400):
        J, Dm = self.jac(), np.diag(self.D)
        ks = np.linspace(0, kmax, nk)
        M = J[None] - (ks**2)[:, None, None] * Dm[None]
        lam = np.linalg.eigvals(M).real.max(axis=1)
        i = int(np.argmax(lam))
        return float(lam[i]), float(ks[i])

    def B_crit(self, lo=1e-3, hi=200.0, iters=40):
        saved = self.B
        self.B = hi
        if self.lam_max()[0] <= 0:
            self.B = saved; return None
        self.B = lo
        if self.lam_max()[0] > 0:
            self.B = saved; return None
        for _ in range(iters):
            mid = 0.5*(lo+hi); self.B = mid
            if self.lam_max()[0] > 0: hi = mid
            else: lo = mid
        self.B = saved
        return 0.5*(lo+hi)

    def spatial_eigs(self):
        mu = -np.linalg.eigvals(np.linalg.inv(np.diag(self.D)) @ self.jac())
        lam = np.concatenate([np.sqrt(mu+0j), -np.sqrt(mu+0j)])
        osc = [l for l in lam if l.real > 1e-9 and abs(l.imag) > 1e-9]
        return (min(osc, key=lambda z: z.real) if osc else None)

    # --- state ---------------------------------------------------------
    def reset(self):
        """phi = 0 everywhere: the uniform steady state."""
        self.pG = np.zeros(self.N)
        self.pX = np.zeros(self.N)
        self.pY = np.zeros(self.N)

    @property
    def G(self): return self.G0 + self.pG
    @property
    def X(self): return self.X0 + self.pX
    @property
    def Y(self): return self.Y0 + self.pY

    # --- integrator ----------------------------------------------------
    def _diffuse(self):
        for arr, e in ((self.pG, self.e[0]), (self.pX, self.e[1]), (self.pY, self.e[2])):
            arr[:] = idst(dst(arr, type=1, norm='ortho') * e, type=1, norm='ortho')

    def _R(self, pG, pX, pY):
        G, X, Y = self.G0+pG, self.X0+pX, self.Y0+pY
        X2Y = X*X*Y
        return (self.k1*self.A - G + self.r*X,
                G - (self.r + self.k3*self.B + self.k5)*X + X2Y,
                self.k3*self.B*X - X2Y)

    def _react(self):
        dt = self.dt
        a = self._R(self.pG, self.pX, self.pY)
        b = self._R(self.pG + dt*a[0], self.pX + dt*a[1], self.pY + dt*a[2])
        self.pG += 0.5*dt*(a[0]+b[0])
        self.pX += 0.5*dt*(a[1]+b[1])
        self.pY += 0.5*dt*(a[2]+b[2])

    def step(self):
        self._diffuse(); self._react(); self._diffuse()

    def run(self, T):
        for _ in range(int(round(T/self.dt))):
            self.step()
        if not np.all(np.isfinite(self.pX)):
            raise FloatingPointError("diverged")
        return self

    def amp(self):
        return float(self.X.max() - self.X.min())

    def integral(self, which='G'):
        """Trapezoid over [0,L] including the zero boundary values."""
        p = dict(G=self.pG, X=self.pX, Y=self.pY)[which]
        full = np.concatenate(([0.0], p, [0.0]))
        return float(np.trapezoid(full, dx=self.dx))
