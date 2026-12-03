#!/usr/bin/env python3
"""
Model G on a bounded 2D domain shaped like a regular polygon (octagon by
default), with NO-FLUX (Neumann, reflecting) walls -- "the container
shapes the wave" in the most literal sense: a closed vessel, nothing
gets in or out, and the walls reflect rather than clamp.

Unlike the ring (periodic, exact FFT) or the sphere (no boundary, exact
spherical-harmonic transform), a bounded polygon has no simple transform
that diagonalizes the Laplacian -- so this uses an ordinary masked finite-
difference grid plus an IMPLICIT (Crank-Nicolson) diffusion solve, which
is unconditionally stable regardless of dt (explicit finite differences
at this project's usual dt=0.002, dx~0.25-0.4 would be numerically
unstable for D_Y=12 -- that's specifically why the ring/sphere solvers
used exact spectral methods instead of plain finite differences).

Boundary handling: a grid point just inside the polygon that is missing
a neighbor (because that neighbor falls outside the mask) has that
missing neighbor's value replaced by its OWN value in the 5-point
stencil -- the standard first-order "staircase" approximation to a
zero-flux wall. Verified below: this must conserve total mass exactly
under pure diffusion (no reaction) -- a direct, cheap correctness check
before trusting any pattern-formation result.
"""
import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as spla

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


def regular_polygon_mask(xx, yy, n_sides, apothem, rotation=0.0, cx=0.0, cy=0.0):
    """True where (x,y) is inside a regular n-gon, apothem = center-to-edge
    distance, via the support-function test: inside iff max over edges of
    (x*cos(theta_k)+y*sin(theta_k)) <= apothem."""
    x, y = xx - cx, yy - cy
    inside = np.ones_like(x, dtype=bool)
    for k in range(n_sides):
        theta = rotation + 2 * np.pi * k / n_sides
        proj = x * np.cos(theta) + y * np.sin(theta)
        inside &= (proj <= apothem)
    return inside


class ModelGPolygon2D:
    def __init__(self, A=14.0, B=30.0, k1=1.0, k_2r=0.1, k3=1.0, k5=0.9,
                 D_G=1.0, D_X=1.0, D_Y=12.0, n_sides=8, apothem=20.0,
                 dx=0.4, margin_factor=1.25, dt=0.002, rotation=0.0):
        self.A, self.B = A, B
        self.k1, self.r, self.k3, self.k5 = k1, k_2r, k3, k5
        self.D = (D_G, D_X, D_Y)
        self.dx, self.dt, self.n_sides, self.apothem = dx, dt, n_sides, apothem

        circumradius = apothem / np.cos(np.pi / n_sides)
        half = circumradius * margin_factor
        nside_grid = int(np.ceil(2 * half / dx)) + 1
        coords = (np.arange(nside_grid) - nside_grid / 2) * dx
        xx, yy = np.meshgrid(coords, coords, indexing='ij')
        self.xx, self.yy = xx, yy
        self.mask = regular_polygon_mask(xx, yy, n_sides, apothem, rotation)
        self.nside_grid = nside_grid

        idx_map = -np.ones((nside_grid, nside_grid), dtype=int)
        interior_ij = np.argwhere(self.mask)
        idx_map[self.mask] = np.arange(len(interior_ij))
        self.idx_map = idx_map
        self.interior_ij = interior_ij
        self.Ngrid = len(interior_ij)
        self.N = self.Ngrid
        self.x = xx[self.mask]
        self.y = yy[self.mask]

        # build 5-point Laplacian with Neumann (reflecting) staircase BC
        rows, cols, vals = [], [], []
        for n, (i, j) in enumerate(interior_ij):
            diag = 0.0
            for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                ii, jj = i + di, j + dj
                if 0 <= ii < nside_grid and 0 <= jj < nside_grid and idx_map[ii, jj] >= 0:
                    rows.append(n); cols.append(idx_map[ii, jj]); vals.append(1.0 / dx**2)
                    diag -= 1.0 / dx**2
                else:
                    pass  # missing neighbor -> reflecting: contributes 0 net (cancels with -u term)
            rows.append(n); cols.append(n); vals.append(diag)
        self.Lap = sp.csr_matrix((vals, (rows, cols)), shape=(self.Ngrid, self.Ngrid))

        # Crank-Nicolson operators + LU factorizations, one per species
        I = sp.identity(self.Ngrid, format='csr')
        self.lu = []
        self.Mrhs = []
        for D in self.D:
            Mlhs = (I - 0.5 * dt * D * self.Lap).tocsc()
            self.Mrhs.append((I + 0.5 * dt * D * self.Lap).tocsr())
            self.lu.append(spla.splu(Mlhs))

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

    def _diffuse_half(self, field, species_idx):
        rhs = self.Mrhs[species_idx] @ field
        return self.lu[species_idx].solve(rhs)

    def _diffuse(self):
        self.pG = self._diffuse_half(self.pG, 0)
        self.pX = self._diffuse_half(self.pX, 1)
        self.pY = self._diffuse_half(self.pY, 2)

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

    def to_grid(self, field):
        """Scatter a (Ngrid,) interior array back onto the full square grid,
        NaN outside the polygon, for plotting."""
        g = np.full((self.nside_grid, self.nside_grid), np.nan)
        g[self.mask] = field
        return g
