#!/usr/bin/env python3
"""Tests putting the k5 on/off switch INSIDE the running loop, toggled
repeatedly, instead of flipping it once. The one-shot quench (TEST_28's
addendum) just diverged because k5 is the only thing damping X. The
periodic-toggle math says a repeating (never-static) protocol isn't
covered by the same zero-forcing theorem -- only the "k5 on" phase's
net phi_X is constrained to cancel, leaving the "off" phase free. This
checks whether that actually produces a stable, bounded, perpetually-
pulsing nonzero-mass state, or whether it just diverges anyway (net
growth per cycle > 0) or decays back to the static zero (net growth
per cycle <= 0).
"""
import numpy as np, sys, time, json
sys.path.insert(0, '/home/claude')
from modelg_rosenbrock import ModelG1D as MR

N, L = 4000, 1000.0
FRAC = 1.05
B_CRIT = 30.044
m = MR(A=14.0, B=FRAC * B_CRIT, k1=1.0, k_2r=0.1, k3=1.0, k5=0.9,
       D_G=1.0, D_X=1.0, D_Y=12.0, N=N, L=L, dt=0.002, bc='periodic')
rng = np.random.default_rng(3)
m.pX += 1e-4 * rng.standard_normal(N)
m.pG += 1e-4 * rng.standard_normal(N)
m.pY += 1e-4 * rng.standard_normal(N)

K5_NORMAL = 0.9
T_OFF, T_ON = 0.3, 1.0   # seconds of "off" (growth) then "on" (damping) per cycle
CHECK = 0.1

t = 0.0
history = []
t0 = time.time()
BURST_SETTLE_T = 79.0   # let the natural burst happen first, same as before
cycling = False
phase_t = 0.0
phase = 'pre'

while t < 350.0:
    m.run(CHECK)
    t += CHECK
    mean_pX = float(m.pX.mean())
    maxv, minv = float(m.pX.max()), float(m.pX.min())

    if not cycling and t >= BURST_SETTLE_T:
        cycling = True
        phase = 'off'
        phase_t = 0.0
        print(f">>> starting k5 pulse cycle at t={t:.1f}")

    if cycling:
        phase_t += CHECK
        if phase == 'off' and phase_t >= T_OFF:
            phase = 'on'; phase_t = 0.0; m.k5 = K5_NORMAL
        elif phase == 'on' and phase_t >= T_ON:
            phase = 'off'; phase_t = 0.0; m.k5 = 0.0

    history.append((t, mean_pX, maxv, minv, m.k5))
    print(f"t={t:6.1f}  <pX>={mean_pX: 9.5f}  max={maxv:9.3f}  min={minv:10.3f}  k5={m.k5:.1f}  phase={phase}")

    if not np.isfinite(m.pX).all() or np.abs(m.pX).max() > 1e5:
        print("  diverged / blew up"); break

print(f"wall time: {time.time()-t0:.1f}s")
with open('/home/claude/pulse_history.json', 'w') as f:
    json.dump(history, f)
