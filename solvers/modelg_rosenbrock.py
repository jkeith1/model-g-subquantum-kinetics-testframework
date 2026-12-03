#!/usr/bin/env python3
"""
Model G, 1D, with a STIFF-CAPABLE reaction step.

Motivation: with distant steady-state (Dirichlet) boundaries the solitons
develop tall narrow cores. The reaction Jacobian there is stiff, so the explicit
Heun step needs dt ~ 1e-4 and the computation becomes impractical. The diffusion
step was never the problem -- it is solved exactly in transform space.

Fix: replace the explicit reaction step with ROS2, a two-stage, second-order,
L-stable Rosenbrock (linearly-implicit) method. Each stage solves

    (I - gamma*dt*J) k = rhs

with J the local 3x3 reaction Jacobian. Both stages reuse the same matrix, and
the 3x3 inverse is applied analytically and vectorised across grid points, so
there is no per-point linalg.solve.

Boundary conditions:
  'periodic'  -> FFT, exact diffusion
  'dirichlet' -> DST-I on the deviation from the homogeneous steady state
                 (fields clamped at steady state on both boundaries), exact
                 diffusion

Equations (k2 = k4 = 1, k_1 = 0):
    dG/dt = D_G G_xx + k1 A - G + k_2r X
    dX/dt = D_X X_xx + G - (k_2r + k3 B + k5) X + X^2 Y
    dY/dt = D_Y Y_xx + k3 B X - X^2 Y
"""

import numpy as np
from scipy.fft import dst, idst

np.seterr(all='ignore')

GAMMA = 1.0 + 1.0 / np.sqrt(2.0)       # ROS2: L-stable for gamma = 1 + 1/sqrt(2)


def inv3_apply(M, v):
    """Solve M x = v for stacked 3x3 systems, analytically.
       M: (N,3,3), v: tuple of three (N,) arrays. Returns tuple of three (N,)."""
    a, b, c = M[:, 0, 0], M[:, 0, 1], M[:, 0, 2]
    d, e, f = M[:, 1, 0], M[:, 1, 1], M[:, 1, 2]
    g, h, i = M[:, 2, 0], M[:, 2, 1], M[:, 2, 2]
    A = e * i - f * h
    B = -(d * i - f * g)
    C = d * h - e * g
    det = a * A + b * B + c * C
    # adjugate (transpose of cofactor matrix)
    i00, i01, i02 = A, -(b * i - c * h), (b * f - c * e)
    i10, i11, i12 = B, (a * i - c * g), -(a * f - c * d)
    i20, i21, i22 = C, -(a * h - b * g), (a * e - b * d)
    v0, v1, v2 = v
    return ((i00 * v0 + i01 * v1 + i02 * v2) / det,
            (i10 * v0 + i11 * v1 + i12 * v2) / det,
            (i20 * v0 + i21 * v1 + i22 * v2) / det)


