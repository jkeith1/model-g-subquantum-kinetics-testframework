import numpy as np, sys, time
sys.path.insert(0, '/home/claude')
from drift_DY_continuation import step_DY, MR, L, N, B_FIXED, PARAMS, peak_x, SETTLE

tpl = np.load('single_pos_isolated.npz')
# rebuild the chain quickly by re-running the coarse continuation down to D_Y=42 (known good)
pG, pX, pY = tpl['pG'].copy(), tpl['pX'].copy(), tpl['pY'].copy()
for D_Y in (48,46,44,42):
    m = MR(D_Y=D_Y, N=N, L=L, dt=0.01, bc='periodic', B=B_FIXED, **PARAMS)
    m.pG[:] = pG; m.pX[:] = pX; m.pY[:] = pY
    m.run(SETTLE)
    pG, pX, pY = m.pG.copy(), m.pX.copy(), m.pY.copy()
print("reached D_Y=42, amp=", float(pX.max()), flush=True)

for D_Y in (41.5, 41, 40.5, 40, 39.5, 39):
    t0=time.time()
    pG2, pX2, pY2, amp, result = step_DY(D_Y, pG, pX, pY, seed=int(D_Y*10))
    if pG2 is None:
        print(f"D_Y={D_Y:5.1f}  {result}  wall={time.time()-t0:.0f}s", flush=True)
        break
    if isinstance(result, str):
        print(f"D_Y={D_Y:5.1f}  amp={amp:+.4f}  {result}  wall={time.time()-t0:.0f}s", flush=True)
        break
    print(f"D_Y={D_Y:5.1f}  amp={amp:+.4f}  v={result:+.6f}  wall={time.time()-t0:.0f}s", flush=True)
    pG, pX, pY = pG2, pX2, pY2
