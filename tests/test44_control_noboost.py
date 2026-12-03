#!/usr/bin/env python3
"""TEST_44 control: identical to the boost cases but with NO boost at
all -- just the locked baseline run forward in time. Needed to tell
apart "boost-induced mass redistribution" from ordinary ambient
inhomogeneity/drift the lattice would show on its own (ring peaks
aren't perfectly identical to begin with -- spacing varies 2.75-3.25 --
so individual peak heights may drift even unperturbed).
"""
import numpy as np, sys, time, json, os
sys.path.insert(0, '/home/claude')
from modelg_rosenbrock import ModelG1D as MR

N, L = 4000, 1000.0
FRAC = 1.05
B_CRIT = 30.044
CHECK = 1.0
T_EXTRA = 600.0
CKPT_EVERY = 60.0
X0_BOOST = 500.0
BASELINE_PATH = '/home/claude/test44_baseline.npz'
final_path = '/home/claude/test44_boost0x_control.json'
ckpt_path = '/home/claude/test44_control_ckpt.npz'
hist_path = '/home/claude/test44_control_hist.json'

def make_model():
    return MR(A=14.0, B=FRAC * B_CRIT, k1=1.0, k_2r=0.1, k3=1.0, k5=0.9,
              D_G=1.0, D_X=1.0, D_Y=12.0, N=N, L=L, dt=0.002, bc='periodic')

def count_local_peaks(field, x, N, thresh=0.5):
    above = field > thresh
    if not above.any():
        return 0, []
    idx = np.where(above)[0]
    breaks = np.where(np.diff(idx) > 1)[0]
    runs = np.split(idx, breaks + 1)
    if len(runs) > 1 and runs[0][0] == 0 and runs[-1][-1] == N - 1:
        runs[0] = np.concatenate([runs[-1], runs[0]])
        runs.pop()
    positions = [float(x[r[np.argmax(field[r])]]) for r in runs]
    return len(runs), positions

x = np.linspace(0, L, N, endpoint=False)
bl = np.load(BASELINE_PATH)
pG_base, pX_base, pY_base = bl['pG'], bl['pX'], bl['pY']

npeaks0, pos0 = count_local_peaks(pX_base, x, N)
pos0 = np.array(sorted(pos0))
j0 = np.argmin(np.abs(((pos0 - X0_BOOST + L/2) % L) - L/2))
ring1_idx = [(j0 - 1) % npeaks0, (j0 + 1) % npeaks0]
ring2_idx = [(j0 - 2) % npeaks0, (j0 + 2) % npeaks0]
boost_site = pos0[j0]
window_mask = np.abs(((x - boost_site + L/2) % L) - L/2) < 20.0

def local_amp(pX_field, site_x, half=1.5):
    mask = np.abs(((x - site_x + L/2) % L) - L/2) < half
    return float(pX_field[mask].max())

m = make_model()
t = 0.0
history = []
if os.path.exists(ckpt_path):
    ck = np.load(ckpt_path)
    m.pG[:] = ck['pG']; m.pX[:] = ck['pX']; m.pY[:] = ck['pY']
    t = float(ck['t'])
    history = json.load(open(hist_path))
    print(f"resumed at t={t}", flush=True)
else:
    m.pG[:] = pG_base; m.pX[:] = pX_base; m.pY[:] = pY_base
    print("starting fresh (no boost, pure control)", flush=True)

t0 = time.time()
last_ckpt = t
while t < T_EXTRA:
    m.run(CHECK)
    t += CHECK
    if t % 5 < CHECK:
        npeaks, _ = count_local_peaks(m.pX, x, N)
        amp_site = local_amp(m.pX, boost_site)
        amp_r1 = [local_amp(m.pX, pos0[i]) for i in ring1_idx]
        amp_r2 = [local_amp(m.pX, pos0[i]) for i in ring2_idx]
        mass_window = float(m.pX[window_mask].sum()) * (L / N)
        history.append((t, npeaks, amp_site, amp_r1, amp_r2, mass_window))
    if t % 25 < CHECK:
        print(f"t={t:7.1f}  npeaks={npeaks}  site_amp={amp_site:.4f}  "
              f"ring1={[f'{a:.3f}' for a in amp_r1]}  ring2={[f'{a:.3f}' for a in amp_r2]}  "
              f"mass_win={mass_window:.4f}  wall={time.time()-t0:.0f}s", flush=True)
    if t - last_ckpt >= CKPT_EVERY:
        np.savez(ckpt_path, pG=m.pG, pX=m.pX, pY=m.pY, t=t)
        json.dump(history, open(hist_path, 'w'))
        last_ckpt = t

npeaks_f, positions_f = count_local_peaks(m.pX, x, N)
result = dict(name='boost0x_control', boost_mult=0.0, boost_site=boost_site,
              npeaks_final=npeaks_f, history=history, final_pX=m.pX.tolist())
with open(final_path, 'w') as f:
    json.dump(result, f)
for p in (ckpt_path, hist_path):
    if os.path.exists(p):
        os.remove(p)
print("DONE")
