#!/usr/bin/env python3
"""The combined mica-loop test. TEST_30 showed the feed-gate mechanism
works but nothing in Model G self-propels (confirmed independently by
TEST_19/20: no drift bifurcation anywhere scanned, with frac or with the
diffusion ratio D_Y). So instead of waiting for a soliton to swim
through a still medium, move the medium itself: advect the whole
field around the periodic ring at a fixed velocity, exactly, via the
Fourier shift theorem (multiply the spectrum by exp(-i k v dt) each
step -- zero numerical diffusion, exact translation on a periodic
domain). This is the literal mica loop: the loop itself physically
carries whatever has formed in it past a fixed feed point, lap after
lap, rather than asking the structure to move through stationary stuff.

Combined with TEST_30's correctly-built feed gate (bounded kick, firing
only when something crosses, with a refractory period), this is the
actual combined experiment: forced circulation + repeated feeding.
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

V_LOOP = 15.0          # advection speed: lap time = L / V_LOOP = ~66.7 time units
CHECK = 0.5
shift_phase_factor = np.exp(-1j * k * V_LOOP * CHECK)

def advect(field):
    return np.real(np.fft.ifft(np.fft.fft(field) * shift_phase_factor))

t = 0.0
history = []
t0 = time.time()
n_kicks = 0
last_kick_t = -1e9

while t < 600.0:
    m.run(CHECK)
    # bulk transport: carry the whole loop's contents past the fixed feed point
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

    mean_pX = float(m.pX.mean())
    maxv, minv = float(m.pX.max()), float(m.pX.min())
    argmax_x = float(x[peak_idx])

    history.append((t, mean_pX, maxv, minv, argmax_x, n_kicks))
    print(f"t={t:6.1f}  <pX>={mean_pX: 9.5f}  max={maxv:9.3f}  min={minv:9.3f}  argmax_x={argmax_x:7.1f}  kicks={n_kicks}")

    if not np.isfinite(m.pX).all() or np.abs(m.pX).max() > 1e5:
        print("  diverged / blew up"); break

print(f"wall time: {time.time()-t0:.1f}s")
with open('/home/claude/loop_combined_history.json', 'w') as f:
    json.dump(history, f)
