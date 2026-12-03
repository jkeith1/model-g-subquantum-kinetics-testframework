#!/usr/bin/env python3
"""TEST_36: what does 'feed it to make it solid' actually mean for a
lattice that's already self-stable (TEST_34)? Not more energy -- it
doesn't need any. The real test of 'solid' is structural integrity:
does the lattice self-heal from damage, and does feeding help?

Phase 1: rebuild TEST_33/34's locked 328-site lattice (deterministic,
same seed) up to t=200, save the field.
Phase 2 (two branches from the same damaged starting point):
  A) damage a chunk of the lattice (wipe ~10 sites' worth of span to
     flat background), then let it run with advection but NO feed
     -- does Model G's own reaction-diffusion regrow the gap on its
     own, or does the hole just persist/widen?
  B) same damage, same advection, PLUS the same single feed-gate kick
     mechanism from TEST_31/33 -- does feeding help it recover faster
     or more completely than the unfed case?
"""
import numpy as np, sys, time, json
sys.path.insert(0, '/home/claude')
from modelg_rosenbrock import ModelG1D as MR

N, L = 4000, 1000.0
FRAC = 1.05
B_CRIT = 30.044

def make_model():
    m = MR(A=14.0, B=FRAC * B_CRIT, k1=1.0, k_2r=0.1, k3=1.0, k5=0.9,
           D_G=1.0, D_X=1.0, D_Y=12.0, N=N, L=L, dt=0.002, bc='periodic')
    return m

x = np.linspace(0, L, N, endpoint=False)
dx = L / N
k = 2 * np.pi * np.fft.fftfreq(N, d=dx)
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

print("=== Phase 1: rebuild the locked lattice ===", flush=True)
m = make_model()
BUMP1_X0, BUMP2_X0 = 480.0, 540.0
SEED_HALF = 15.0
bump1 = 0.6 * np.exp(-((x - BUMP1_X0) / SEED_HALF) ** 2)
bump2 = 0.6 * np.exp(-((x - BUMP2_X0) / SEED_HALF) ** 2)
m.pX += bump1 + bump2
rng = np.random.default_rng(3)
m.pX += 1e-5 * rng.standard_normal(N)
m.pG += 1e-5 * rng.standard_normal(N)
m.pY += 1e-5 * rng.standard_normal(N)

t = 0.0
t0 = time.time()
while t < 200.0:
    m.run(CHECK)
    m.pX = advect(m.pX); m.pG = advect(m.pG); m.pY = advect(m.pY)
    t += CHECK
npeaks = count_local_peaks(m.pX)
print(f"locked lattice at t={t}: npeaks={npeaks}, wall={time.time()-t0:.0f}s", flush=True)

# save the damaged-starting-point field for both branches
pG0, pX0, pY0 = m.pG.copy(), m.pX.copy(), m.pY.copy()

# inflict damage: wipe a 30-unit span (~10 sites) to flat background
DAMAGE_X0 = 500.0
DAMAGE_HALF = 15.0
damage_mask = np.abs(((x - DAMAGE_X0 + L/2) % L) - L/2) < DAMAGE_HALF
pG0[damage_mask] = 0.0
pX0[damage_mask] = 0.0
pY0[damage_mask] = 0.0
print(f"damaged {damage_mask.sum()} grid points ({damage_mask.sum()*dx:.1f} units)", flush=True)

def run_branch(name, with_feed, T_EXTRA=300.0):
    print(f"=== Phase 2: branch '{name}' (feed={with_feed}) ===", flush=True)
    mb = make_model()
    mb.pG[:] = pG0; mb.pX[:] = pX0; mb.pY[:] = pY0

    FEED_X0 = 0.0
    FEED_HALF = 20.0
    GATE_HALF = 8.0
    dist_to_feed = np.minimum(np.abs(x - FEED_X0), L - np.abs(x - FEED_X0))
    feed_profile = np.exp(-(dist_to_feed / FEED_HALF) ** 2)
    gate_mask = dist_to_feed < GATE_HALF
    KICK_AMPLITUDE = 0.5
    REFRACTORY = 3.0
    last_kick_t = -1e9
    n_kicks = 0

    t = 0.0
    t0 = time.time()
    history = []
    while t < T_EXTRA:
        mb.run(CHECK)
        mb.pX = advect(mb.pX); mb.pG = advect(mb.pG); mb.pY = advect(mb.pY)
        t += CHECK

        if with_feed:
            peak_idx = int(np.argmax(mb.pX))
            peak_val = float(mb.pX[peak_idx])
            in_gate = bool(gate_mask[peak_idx])
            if in_gate and peak_val > 0.3 and (t - last_kick_t) > REFRACTORY:
                mb.pX = mb.pX + KICK_AMPLITUDE * feed_profile
                n_kicks += 1
                last_kick_t = t

        npeaks = count_local_peaks(mb.pX)
        # gap size: how many contiguous grid points are still near-flat
        flat_mask = np.abs(mb.pX) < 0.1
        gap_frac = float(flat_mask.mean())
        history.append((t, npeaks, gap_frac, n_kicks))
        if t % 30 < CHECK:
            print(f"  [{name}] t={t:6.1f}  npeaks={npeaks}  gap_frac={gap_frac:.4f}  kicks={n_kicks}", flush=True)

    print(f"  [{name}] done, wall={time.time()-t0:.0f}s", flush=True)
    with open(f'/home/claude/lattice_damage_{name}.json', 'w') as f:
        json.dump(history, f)

run_branch('unfed', with_feed=False)
run_branch('fed', with_feed=True)
print("ALL DONE")
