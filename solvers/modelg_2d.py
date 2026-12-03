#!/usr/bin/env python3
"""Model G, genuine 2D (x,y) Cartesian, periodic, NO imposed symmetry.

Every prior 2D/3D/4D test in this project (TEST_10, TEST_11) used a
radially-symmetric solver -- a spot was only allowed to grow or shrink,
never to deform or split, because that symmetry was built into the
coordinate choice. This solver imposes nothing: diffusion is exact via
2D FFT, reaction is the same validated ROS2 step from modelg_rosenbrock.py
(the stacked-3x3 analytic solve), just applied to a flattened 2D array.
If a seeded spot splits, this solver can actually show it; the earlier
ones structurally could not have.
"""
import numpy as np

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


class ModelG2D:
    def __init__(self, A=1.0, B=1.0, k1=1.0, k_2r=1.0, k3=1.0, k5=1.0,
                 D_G=1.0, D_X=1.0, D_Y=12.0, N=128, L=50.0, dt=0.01):
        self.A, self.B = A, B
        self.k1, self.r, self.k3, self.k5 = k1, k_2r, k3, k5
        self.D = (D_G, D_X, D_Y)
        self.N, self.L, self.dt = N, L, dt
        self.dx = L / N
        self.xg = np.arange(N) * self.dx
        kx = 2 * np.pi * np.fft.fftfreq(N, d=self.dx)
        KX, KY = np.meshgrid(kx, kx, indexing='ij')
        self.ksq = KX**2 + KY**2
        self.e = [np.exp(-D * self.ksq * dt * 0.5) for D in self.D]
        self.G0, self.X0, self.Y0 = self.steady()
        self.pG = np.zeros((N, N))
        self.pX = np.zeros((N, N))
        self.pY = np.zeros((N, N))

    def steady(self):
        X0 = self.k1 * self.A / self.k5
        return (self.r + self.k5) * X0, X0, self.k3 * self.B / X0

    def _diffuse(self):
        self.pG = np.real(np.fft.ifft2(np.fft.fft2(self.pG) * self.e[0]))
        self.pX = np.real(np.fft.ifft2(np.fft.fft2(self.pX) * self.e[1]))
        self.pY = np.real(np.fft.ifft2(np.fft.fft2(self.pY) * self.e[2]))

    def _R(self, pG, pX, pY):
        G, X, Y = self.G0 + pG, self.X0 + pX, self.Y0 + pY
        X2Y = X * X * Y
        return (self.k1 * self.A - G + self.r * X,
                G - (self.r + self.k3 * self.B + self.k5) * X + X2Y,
                self.k3 * self.B * X - X2Y)

    def _local_jac(self, pX, pY):
        X, Y = (self.X0 + pX).ravel(), (self.Y0 + pY).ravel()
        n = X.size
        J = np.zeros((n, 3, 3))
        J[:, 0, 0] = -1.0
        J[:, 0, 1] = self.r
        J[:, 1, 0] = 1.0
        J[:, 1, 1] = -(self.r + self.k3 * self.B + self.k5) + 2 * X * Y
        J[:, 1, 2] = X * X
        J[:, 2, 1] = self.k3 * self.B - 2 * X * Y
        J[:, 2, 2] = -X * X
        return J

    def _react(self):
        dt = self.dt
        shape = self.pG.shape
        J = self._local_jac(self.pX, self.pY)
        M = np.broadcast_to(np.eye(3), J.shape) - (GAMMA * dt) * J
        M = np.ascontiguousarray(M)

        pG, pX, pY = self.pG.ravel(), self.pX.ravel(), self.pY.ravel()
        F0 = self._R(pG, pX, pY)
        k1v = inv3_apply(M, tuple(dt * f for f in F0))
        F1 = self._R(pG + k1v[0], pX + k1v[1], pY + k1v[2])
        rhs = tuple(dt * F1[j] - 2.0 * k1v[j] for j in range(3))
        k2v = inv3_apply(M, rhs)

        self.pG = (pG + 1.5 * k1v[0] + 0.5 * k2v[0]).reshape(shape)
        self.pX = (pX + 1.5 * k1v[1] + 0.5 * k2v[1]).reshape(shape)
        self.pY = (pY + 1.5 * k1v[2] + 0.5 * k2v[2]).reshape(shape)

    def step(self):
        self._diffuse(); self._react(); self._diffuse()

    def run(self, T):
        for _ in range(int(round(T / self.dt))):
            self.step()
        if not np.all(np.isfinite(self.pX)):
            raise FloatingPointError("diverged")
        return self
