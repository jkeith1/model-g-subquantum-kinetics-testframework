#!/usr/bin/env python3
"""Does the full Model G system converge, as D_G grows, to the derived
shadow system (G replaced by a single number Gbar(t) = spatial average,
obeying dGbar/dt = k1*A - Gbar + k2r*<X>, feeding X,Y as a uniform source)?

Uses the project's established 1D soliton corner and saved template."""
import numpy as np, sys, time
sys.path.insert(0, '/home/claude')
from modelg_rosenbrock import ModelG1D as MR

tpl = np.load('single_pos_isolated.npz')
L, N, dx = float(tpl['L']), int(tpl['N']), float(tpl['dx'])
bc_B, frac, k2r = float(tpl['bc']), float(tpl['frac']), float(tpl['k_2r'])
B = frac * bc_B
PARAMS = dict(A=0.5, k1=1.0, k_2r=k2r, k3=1.0, k5=1.0, D_X=1.0, D_Y=50.0)
T_SETTLE = 400.0


def run_full(D_G, dt=0.01):
    m = MR(D_G=D_G, N=N, L=L, dt=dt, bc='periodic', B=B, **PARAMS)
    m.pG[:] = tpl['pG']; m.pX[:] = tpl['pX']; m.pY[:] = tpl['pY']
    m.run(T_SETTLE)
    return float(m.pX.max())  # template is a positive-going spike; max = core


class ShadowModelG1D:
    """X,Y PDE (exact FFT diffusion + ROS2 reaction), G replaced by a
    single scalar Gbar obeying its own exact-integrating-factor ODE,
    driven by the instantaneous spatial average of X."""
    GAMMA = 1.0 + 1.0 / np.sqrt(2.0)

    def __init__(self, A, k_2r, k3, k5, D_X, D_Y, B, N, L, dt):
        self.A, self.r, self.k3, self.k5, self.B = A, k_2r, k3, k5, B
        self.N, self.L, self.dt = N, L, dt
        self.dx = L / N
        k = 2 * np.pi * np.fft.rfftfreq(N, d=self.dx)
        self.ksq = k * k
        self.eX = np.exp(-D_X * self.ksq * dt * 0.5)
        self.eY = np.exp(-D_Y * self.ksq * dt * 0.5)
        X0 = self.A / self.k5          # k1=1 in this project's convention
        self.X0, self.Y0 = X0, self.k3 * self.B / X0
        self.Gbar0 = (self.r + self.k5) * X0   # homogeneous steady G
        self.pX = np.zeros(N); self.pY = np.zeros(N)
        self.pGbar = 0.0                 # deviation of Gbar from Gbar0

    def _diffuse(self):
        self.pX = np.fft.irfft(np.fft.rfft(self.pX) * self.eX, n=self.N)
        self.pY = np.fft.irfft(np.fft.rfft(self.pY) * self.eY, n=self.N)

    def _R(self, pX, pY, Gbar):
        X, Y = self.X0 + pX, self.Y0 + pY
        X2Y = X * X * Y
        return (Gbar - (self.r + self.k3 * self.B + self.k5) * X + X2Y,
                self.k3 * self.B * X - X2Y)

    def _local_jac(self, pX, pY):
        X, Y = self.X0 + pX, self.Y0 + pY
        n = self.N
        J = np.zeros((n, 2, 2))
        J[:, 0, 0] = -(self.r + self.k3 * self.B + self.k5) + 2 * X * Y
        J[:, 0, 1] = X * X
        J[:, 1, 0] = self.k3 * self.B - 2 * X * Y
        J[:, 1, 1] = -X * X
        return J

    @staticmethod
    def _inv2_apply(M, v):
        a, b = M[:, 0, 0], M[:, 0, 1]
        c, d = M[:, 1, 0], M[:, 1, 1]
        det = a * d - b * c
        v0, v1 = v
        return ((d * v0 - b * v1) / det, (-c * v0 + a * v1) / det)

    def _advance_Gbar(self, dt):
        """Exact integrating-factor step for dGbar/dt = A - Gbar + r*<X>,
        treating <X> as constant over the half/full step (it's slowly
        varying relative to dt)."""
        Xavg = self.X0 + self.pX.mean()
        target = self.A - self.Gbar0 + self.r * Xavg  # RHS at pGbar=0 ref
        # d(pGbar)/dt = -pGbar + r*(Xavg - X0)   [since A - Gbar0 + r*X0 = 0]
        drive = self.r * (Xavg - self.X0)
        decay = np.exp(-dt)
        self.pGbar = self.pGbar * decay + drive * (1 - decay)

    def _react(self):
        dt = self.dt
        self._advance_Gbar(dt)  # update once per reaction half (simple, cheap)
        Gbar = self.Gbar0 + self.pGbar
        J = self._local_jac(self.pX, self.pY)
        M = np.broadcast_to(np.eye(2), J.shape) - (self.GAMMA * dt) * J
        M = np.ascontiguousarray(M)
        F0 = self._R(self.pX, self.pY, Gbar)
        k1v = self._inv2_apply(M, tuple(dt * f for f in F0))
        F1 = self._R(self.pX + k1v[0], self.pY + k1v[1], Gbar)
        rhs = tuple(dt * F1[j] - 2.0 * k1v[j] for j in range(2))
        k2v = self._inv2_apply(M, rhs)
        self.pX = self.pX + 1.5 * k1v[0] + 0.5 * k2v[0]
        self.pY = self.pY + 1.5 * k1v[1] + 0.5 * k2v[1]

    def step(self):
        self._diffuse(); self._react(); self._diffuse()

    def run(self, T):
        for _ in range(int(round(T / self.dt))):
            self.step()
        return self


def run_shadow(dt=0.01):
    m = ShadowModelG1D(A=PARAMS['A'], k_2r=k2r, k3=PARAMS['k3'], k5=PARAMS['k5'],
                        D_X=PARAMS['D_X'], D_Y=PARAMS['D_Y'], B=B, N=N, L=L, dt=dt)
    m.pX[:] = tpl['pX']; m.pY[:] = tpl['pY']
    m.run(T_SETTLE)
    return float(m.pX.max())


if __name__ == '__main__':
    t0 = time.time()
    shadow_core = run_shadow()
    print(f"shadow system   core X = {shadow_core:+.4f}   wall={time.time()-t0:.0f}s", flush=True)
    for D_G in (1, 10, 50, 200, 1000):
        t0 = time.time()
        c = run_full(D_G)
        gap = abs(c - shadow_core)
        print(f"D_G={D_G:5d}  full core X = {c:+.4f}   |gap to shadow| = {gap:.4f}   "
              f"wall={time.time()-t0:.0f}s", flush=True)
