#!/usr/bin/env python3
"""TEST_51: the "motor" idea -- concentric mica-ring bearings, rotor
winding inside, stator winding outside. A real stator/rotor pair
doesn't push one fixed spot (TEST_43) -- it produces a spatial field
pattern (set by how many pole-pairs the winding has) that TRAVELS
around the ring at the rotor's rotation speed, the way an induction or
synchronous motor's field does. This builds that directly: a forcing
term AMP*cos(k*x - k*v_phase*t), global around the whole ring, with k
set by the pole count. Two pole counts: a generic small motor (4 poles)
and a "resonant" case where the pole count matches the lattice's own
peak count (328) so the forcing's own wavelength matches the pattern's
native wavelength almost exactly.

The real question, sharper than TEST_43's: does the lattice get DRAGGED
ALONG by a traveling force (entrainment, like a synchronous motor's
rotor locking to the stator field), or does it stay pinned in place
even under a field that's actively trying to carry it around? Measured
via circular cross-correlation against the original locked pattern --
if the best-matching shift tracks the forcing wave's own position over
time, that's real entrainment; if it stays near zero, the lattice is
resisting.
"""
import numpy as np, sys, time, json, os
sys.path.insert(0, '/home/claude')
from modelg_rosenbrock import ModelG1D as MR

N, L = 4000, 1000.0
FRAC = 1.05
B_CRIT = 30.044
CHECK = 0.5
T_EXTRA = 300.0
CKPT_EVERY = 60.0
AMP = 0.5
V_PHASE = 10.0   # traveling-wave speed, length-units/time; lap time = L/V_PHASE = 100

BASELINE_PATH = '/home/claude/test43_baseline.npz'  # reuse TEST_43's locked lattice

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
    """Circular cross-correlation via FFT; returns the lag (in length
    units) that best aligns b onto a, and the peak correlation value."""
    fa, fb = np.fft.rfft(a), np.fft.rfft(b)
    corr = np.fft.irfft(fa * np.conj(fb), n=len(a))
    k = np.argmax(corr)
    if k > len(a) // 2:
        k -= len(a)
    return k * dx, float(corr.max() / (np.linalg.norm(a) * np.linalg.norm(b)))

x = np.linspace(0, L, N, endpoint=False)
bl = np.load(BASELINE_PATH)
pG_base, pX_base, pY_base = bl['pG'], bl['pX'], bl['pY']
npeaks0, _ = count_local_peaks(pX_base, x, N)
print(f"baseline loaded: npeaks={npeaks0}", flush=True)

def run_case(name, n_poles):
    final_path = f'/home/claude/test51_{name}.json'
    ckpt_path = f'/home/claude/test51_{name}_ckpt.npz'
    hist_path = f'/home/claude/test51_{name}_hist.json'
    if os.path.exists(final_path):
        print(f"[{name}] already complete, skipping", flush=True)
        return

    k_wave = n_poles * 2 * np.pi / L
    print(f"\n######## {name}: n_poles={n_poles}  k_wave={k_wave:.4f} "
          f"(lattice's own k*~2.236)  v_phase={V_PHASE}  lap_time={L/V_PHASE} ########", flush=True)
    m = make_model()
    t = 0.0
    history = []  # (t, npeaks, best_shift, corr, forcing_phase_position)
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
        force = AMP * np.cos(k_wave * (x - V_PHASE * t))
        m.pX += force * CHECK
        m.run(CHECK)
        t += CHECK
        if t % 2 < CHECK:
            npeaks, _ = count_local_peaks(m.pX, x, N)
            shift, corr = best_shift(pX_base, m.pX, L / N)
            forcing_pos = (V_PHASE * t) % L
            history.append((t, npeaks, shift, corr, forcing_pos))
        if t % 20 < CHECK:
            print(f"  [{name}] t={t:7.1f} npeaks={npeaks} best_shift={shift:7.2f} "
                  f"corr={corr:.3f} forcing_pos={forcing_pos:7.2f} wall={time.time()-t0:.0f}s", flush=True)
        if t - last_ckpt >= CKPT_EVERY:
            np.savez(ckpt_path, pG=m.pG, pX=m.pX, pY=m.pY, t=t)
            json.dump(history, open(hist_path, 'w'))
            last_ckpt = t
        if not np.isfinite(m.pX).all():
            print(f"  [{name}] diverged", flush=True)
            break

    npeaks_f, _ = count_local_peaks(m.pX, x, N)
    result = dict(name=name, n_poles=n_poles, v_phase=V_PHASE, npeaks_final=npeaks_f,
                  history=history, final_pX=m.pX.tolist())
    with open(final_path, 'w') as f:
        json.dump(result, f)
    for p in (ckpt_path, hist_path):
        if os.path.exists(p):
            os.remove(p)
    print(f"  [{name}] DONE npeaks={npeaks_f}", flush=True)

run_case('poles4', 4)
run_case('poles328', 328)
print("\nALL DONE")
