import numpy as np, sys, time
sys.path.insert(0, '/home/claude')
from modelg_rosenbrock import ModelG1D as MR

eps = float(sys.argv[1])   # boost strength
T = float(sys.argv[2]) if len(sys.argv) > 2 else 300.0

tpl = np.load('single_pos_isolated.npz')
L, N, dx = float(tpl['L']), int(tpl['N']), float(tpl['dx'])
bc, frac, k2r = float(tpl['bc']), float(tpl['frac']), float(tpl['k_2r'])

m = MR(A=0.5, k1=1.0, k_2r=k2r, k3=1.0, k5=1.0, D_G=1.0, D_X=1.0, D_Y=50.0,
       N=N, L=L, dt=0.01, bc='periodic', B=frac*bc)
m.pG[:] = tpl['pG']; m.pX[:] = tpl['pX']; m.pY[:] = tpl['pY']

# "boost" = add eps * (spatial derivative of the profile) -- the standard way
# to try to kick a localized structure into motion (this is the translation
# mode's conjugate direction). If this system has anything like inertia,
# this should produce persistent drift; if it's purely dissipative/overdamped,
# it should just relax back to standing still.
for f in ('pG', 'pX', 'pY'):
    arr = getattr(m, f)
    d = np.gradient(arr, dx)
    arr += eps * d

t = 0.0
t0 = time.time()
print(f"eps={eps}", flush=True)
while t < T:
    m.run(20.0); t += 20.0
    i = int(np.argmax(m.pX))
    print(f"t={t:7.1f}  peak at x={i*dx:8.2f}  amp={m.pX[i]:.4f}  wall={time.time()-t0:.0f}s", flush=True)
    if not np.isfinite(m.pX).all():
        print("diverged"); break