class ModelG1D:
    def __init__(self, A=1.0, B=1.0, k1=1.0, k_2r=1.0, k3=1.0, k5=1.0,
                 D_G=1.0, D_X=1.0, D_Y=12.0, N=1024, L=512.0, dt=0.01,
                 bc='periodic'):
        self.A, self.B = A, B
        self.k1, self.r, self.k3, self.k5 = k1, k_2r, k3, k5
        self.D = (D_G, D_X, D_Y)
        self.N, self.L, self.dt, self.bc = N, L, dt, bc
        if bc == 'periodic':
            self.dx = L / N
            self.xg = np.arange(N) * self.dx
            k = 2 * np.pi * np.fft.rfftfreq(N, d=self.dx)
            self.ksq = k * k
        elif bc == 'dirichlet':
            self.dx = L / (N + 1)
            self.xg = np.arange(1, N + 1) * self.dx
            kn = np.pi * np.arange(1, N + 1) / L
            self.ksq = kn * kn
        else:
            raise ValueError(bc)
        self.e = [np.exp(-D * self.ksq * dt * 0.5) for D in self.D]
        self.G0, self.X0, self.Y0 = self.steady()
        self.reset()

    # --- analytics -----------------------------------------------------
    def steady(self):
        X0 = self.k1 * self.A / self.k5
        return (self.r + self.k5) * X0, X0, self.k3 * self.B / X0

    def jac_uniform(self):
        G0, X0, Y0 = self.steady()
        return np.array([[-1.0, self.r, 0.0],
                         [1.0, -(self.r + self.k3*self.B + self.k5) + 2*X0*Y0, X0*X0],
                         [0.0, self.k3*self.B - 2*X0*Y0, -X0*X0]])

    def lam_max(self, kmax=4.0, nk=400):
        J, Dm = self.jac_uniform(), np.diag(self.D)
        ks = np.linspace(0, kmax, nk)
        lam = np.linalg.eigvals(J[None] - (ks**2)[:, None, None] * Dm[None]).real.max(axis=1)
        i = int(np.argmax(lam))
        return float(lam[i]), float(ks[i])

    def B_crit(self, lo=1e-3, hi=200.0, iters=45):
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

    def spatial_eig(self):
        mu = -np.linalg.eigvals(np.linalg.inv(np.diag(self.D)) @ self.jac_uniform())
        lam = np.concatenate([np.sqrt(mu+0j), -np.sqrt(mu+0j)])
        osc = [l for l in lam if l.real > 1e-9 and abs(l.imag) > 1e-9]
        return min(osc, key=lambda z: z.real) if osc else None

    # --- state ---------------------------------------------------------
    def reset(self):
        self.pG = np.zeros(self.N)
        self.pX = np.zeros(self.N)
        self.pY = np.zeros(self.N)

    @property
    def G(self): return self.G0 + self.pG
    @property
    def X(self): return self.X0 + self.pX
    @property
    def Y(self): return self.Y0 + self.pY

    # --- diffusion (exact) ----------------------------------------------
    def _T(self, a):
        return np.fft.rfft(a) if self.bc == 'periodic' else dst(a, type=1, norm='ortho')

    def _Ti(self, a):
        return (np.fft.irfft(a, n=self.N) if self.bc == 'periodic'
                else idst(a, type=1, norm='ortho'))

    def _diffuse(self):
        self.pG = self._Ti(self._T(self.pG) * self.e[0])
        self.pX = self._Ti(self._T(self.pX) * self.e[1])
        self.pY = self._Ti(self._T(self.pY) * self.e[2])

    # --- reaction (ROS2, linearly implicit) -----------------------------
    def _R(self, pG, pX, pY):
        G, X, Y = self.G0 + pG, self.X0 + pX, self.Y0 + pY
        X2Y = X * X * Y
        return (self.k1*self.A - G + self.r*X,
                G - (self.r + self.k3*self.B + self.k5)*X + X2Y,
                self.k3*self.B*X - X2Y)

    def _local_jac(self, pX, pY):
        """Pointwise reaction Jacobian, stacked (N,3,3)."""
        X, Y = self.X0 + pX, self.Y0 + pY
        n = self.N
        J = np.zeros((n, 3, 3))
        J[:, 0, 0] = -1.0
        J[:, 0, 1] = self.r
        J[:, 1, 0] = 1.0
        J[:, 1, 1] = -(self.r + self.k3*self.B + self.k5) + 2*X*Y
        J[:, 1, 2] = X*X
        J[:, 2, 1] = self.k3*self.B - 2*X*Y
        J[:, 2, 2] = -X*X
        return J

    def _react(self):
        dt = self.dt
        J = self._local_jac(self.pX, self.pY)
        M = np.broadcast_to(np.eye(3), J.shape) - (GAMMA*dt)*J
        M = np.ascontiguousarray(M)

        F0 = self._R(self.pG, self.pX, self.pY)
        k1 = inv3_apply(M, tuple(dt*f for f in F0))
        F1 = self._R(self.pG + k1[0], self.pX + k1[1], self.pY + k1[2])
        rhs = tuple(dt*F1[j] - 2.0*k1[j] for j in range(3))
        k2 = inv3_apply(M, rhs)

        self.pG = self.pG + 1.5*k1[0] + 0.5*k2[0]
        self.pX = self.pX + 1.5*k1[1] + 0.5*k2[1]
        self.pY = self.pY + 1.5*k1[2] + 0.5*k2[2]

    # --- driver ----------------------------------------------------------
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
        p = dict(G=self.pG, X=self.pX, Y=self.pY)[which]
        if self.bc == 'periodic':
            return float(np.sum(p) * self.dx)
        full = np.concatenate(([0.0], p, [0.0]))
        return float(np.trapezoid(full, dx=self.dx))
