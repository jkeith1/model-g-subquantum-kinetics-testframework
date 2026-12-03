#!/usr/bin/env python3
"""v2 of the mica-loop test. v1 failed for an obvious reason: a
permanently-open feed zone (k5=0 forever at one spot) is just a
permanent puncture in the only damping term -- identical mechanism to
the one-shot quench, it blows up locally whether or not anything is
there. That's not a recirculating pump, that's a hole.

A real recirculating loop (ring laser cavity, delay line) only adds
energy WHEN the circulating pulse arrives at the pump point, and is
otherwise passive. So here: keep k5 UNIFORM and normal everywhere,
all the time (so the medium is never permanently punctured) -- and
instead, every time the traveling structure's peak crosses a fixed
'feed gate' in space, inject one fixed, finite kick of extra X mass
right there (a brief, bounded boost), then go back to being fully
damped until the next lap. This is feeding the LOOP, not punching a
hole in the medium.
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
GATE_HALF = 8.0   # narrower detection window right at the feed point
dist_to_feed = np.minimum(np.abs(x - FEED_X0), L - np.abs(x - FEED_X0))
feed_profile = np.exp(-(dist_to_feed / FEED_HALF) ** 2)  # smooth kick shape
gate_mask = dist_to_feed < GATE_HALF

KICK_AMPLITUDE = 0.5   # fixed, finite mass added per lap -- NOT unbounded
REFRACTORY = 3.0       # min time between kicks so it can't re-trigger mid-kick

CHECK = 0.5
t = 0.0
history = []
t0 = time.time()
n_kicks = 0
last_kick_t = -1e9

while t < 500.0:
    m.run(CHECK)
    t += CHECK

    # detect: is the traveling peak currently inside the gate, and above
    # a real threshold (so ambient noise can't trigger it), and are we
    # out of the refractory period?
    peak_idx = int(np.argmax(m.pX))
    peak_val = float(m.pX[peak_idx])
    in_gate = bool(gate_mask[peak_idx])

    if in_gate and peak_val > 0.3 and (t - last_kick_t) > REFRACTORY:
        m.pX += KICK_AMPLITUDE * feed_profile
        n_kicks += 1
        last_kick_t = t

    mean_pX = float(m.pX.mean())
    maxv, minv = float(m.pX.max()), float(m.pX.min())
    argmax_x = float(x[peak_idx])

    history.append((t, mean_pX, maxv, minv, argmax_x, n_kicks))
    print(f"t={t:6.1f}  <pX>={mean_pX: 9.5f}  max={maxv:9.3f}  argmax_x={argmax_x:7.1f}  kicks={n_kicks}")

    if not np.isfinite(m.pX).all() or np.abs(m.pX).max() > 1e5:
        print("  diverged / blew up"); break

print(f"wall time: {time.time()-t0:.1f}s")
with open('/home/claude/loop_feed_history2.json', 'w') as f:
    json.dump(history, f)
