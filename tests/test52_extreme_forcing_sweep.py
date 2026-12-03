#!/usr/bin/env python3
"""TEST_52: find the breaking point. Every perturbation tried so far
(wounds, phase mismatch, point forcing, mass injection, deeper
supercriticality, a resonant traveling wave sweeping the whole ring
repeatedly) has used comparably modest strength and found the lattice
resists completely -- heals, stays pinned, stays one coherent pattern.
This pushes ONE clean axis -- traveling-wave forcing amplitude, the
resonant n_poles=328 case from TEST_51 that matches the lattice's own
wavelength (its best shot at dragging the pattern) -- across two orders
of magnitude (0.5 up to 100x the amplitude every prior test used) to
find where, or whether, the resistance actually breaks: does it ever
drag (position shift tracks the forcing), fragment (peak count
changes), or blow up (diverge)?
"""
import numpy as np, sys, time, json, os
sys.path.insert(0, '/home/claude')
from modelg_rosenbrock import ModelG1D as MR

N, L = 4000, 1000.0
FRAC = 1.05
B_CRIT = 30.044
CHECK = 0.5
T_EXTRA = 200.0
CKPT_EVERY = 60.0
V_PHASE = 10.0
N_POLES = 328   # resonant case: matches the lattice's own wavelength

BASELINE_PATH = '/home/claude/test43_baseline.npz'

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

def best_shift(a, b, dx):
    fa, fb = np.fft.rfft(a), np.fft.rfft(b)
    corr = np.fft.irfft(fa * np.conj(fb), n=len(a))
    k = np.argmax(corr)
    if k > len(a) // 2:
        k -= len(a)
    return k * dx, float(corr.max() / (np.linalg.norm(a) * np.linalg.norm(b) + 1e-30))

x = np.linspace(0, L, N, endpoint=False)
bl = np.load(BASELINE_PATH)
pG_base, pX_base, pY_base = bl['pG'], bl['pX'], bl['pY']
npeaks0, _ = count_local_peaks(pX_base, x, N)
print(f"baseline loaded: npeaks={npeaks0}", flush=True)
k_wave = N_POLES * 2 * np.pi / L

def run_case(name, amp):
    final_path = f'/home/claude/test52_{name}.json'
    ckpt_path = f'/home/claude/test52_{name}_ckpt.npz'
    hist_path = f'/home/claude/test52_{name}_hist.json'
    if os.path.exists(final_path):
        print(f"[{name}] already complete, skipping", flush=True)
        return

    print(f"\n######## {name}: AMP={amp} (baseline AMP was 0.5) ########", flush=True)
    m = make_model()
    t = 0.0
    history = []
    diverged = False
    if os.path.exists(ckpt_path):
        ck = np.load(ckpt_path)
        m.pG[:] = ck['pG']; m.pX[:] = ck['pX']; m.pY[:] = ck['pY']
        t = float(ck['t'])
        history = json.load(open(hist_path))
        print(f"  [{name}] resumed at t={t}", flush=True)
    else:
        m.pG[:] = pG_base; m.pX[:] = pX_base; m.pY[:] = pY_base
        print(f"  [{name}] starting fresh from baseline", flush=True)

    t0 = time.time()
    last_ckpt = t
    while t < T_EXTRA:
        force = amp * np.cos(k_wave * (x - V_PHASE * t))
        m.pX += force * CHECK
        try:
            m.run(CHECK)
        except FloatingPointError:
            diverged = True
            print(f"  [{name}] DIVERGED at t={t}", flush=True)
            break
        t += CHECK
        if not np.isfinite(m.pX).all():
            diverged = True
            print(f"  [{name}] DIVERGED (non-finite) at t={t}", flush=True)
            break
        if t % 2 < CHECK:
            npeaks, _ = count_local_peaks(m.pX, x, N)
            shift, corr = best_shift(pX_base, m.pX, L / N)
            forcing_pos = (V_PHASE * t) % L
            amp_range = float(m.pX.max() - m.pX.min())
            history.append((t, npeaks, shift, corr, forcing_pos, amp_range))
        if t % 20 < CHECK:
            print(f"  [{name}] t={t:7.1f} npeaks={npeaks} best_shift={shift:7.2f} "
                  f"corr={corr:.3f} amp_range={amp_range:.2f} forcing_pos={forcing_pos:7.2f} "
                  f"wall={time.time()-t0:.0f}s", flush=True)
        if t - last_ckpt >= CKPT_EVERY:
            np.savez(ckpt_path, pG=m.pG, pX=m.pX, pY=m.pY, t=t)
            json.dump(history, open(hist_path, 'w'))
            last_ckpt = t

    npeaks_f = None
    if not diverged:
        npeaks_f, _ = count_local_peaks(m.pX, x, N)
    result = dict(name=name, amp=amp, n_poles=N_POLES, v_phase=V_PHASE,
                  npeaks_final=npeaks_f, diverged=diverged, history=history,
                  final_pX=(m.pX.tolist() if not diverged else None))
    with open(final_path, 'w') as f:
        json.dump(result, f)
    for p in (ckpt_path, hist_path):
        if os.path.exists(p):
            os.remove(p)
    print(f"  [{name}] DONE npeaks={npeaks_f} diverged={diverged}", flush=True)

for amp in [2.0, 5.0, 10.0, 25.0, 50.0, 100.0]:
    run_case(f'amp{int(amp)}', amp)

print("\nALL DONE")
