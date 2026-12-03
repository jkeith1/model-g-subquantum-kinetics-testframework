#!/usr/bin/env python3
"""Quick check: was TEST_31's 'single soliton' actually a full lattice
all along, like TEST_33's? Same exact setup as loop_combined_test.py,
but counting peaks throughout instead of just tracking the global max.
"""
import numpy as np, sys, time, json
sys.path.insert(0, '/home/claude')
from modelg_rosenbrock import ModelG1D as MR

N, L = 4000, 1000.0
FRAC = 1.05
B_CRIT = 30.044

m = MR(A=14.0, B=FRAC * B_CRIT, k1=1.0, k_2r=0.1, k3=1.0, k5=0.9,
       D_G=1.0, D_X=1.0, D_Y=12.0, N=N, L=L, dt=0.002, bc='periodic')

x = np.linspace(0, L, N, endpoint=False)
dx = L / N
k = 2 * np.pi * np.fft.fftfreq(N, d=dx)

SEED_X0 = 500.0
SEED_HALF = 15.0
bump = 0.6 * np.exp(-((x - SEED_X0) / SEED_HALF) ** 2)
m.pX += bump
rng = np.random.default_rng(3)
m.pX += 1e-5 * rng.standard_normal(N)
m.pG += 1e-5 * rng.standard_normal(N)
m.pY += 1e-5 * rng.standard_normal(N)

FEED_X0 = 0.0
FEED_HALF = 20.0
GATE_HALF = 8.0
dist_to_feed = np.minimum(np.abs(x - FEED_X0), L - np.abs(x - FEED_X0))
feed_profile = np.exp(-(dist_to_feed / FEED_HALF) ** 2)
gate_mask = dist_to_feed < GATE_HALF

KICK_AMPLITUDE = 0.5
REFRACTORY = 3.0
V_LOOP = 15.0
CHECK = 0.5
shift_phase_factor = np.exp(-1j * k * V_LOOP * CHECK)

def advect(field):
    return np.real(np.fft.ifft(np.fft.fft(field) * shift_phase_factor))

def count_local_peaks(field, thresh=0.5):
    above = field > thresh
    if not above.any():
        return 0
    idx = np.where(above)[0]
    breaks = np.where(np.diff(idx) > 1)[0]
    runs = np.split(idx, breaks + 1)
    if len(runs) > 1 and runs[0][0] == 0 and runs[-1][-1] == N - 1:
        runs[0] = np.concatenate([runs[-1], runs[0]])
        runs.pop()
    return len(runs)

t = 0.0
t0 = time.time()
n_kicks = 0
last_kick_t = -1e9

while t < 200.0:  # just need to get past the burst + a bit of settling
    m.run(CHECK)
    m.pX = advect(m.pX); m.pG = advect(m.pG); m.pY = advect(m.pY)
    t += CHECK
    peak_idx = int(np.argmax(m.pX))
    peak_val = float(m.pX[peak_idx])
    in_gate = bool(gate_mask[peak_idx])
    if in_gate and peak_val > 0.3 and (t - last_kick_t) > REFRACTORY:
        m.pX = m.pX + KICK_AMPLITUDE * feed_profile
        n_kicks += 1
        last_kick_t = t
    if t % 10 < CHECK:
        npeaks = count_local_peaks(m.pX)
        print(f"t={t:6.1f}  max={m.pX.max():8.3f}  min={m.pX.min():9.3f}  npeaks={npeaks}  kicks={n_kicks}")

print(f"wall time: {time.time()-t0:.1f}s")
