#!/usr/bin/env python3
"""The actual 'mica loop' test: a physical RING (periodic 1D domain --
bend the medium back on itself), with a disturbance traveling around it,
and a narrow fixed FEED ZONE in space that re-injects energy into
whatever structure passes through it -- recirculation with a local pump,
like a ring laser cavity or a recirculating delay line. This is different
from pulse_test.py, which toggled k5 everywhere in time at once and just
produced a spatially-flat oscillator (crystal destroyed). Here the pump
is LOCAL IN SPACE and ALWAYS ON; it's the traveling structure's own
passage through that zone that matters, not a global clock.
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

# Seed ONE localized bump (a traveling soliton candidate) rather than
# letting the whole ring go unstable at once -- we want a single
# recirculating object, not a global burst.
SEED_X0 = 500.0
SEED_HALF = 15.0
bump = 0.6 * np.exp(-((x - SEED_X0) / SEED_HALF) ** 2)
m.pX += bump
rng = np.random.default_rng(3)
m.pX += 1e-5 * rng.standard_normal(N)
m.pG += 1e-5 * rng.standard_normal(N)
m.pY += 1e-5 * rng.standard_normal(N)

# Feed zone: a narrow band in space, fixed at x=0 (periodic wrap), where
# we locally lower k5 (less damping -> net local amplification) ONLY
# while something is physically there. Implemented as a static spatial
# mask on k5 instead of a global time toggle.
FEED_X0 = 0.0
FEED_HALF = 20.0
dx_arr = np.minimum(np.abs(x - FEED_X0), L - np.abs(x - FEED_X0))
feed_mask = dx_arr < FEED_HALF  # boolean, True inside the feed zone

K5_BASE = 0.9
K5_FEED = 0.0   # inside the feed zone, damping is removed -> local net gain
k5_field = np.full(N, K5_BASE)
k5_field[feed_mask] = K5_FEED

CHECK = 0.5
t = 0.0
history = []  # (t, mean_pX, max_pX, min_pX, argmax_x, passes_through_feed)
t0 = time.time()
n_feed_crossings = 0
was_in_feed_last = False

while t < 400.0:
    # per-substep spatially-varying k5: patch the ROS2 reaction step by
    # setting m.k5 as an array if the integrator supports it, else loop
    # finer manually. Try array assignment first.
    m.k5 = k5_field
    m.run(CHECK)
    t += CHECK

    mean_pX = float(m.pX.mean())
    maxv, minv = float(m.pX.max()), float(m.pX.min())
    argmax_x = float(x[np.argmax(m.pX)])

    in_feed_now = feed_mask[np.argmax(m.pX)]
    if in_feed_now and not was_in_feed_last:
        n_feed_crossings += 1
    was_in_feed_last = in_feed_now

    history.append((t, mean_pX, maxv, minv, argmax_x, n_feed_crossings))
    print(f"t={t:6.1f}  <pX>={mean_pX: 9.5f}  max={maxv:9.3f}  argmax_x={argmax_x:7.1f}  crossings={n_feed_crossings}")

    if not np.isfinite(m.pX).all() or np.abs(m.pX).max() > 1e5:
        print("  diverged / blew up"); break

print(f"wall time: {time.time()-t0:.1f}s")
with open('/home/claude/loop_feed_history.json', 'w') as f:
    json.dump(history, f)
