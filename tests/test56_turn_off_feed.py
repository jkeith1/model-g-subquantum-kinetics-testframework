#!/usr/bin/env python3
"""TEST_56: the decisive test for "is this energy from nothing." Every
test so far has kept B fixed above B_crit forever -- an implicit,
never-depleting external supply feeding the reaction. If the lattice
is a genuine dissipative structure (like a flame or a whirlpool) rather
than something self-sustaining from nothing, then cutting that supply
below threshold must make it decay back to the flat uniform state --
no amount of prior self-healing or energy-extraction robustness should
save it, because without the continuous drive there's nothing left to
heal WITH.

Procedure: start from the locked baseline (328 peaks). Run normally for
a while (feed ON, B = FRAC*B_CRIT, supercritical). Then, with no other
change, drop B to a SUBCRITICAL value and keep running. Track amplitude
and peak count. Predicted outcome if this is an ordinary dissipative
structure: amplitude decays toward zero and peaks vanish once the feed
is cut. If it does NOT decay, that's the real anomaly.
"""
import numpy as np, sys, time, json, os
sys.path.insert(0, '/home/claude')
from modelg_rosenbrock import ModelG1D as MR

N, L = 4000, 1000.0
FRAC = 1.05
B_CRIT = 30.044
CHECK = 0.5
T_ON = 50.0           # run with feed ON first, to confirm baseline is stable/locked
T_OFF_DURATION = 300.0  # then run with feed OFF this long
CKPT_EVERY = 20.0
SUBCRIT_FRAC = 0.5     # B dropped to 0.5 * B_crit -- well below threshold

BASELINE_PATH = '/home/claude/test43_baseline.npz'
FINAL_PATH = '/home/claude/test56_result.json'
CKPT_PATH = '/home/claude/test56_ckpt.npz'
HIST_PATH = '/home/claude/test56_hist.json'

def make_model(B):
    return MR(A=14.0, B=B, k1=1.0, k_2r=0.1, k3=1.0, k5=0.9,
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
npeaks0, _ = count_local_peaks(pX_base, x, N)
print(f"baseline loaded: npeaks={npeaks0}  B_on={FRAC*B_CRIT:.3f}  "
      f"B_off={SUBCRIT_FRAC*B_CRIT:.3f} (B_crit={B_CRIT})", flush=True)

if os.path.exists(FINAL_PATH):
    print("already complete", flush=True)
    sys.exit(0)

phase = 'on'
t = 0.0
history = []  # (t, phase, npeaks, amp)
if os.path.exists(CKPT_PATH):
    ck = np.load(CKPT_PATH)
    t = float(ck['t'])
    phase = str(ck['phase'])
    saved = json.load(open(HIST_PATH))
    history = saved
    m = make_model(FRAC * B_CRIT if phase == 'on' else SUBCRIT_FRAC * B_CRIT)
    m.pG[:] = ck['pG']; m.pX[:] = ck['pX']; m.pY[:] = ck['pY']
    print(f"resumed at t={t}, phase={phase}", flush=True)
else:
    m = make_model(FRAC * B_CRIT)
    m.pG[:] = pG_base; m.pX[:] = pX_base; m.pY[:] = pY_base
    print("starting fresh from baseline, feed ON", flush=True)

t0 = time.time()
last_ckpt = t
while True:
    if phase == 'on' and t >= T_ON:
        print(f"\n######## t={t:.1f}: CUTTING FEED, B {FRAC*B_CRIT:.3f} -> "
              f"{SUBCRIT_FRAC*B_CRIT:.3f} (subcritical) ########", flush=True)
        m.B = SUBCRIT_FRAC * B_CRIT
        phase = 'off'
    if phase == 'off' and t >= T_ON + T_OFF_DURATION:
        break

    m.run(CHECK)
    t += CHECK
    if t % 2 < CHECK:
        npeaks, _ = count_local_peaks(m.pX, x, N)
        amp = float(m.amp()) if hasattr(m, 'amp') else float(np.std(m.pX))
        history.append((t, phase, npeaks, amp))
    if t % 10 < CHECK:
        print(f"t={t:7.1f} phase={phase:>3} npeaks={npeaks} amp={amp:.5f} wall={time.time()-t0:.0f}s", flush=True)
    if t - last_ckpt >= CKPT_EVERY:
        np.savez(CKPT_PATH, pG=m.pG, pX=m.pX, pY=m.pY, t=t, phase=phase)
        json.dump(history, open(HIST_PATH, 'w'))
        last_ckpt = t
    if not np.isfinite(m.pX).all():
        print(f"DIVERGED at t={t}", flush=True)
        break

npeaks_f, _ = count_local_peaks(m.pX, x, N)
amp_f = float(np.std(m.pX))
result = dict(t_on=T_ON, t_off_duration=T_OFF_DURATION, b_on=FRAC*B_CRIT,
              b_off=SUBCRIT_FRAC*B_CRIT, npeaks_final=npeaks_f, amp_final=amp_f,
              history=history, final_pX=m.pX.tolist())
with open(FINAL_PATH, 'w') as f:
    json.dump(result, f)
for p in (CKPT_PATH, HIST_PATH):
    if os.path.exists(p):
        os.remove(p)
print(f"DONE npeaks_final={npeaks_f} amp_final={amp_f:.5f}", flush=True)
