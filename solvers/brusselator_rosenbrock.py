#!/usr/bin/env python3
"""
Brusselator, 1D periodic ring, same numerical scheme as modelg_rosenbrock.py
(exact spectral diffusion + ROS2 linearly-implicit reaction step) -- built
as an independent second system to test whether Model G's near-threshold
amplitude scaling (TEST_47) is a genuine universality-class signature or
an artifact of Model G's own specific equations.

    du/dt = Du*u_xx + A - (B+1)*u + u^2*v
    dv/dt = Dv*v_xx + B*u - u^2*v

Uniform steady state: u0=A, v0=B/A.
"""
import numpy as np

GAMMA = 1.0 + 1.0/np.sqrt(2.0)

class Brusselator1D:
    def __init__(self, A=4.5, B=10.0, Du=1.0, Dv=12.0, N=1000, L=250.0, dt=0.002):
        self.A, self.B, self.Du, self.Dv = A, B, Du, Dv
        self.N, self.L, self.dt = N, L, dt
        self.dx = L/N
        self.xg = np.arange(N)*self.dx
        k = 2*np.pi*np.fft.rfftfreq(N, d=self.dx)
        self.ksq = k*k
        self.eU = np.exp(-Du*self.ksq*dt*0.5)
        self.eV = np.exp(-Dv*self.ksq*dt*0.5)
        self.u0, self.v0 = A, B/A
        self.reset()

    def reset(self):
        self.pu = np.zeros(self.N)
        self.pv = np.zeros(self.N)

    @property
    def u(self): return self.u0 + self.pu
    @property
    def v(self): return self.v0 + self.pv

    def jac_uniform(self):
        A, B = self.A, self.B
        return np.array([[B-1.0, A*A],
                          [-B,   -A*A]])

    def lam_max(self, kmax=4.0, nk=400):
        J = self.jac_uniform()
        Dm = np.diag([self.Du, self.Dv])
        ks = np.linspace(0, kmax, nk)
        lam = np.linalg.eigvals(J[None] - (ks**2)[:,None,None]*Dm[None]).real.max(axis=1)
        i = int(np.argmax(lam))
        return float(lam[i]), float(ks[i])

    def B_crit(self, lo=1e-3, hi=200.0, iters=50):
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

    def _T(self, a): return np.fft.rfft(a)
    def _Ti(self, a): return np.fft.irfft(a, n=self.N)

    def _diffuse(self):
        self.pu = self._Ti(self._T(self.pu)*self.eU)
        self.pv = self._Ti(self._T(self.pv)*self.eV)

    def _R(self, pu, pv):
        u, v = self.u0+pu, self.v0+pv
        A, B = self.A, self.B
        du = A - (B+1.0)*u + u*u*v
        dv = B*u - u*u*v
        return du, dv

    def _react(self):
        A, B = self.A, self.B
        u, v = self.u, self.v
        # analytic 2x2 Jacobian at current state
        f_u = -(B+1.0) + 2.0*u*v
        f_v = u*u
        g_u = B - 2.0*u*v
        g_v = -u*u
        dt, gam = self.dt, GAMMA
        # stage 1: (I - gam*dt*J) k1 = R(y0)
        R0u, R0v = self._R(self.pu, self.pv)
        a, b, c, d = 1-gam*dt*f_u, -gam*dt*f_v, -gam*dt*g_u, 1-gam*dt*g_v
        det = a*d - b*c
        k1u = (d*R0u - b*R0v)/det
        k1v = (a*R0v - c*R0u)/det
        # stage 2
        pu2 = self.pu + dt*k1u
        pv2 = self.pv + dt*k1v
        R1u, R1v = self._R(pu2, pv2)
        rhsu = R1u - 2.0*gam*dt*f_u*k1u - 2.0*gam*dt*f_v*k1v
        rhsv = R1v - 2.0*gam*dt*g_u*k1u - 2.0*gam*dt*g_v*k1v
        k2u = (d*rhsu - b*rhsv)/det
        k2v = (a*rhsv - c*rhsu)/det
        self.pu += dt*(0.5*k1u + 0.5*k2u)
        self.pv += dt*(0.5*k1v + 0.5*k2v)

    def step(self):
        self._diffuse()
        self._react()
        self._diffuse()

    def run(self, T):
        nsteps = int(round(T/self.dt))
        for _ in range(nsteps):
            self.step()

    def amp(self):
        return float(np.std(self.pu))
