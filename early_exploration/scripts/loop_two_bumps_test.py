#!/usr/bin/env python3
"""TEST_33: TEST_31's working loop (bulk advection + feed-gate kick)
but seeded with TWO bumps instead of one. Key wrinkle: advection moves
the WHOLE field rigidly, so two bumps seeded far apart keep a fixed
separation forever -- they'd never catch up to each other, just take
turns at the gate. To get actual interaction, seed them close enough
to compete directly, and note that the kick logic only ever feeds the
single GLOBAL peak -- if both bumps are near each other and of
similar size, only one of them gets each kick. Does one win and the
other starve (like the Ostwald-ripening competition TEST_26/27 found
in the natural burst-and-coarsen dynamics), or do both survive by
taking turns?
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

# two bumps, close enough to directly interact/compete
BUMP1_X0, BUMP2_X0 = 480.0, 540.0   # 60 units apart
SEED_HALF = 15.0
bump1 = 0.6 * np.exp(-((x - BUMP1_X0) / SEED_HALF) ** 2)
bump2 = 0.6 * np.exp(-((x - BUMP2_X0) / SEED_HALF) ** 2)
m.pX += bump1 + bump2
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

# track local maxima count/positions each step so we can see whether
# two distinct structures persist or merge into one
def count_local_peaks(field, thresh=0.5):
    above = field > thresh
    # count contiguous True runs on the periodic domain
    if not above.any():
        return 0, []
    idx = np.where(above)[0]
    # find run boundaries
    breaks = np.where(np.diff(idx) > 1)[0]
    runs = np.split(idx, breaks + 1)
    # merge wraparound run if first and last touch
    if len(runs) > 1 and runs[0][0] == 0 and runs[-1][-1] == N - 1:
        runs[0] = np.concatenate([runs[-1], runs[0]])
        runs.pop()
    peak_positions = [float(x[r[np.argmax(field[r])]]) for r in runs]
    return len(runs), peak_positions

t = 0.0
history = []
t0 = time.time()
n_kicks = 0
last_kick_t = -1e9

while t < 500.0:
    m.run(CHECK)
    m.pX = advect(m.pX)
    m.pG = advect(m.pG)
    m.pY = advect(m.pY)
    t += CHECK

    peak_idx = int(np.argmax(m.pX))
    peak_val = float(m.pX[peak_idx])
    in_gate = bool(gate_mask[peak_idx])

    if in_gate and peak_val > 0.3 and (t - last_kick_t) > REFRACTORY:
        m.pX = m.pX + KICK_AMPLITUDE * feed_profile
        n_kicks += 1
        last_kick_t = t

    npeaks, peak_positions = count_local_peaks(m.pX, thresh=0.5)
    mean_pX = float(m.pX.mean())
    maxv, minv = float(m.pX.max()), float(m.pX.min())

    history.append((t, mean_pX, maxv, minv, npeaks, peak_positions, n_kicks))
    print(f"t={t:6.1f}  <pX>={mean_pX: 9.5f}  max={maxv:9.3f}  min={minv:9.3f}  npeaks={npeaks}  pos={['%.1f'%p for p in peak_positions]}  kicks={n_kicks}")

    if not np.isfinite(m.pX).all() or np.abs(m.pX).max() > 1e5:
        print("  diverged / blew up"); break

print(f"wall time: {time.time()-t0:.1f}s")
with open('/home/claude/loop_two_bumps_history.json', 'w') as f:
    json.dump(history, f)
