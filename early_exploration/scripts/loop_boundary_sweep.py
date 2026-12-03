#!/usr/bin/env python3
"""TEST_35: map the boundary. TEST_31's story turned out to be the
whole-domain lattice (TEST_33 revealed this), not a genuine isolated
soliton being fed -- so this builds the test that was actually meant:
take the REAL, validated, genuinely-stable soliton template from the
A=0.5/frac=0.85 corner (TEST_9's "established corner" -- stable, static,
non-nucleating, used throughout TEST_9/19/25), put it on a loop with
bulk advection, and sweep the artificial feed-kick's amplitude to see
whether "a bounded, perpetually-fed circulating structure" is a result
that holds over a RANGE of kick sizes (generic) or only worked at one
specific value by luck (coincidence).

Usage: python3 loop_boundary_sweep.py <kick_amplitude>
"""
import numpy as np, sys, time, json
sys.path.insert(0, '/home/claude')
from modelg_rosenbrock import ModelG1D as MR

KICK_AMPLITUDE = float(sys.argv[1])

d = np.load('/home/claude/template_pos.npz')
L, N = float(d['L']), int(d['N'])
FRAC = float(d['frac'])
K2R = float(d['k_2r'])
tpl_pG, tpl_pX, tpl_pY = d['pG'], d['pX'], d['pY']
bc = float(d['bc'])

m = MR(A=0.5, k1=1.0, k_2r=K2R, k3=1.0, k5=1.0,
       D_G=1.0, D_X=1.0, D_Y=50.0, N=N, L=L, dt=0.01, bc='periodic',
       B=FRAC * bc)

x = m.xg
dx = L / N
k = 2 * np.pi * np.fft.fftfreq(N, d=dx)

m.pG[:] = tpl_pG
m.pX[:] = tpl_pX
m.pY[:] = tpl_pY

peak_x0 = float(x[np.argmax(tpl_pX)])
PEAK_AMP = float(tpl_pX.max())

FEED_X0 = (peak_x0 + L / 2) % L     # put the gate on the far side of the ring
FEED_HALF = 20.0
GATE_HALF = 10.0
dist_to_feed = np.minimum(np.abs(x - FEED_X0), L - np.abs(x - FEED_X0))
feed_profile = np.exp(-(dist_to_feed / FEED_HALF) ** 2)
gate_mask = dist_to_feed < GATE_HALF

REFRACTORY = 3.0
V_LOOP = 30.0          # lap time = L / V_LOOP = 51.2 time units
CHECK = 0.5
shift_phase_factor = np.exp(-1j * k * V_LOOP * CHECK)

def advect(field):
    return np.real(np.fft.ifft(np.fft.fft(field) * shift_phase_factor))

t = 0.0
history = []
t0 = time.time()
n_kicks = 0
last_kick_t = -1e9
outcome = 'ran_to_completion'

T_TOTAL = 500.0
while t < T_TOTAL:
    m.run(CHECK)
    m.pX = advect(m.pX); m.pG = advect(m.pG); m.pY = advect(m.pY)
    t += CHECK

    peak_idx = int(np.argmax(m.pX))
    peak_val = float(m.pX[peak_idx])
    in_gate = bool(gate_mask[peak_idx])

    if in_gate and peak_val > 0.3 * PEAK_AMP and (t - last_kick_t) > REFRACTORY:
        m.pX = m.pX + KICK_AMPLITUDE * feed_profile
        n_kicks += 1
        last_kick_t = t

    maxv, minv = float(m.pX.max()), float(m.pX.min())
    mean_pX = float(m.pX.mean())
    history.append((t, mean_pX, maxv, minv, n_kicks))

    if not np.isfinite(m.pX).all() or np.abs(m.pX).max() > 1e4:
        outcome = 'diverged'
        print(f"kick={KICK_AMPLITUDE:+.3f}  t={t:6.1f}  DIVERGED  max={maxv}")
        break
    if maxv < 0.02 * PEAK_AMP and t > 100:
        outcome = 'decayed'
        print(f"kick={KICK_AMPLITUDE:+.3f}  t={t:6.1f}  DECAYED  max={maxv:.5f}")
        break

if outcome == 'ran_to_completion':
    print(f"kick={KICK_AMPLITUDE:+.3f}  t={t:6.1f}  SURVIVED to T={T_TOTAL}  max={maxv:.4f}  min={minv:.4f}  kicks={n_kicks}")

print(f"wall time: {time.time()-t0:.1f}s")
with open(f'/home/claude/boundary_sweep_{KICK_AMPLITUDE:+.3f}.json', 'w') as f:
    json.dump({'kick': KICK_AMPLITUDE, 'outcome': outcome, 'history': history}, f)
