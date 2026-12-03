import numpy as np, sys, time
sys.path.insert(0, '/home/claude')
from modelg_rosenbrock import ModelG1D as MR

omega = float(sys.argv[1])
Aext = float(sys.argv[2]) if len(sys.argv) > 2 else 0.02
T = float(sys.argv[3]) if len(sys.argv) > 3 else 300.0

tpl = np.load('single_pos_isolated.npz')
L_old, N_old, dx = float(tpl['L']), int(tpl['N']), float(tpl['dx'])
bc, frac, k2r = float(tpl['bc']), float(tpl['frac']), float(tpl['k_2r'])
mid_old = N_old // 2
HW = 180
unit = {f: tpl[f][mid_old - HW: mid_old + HW + 1].copy() for f in ('pG', 'pX', 'pY')}

C = 125.0
N = int(round(C/dx))
m = MR(A=0.5, k1=1.0, k_2r=k2r, k3=1.0, k5=1.0, D_G=1.0, D_X=1.0, D_Y=50.0,
       N=N, L=C, dt=0.01, bc='periodic', B=frac*bc)
for f in ('pG','pX','pY'):
    field = np.zeros(N)
    for p in [0.0, 62.5]:
        c = int(round(p/dx)) % N
        idx = (c - HW + np.arange(2*HW+1)) % N
        np.add.at(field, idx, unit[f])
    getattr(m, f)[:] = field
m.run(100.0)  # settle to the clean lattice before driving starts

dt = m.dt
core_idx = 0
t = 0.0
hist = []
t0 = time.time()
nsteps_per_report = 200  # 2.0 time units
while t < T:
    for _ in range(nsteps_per_report):
        m.step()
        t += dt
        # uniform oscillating "ambient gravity field" coupled into G
        m.pG += dt * Aext * np.cos(omega * t)
    hist.append((t, float(m.pX[core_idx])))
hist = np.array(hist)
# steady-state oscillation amplitude: use the last third of the run, after transient
tail = hist[hist[:,0] > T*0.66]
amp = (tail[:,1].max() - tail[:,1].min()) / 2
mean = tail[:,1].mean()
print(f"omega={omega:.4f}  Aext={Aext}  steady-state X-oscillation amplitude={amp:.5f}  mean={mean:.5f}  wall={time.time()-t0:.0f}s")
