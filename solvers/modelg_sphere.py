#!/usr/bin/env python3
"""
Model G on a SPHERE's surface, built by analogy to modelg_rosenbrock.py's
periodic-ring solver. Same reaction chemistry (local, pointwise, so it
transfers unchanged). The only real change is diffusion: instead of being
diagonal in 1D Fourier space (exp(-D k^2 dt/2)), the Laplace-Beltrami
operator on a sphere of radius R is diagonal in REAL SPHERICAL HARMONIC
space, with eigenvalue -l(l+1)/R^2 for degree l (independent of order m).

No fast spherical harmonic transform library is available in this sandbox
(pyshtools/SHTns both unreachable to install -- no network route to the
package index right now). This hand-builds a DENSE transform instead:
  - grid: Gauss-Legendre nodes in cos(theta) x uniform nodes in phi
  - forward:  coeff_lm = sum_grid  W(grid) * field(grid) * Y_lm(grid)
  - inverse:  field(grid) = sum_lm coeff_lm * Y_lm(grid)
  using scipy.special.sph_harm_y (which returns the standard COMPLEX Y_l^m;
  real combinations are built explicitly) and exact Gauss-Legendre weights.

Dense means O(Ngrid * Nlm) per transform, so Lmax is capped to something
a few thousand grid points can still handle in minutes, not the L=1000,
328-peak ring's effective resolution (would need Lmax ~300+, i.e. a fast
O(N log N) SHT -- not available here). This is a smaller, honest toy model:
good enough to test whether curvature selects a discrete harmonic degree l
(a real, named phenomenon in Turing-pattern-on-sphere theory), not to
reproduce the ring's fine lattice density.
"""

import numpy as np
from scipy.special import sph_harm_y
from numpy.polynomial.legendre import leggauss

np.seterr(all='ignore')

GAMMA = 1.0 + 1.0 / np.sqrt(2.0)


def inv3_apply(M, v):
    a, b, c = M[:, 0, 0], M[:, 0, 1], M[:, 0, 2]
    d, e, f = M[:, 1, 0], M[:, 1, 1], M[:, 1, 2]
    g, h, i = M[:, 2, 0], M[:, 2, 1], M[:, 2, 2]
    A = e * i - f * h
    B = -(d * i - f * g)
    C = d * h - e * g
    det = a * A + b * B + c * C
    i00, i01, i02 = A, -(b * i - c * h), (b * f - c * e)
    i10, i11, i12 = B, (a * i - c * g), -(a * f - c * d)
    i20, i21, i22 = C, -(a * h - b * g), (a * e - b * d)
    v0, v1, v2 = v
    return ((i00 * v0 + i01 * v1 + i02 * v2) / det,
            (i10 * v0 + i11 * v1 + i12 * v2) / det,
            (i20 * v0 + i21 * v1 + i22 * v2) / det)


def build_real_sh_basis(Lmax, Ntheta, Nphi):
    """Returns:
       theta (Ntheta,), phi (Nphi,), grid weight Wq (Ngrid,) flattened,
       basis matrix Bmat (Ngrid, Nlm) of REAL orthonormal spherical
       harmonics, and an (l,m) list parallel to Bmat's columns.
    """
    xg, wg = leggauss(Ntheta)          # nodes/weights on [-1,1] for cos(theta)
    theta = np.arccos(xg)              # colatitude, NOT sorted ascending necessarily
    phi = np.linspace(0, 2*np.pi, Nphi, endpoint=False)
    dphi = 2*np.pi / Nphi

    TH, PH = np.meshgrid(theta, phi, indexing='ij')   # (Ntheta, Nphi)
    W = np.outer(wg, np.full(Nphi, dphi))             # (Ntheta, Nphi) quadrature weight
    Wq = W.ravel()

    lm_list = []
    cols = []
    sqrt2 = np.sqrt(2.0)
    for l in range(Lmax + 1):
        for m in range(-l, l + 1):
            if m == 0:
                Y = sph_harm_y(l, 0, TH, PH).real
            elif m > 0:
                Yc = sph_harm_y(l, m, TH, PH)
                Y = sqrt2 * ((-1) ** m) * Yc.real
            else:
                Yc = sph_harm_y(l, -m, TH, PH)
                Y = sqrt2 * ((-1) ** (-m)) * Yc.imag
            cols.append(Y.ravel())
            lm_list.append((l, m))
    Bmat = np.stack(cols, axis=1)   # (Ngrid, Nlm)
    return theta, phi, Wq, Bmat, lm_list


class ModelGSphere:
    def __init__(self, A=14.0, B=30.0, k1=1.0, k_2r=0.1, k3=1.0, k5=0.9,
                 D_G=1.0, D_X=1.0, D_Y=12.0, Lmax=24, Ntheta=36, Nphi=72,
                 R=1.0, dt=0.002):
        self.A, self.B = A, B
        self.k1, self.r, self.k3, self.k5 = k1, k_2r, k3, k5
        self.D = (D_G, D_X, D_Y)
        self.Lmax, self.R, self.dt = Lmax, R, dt
        self.theta, self.phi, self.Wq, self.Bmat, self.lm_list = \
            build_real_sh_basis(Lmax, Ntheta, Nphi)
        self.Ngrid = self.Bmat.shape[0]
        self.Nlm = self.Bmat.shape[1]
        self.N = self.Ngrid  # for interface parity with ModelG1D
        ls = np.array([l for l, m in self.lm_list], dtype=float)
        self.eigval = ls * (ls + 1.0) / (R * R)   # -Laplacian eigenvalues
        self.e = [np.exp(-D * self.eigval * dt * 0.5) for D in self.D]
        # forward transform matrix (Nlm, Ngrid): rows = Wq-weighted columns of Bmat
        self.Fmat = (self.Bmat * self.Wq[:, None]).T
        self.G0, self.X0, self.Y0 = self.steady()
        self.reset()

    def steady(self):
        X0 = self.k1 * self.A / self.k5
        return (self.r + self.k5) * X0, X0, self.k3 * self.B / X0

    def reset(self):
        self.pG = np.zeros(self.Ngrid)
        self.pX = np.zeros(self.Ngrid)
        self.pY = np.zeros(self.Ngrid)

    @property
    def G(self): return self.G0 + self.pG
    @property
    def X(self): return self.X0 + self.pX
    @property
    def Y(self): return self.Y0 + self.pY

    def _T(self, a):
        return self.Fmat @ a

    def _Ti(self, c):
        return self.Bmat @ c

    def _diffuse(self):
        self.pG = self._Ti(self._T(self.pG) * self.e[0])
        self.pX = self._Ti(self._T(self.pX) * self.e[1])
        self.pY = self._Ti(self._T(self.pY) * self.e[2])

    def _R(self, pG, pX, pY):
        G, X, Y = self.G0 + pG, self.X0 + pX, self.Y0 + pY
        X2Y = X * X * Y
        return (self.k1*self.A - G + self.r*X,
                G - (self.r + self.k3*self.B + self.k5)*X + X2Y,
                self.k3*self.B*X - X2Y)

    def _local_jac(self, pX, pY):
        X, Y = self.X0 + pX, self.Y0 + pY
        n = self.Ngrid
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
