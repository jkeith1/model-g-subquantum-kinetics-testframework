#!/usr/bin/env python3
"""TEST_32: replace the hand-injected kick from TEST_31 with a genuine
physical mechanism. Bulk of the ring held mildly SUBCRITICAL (B below
B_crit -- TEST_26 already confirmed zero spontaneous nucleation there
over 4000 time units, so the background itself stays quiet). One
narrow patch of the ring is held genuinely SUPERCRITICAL -- a real
"richer" region, not a hand-injected kick. A soliton is seeded, the
loop advects it around the ring (same exact Fourier-shift bulk
transport as TEST_31), and whatever re-amplification happens as it
passes through the rich patch comes entirely from Model G's own
nonlinear dynamics -- no mass is ever added by hand.

Question: does it survive indefinitely (decaying a bit between
passes, regrowing a bit in the patch, settling into a lap-periodic
balance), or does it die between feedings, or run away in the patch?
"""
import numpy as np, sys, time, json
sys.path.insert(0, '/home/claude')
from modelg_rosenbrock import ModelG1D as MR

N, L = 4000, 1000.0
B_CRIT = 30.044

BULK_FRAC = 0.999    # subcritical everywhere by default (TEST_26: quiet)
PATCH_FRAC = 1.35    # genuinely supercritical only inside the patch
PATCH_HALF = 25.0    # patch half-width in grid units

x = np.linspace(0, L, N, endpoint=False)
dx = L / N
k = 2 * np.pi * np.fft.fftfreq(N, d=dx)

PATCH_X0 = 0.0
dist_to_patch = np.minimum(np.abs(x - PATCH_X0), L - np.abs(x - PATCH_X0))
# smooth (not hard-edged) transition so the reaction step doesn't see a
# discontinuity -- tanh-based blend between bulk and patch fraction
blend = 0.5 * (1 - np.tanh((dist_to_patch - PATCH_HALF) / 4.0))
frac_field = BULK_FRAC + (PATCH_FRAC - BULK_FRAC) * blend
B_field = frac_field * B_CRIT

m = MR(A=14.0, B=B_field, k1=1.0, k_2r=0.1, k3=1.0, k5=0.9,
       D_G=1.0, D_X=1.0, D_Y=12.0, N=N, L=L, dt=0.002, bc='periodic')

SEED_X0 = 985.0   # just "upstream" of the patch at x=0 (advection moves +x)
SEED_HALF = 15.0
bump = 0.6 * np.exp(-((x - SEED_X0) / SEED_HALF) ** 2)
m.pX += bump
rng = np.random.default_rng(3)
m.pX += 1e-5 * rng.standard_normal(N)
m.pG += 1e-5 * rng.standard_normal(N)
m.pY += 1e-5 * rng.standard_normal(N)

V_LOOP = 15.0
CHECK = 0.5
shift_phase_factor = np.exp(-1j * k * V_LOOP * CHECK)

def advect(field):
    return np.real(np.fft.ifft(np.fft.fft(field) * shift_phase_factor))

t = 0.0
history = []
t0 = time.time()

while t < 600.0:
    m.run(CHECK)
    m.pX = advect(m.pX)
    m.pG = advect(m.pG)
    m.pY = advect(m.pY)
    t += CHECK

    mean_pX = float(m.pX.mean())
    maxv, minv = float(m.pX.max()), float(m.pX.min())
    peak_idx = int(np.argmax(m.pX))
    argmax_x = float(x[peak_idx])

    history.append((t, mean_pX, maxv, minv, argmax_x))
    print(f"t={t:6.1f}  <pX>={mean_pX: 9.5f}  max={maxv:9.3f}  min={minv:9.3f}  argmax_x={argmax_x:7.1f}")

    if not np.isfinite(m.pX).all() or np.abs(m.pX).max() > 1e5:
        print("  diverged / blew up"); break
    if maxv < 1e-4 and t > 50:
        print("  decayed to nothing"); break

print(f"wall time: {time.time()-t0:.1f}s")
with open('/home/claude/loop_real_feed_history.json', 'w') as f:
    json.dump(history, f)
