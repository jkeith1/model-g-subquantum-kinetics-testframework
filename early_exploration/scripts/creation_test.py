#!/usr/bin/env python3
"""TEST_26 -- can Model G support "continuous creation": new particle-like
structures appearing, one at a time, out of an otherwise quiescent,
already-formed background, the way LaViolette's steady-state cosmology
needs (as an alternative to a one-time Big Bang)?

This project already has two load-bearing facts, from well before this
test, that bear directly on this:
  (a) in the established (subcritical) corner, nucleating a new soliton
      needs a seed ABOVE a measured critical-nucleus size (~55-60 units
      wide) -- a real activation barrier. Noise at any realistic ambient
      scale is nowhere near that size.
  (b) in the paper corner (A=14), existence is supercritical: BELOW
      B_crit=30.04 everything decays to flat, ABOVE it a pattern grows
      from the flat state directly (TEST_21, 1D).

This runs the two genuinely new checks those facts imply:
  1. SUBCRITICAL corner, long run, tiny ambient noise only, no seed: does
     a new soliton EVER spontaneously nucleate? (Tests whether the known
     barrier is really insurmountable by noise, not just assumed to be.)
  2. SUPERCRITICAL corner, 2D, long run, tiny ambient noise only, no
     seed: when the flat state is unstable, does the field fill with
     particles via a ONE-TIME, roughly-simultaneous phase transition (the
     whole domain patterns together, driven by the fastest-growing
     Fourier mode), or via an ONGOING trickle of new, separately-timed
     nucleation events? Continuous-creation cosmology needs the second;
     a linear Turing instability structurally produces the first.
"""
import numpy as np, sys, time, json
sys.path.insert(0, '/home/claude')
from modelg_rosenbrock import ModelG1D as MR
from modelg_2d import ModelG2D as MR2


def count_peaks_1d(pX, thresh=0.5, min_gap=20):
    above = pX > thresh
    idx = np.where(above)[0]
    if len(idx) == 0:
        return 0
    groups = 1
    for i in range(1, len(idx)):
        if idx[i] - idx[i-1] > min_gap:
            groups += 1
    return groups


def test1_subcritical_no_spontaneous_nucleation():
    print("=== Test 1: subcritical corner, long run, noise only, no seed ===")
    tpl = np.load('/home/claude/single_pos_isolated.npz')
    bc_B, k2r = float(tpl['bc']), float(tpl['k_2r'])
    FRAC = 0.85
    L, N, dx = 2000.0, 8000, 0.25
    m = MR(A=0.5, k1=1.0, k_2r=k2r, k3=1.0, k5=1.0, D_G=1.0, D_X=1.0, D_Y=50.0,
           N=N, L=L, dt=0.01, bc='periodic', B=FRAC * bc_B)
    rng = np.random.default_rng(1)
    # "ambient" noise: small, matches the scale used everywhere else in
    # this project to perturb an already-settled soliton (1e-4), not an
    # artificially large or spatially-extended seed.
    m.pX += 1e-4 * rng.standard_normal(N)
    m.pG += 1e-4 * rng.standard_normal(N)
    m.pY += 1e-4 * rng.standard_normal(N)

    T_TOTAL = 4000.0
    CHECK = 200.0
    t = 0.0
    log = []
    t0 = time.time()
    while t < T_TOTAL:
        m.run(CHECK)
        t += CHECK
        npeaks = count_peaks_1d(m.pX)
        maxv = float(m.pX.max())
        log.append((t, npeaks, maxv))
        print(f"  t={t:7.0f}  peaks={npeaks}  max(pX)={maxv:.6e}")
    print(f"  wall time: {time.time()-t0:.1f}s")
    return log


def test2_supercritical_global_vs_trickle(T_TOTAL=60.0):
    print("\n=== Test 2: supercritical corner (2D), noise only, no seed ===")
    FRAC = 1.05
    B_CRIT = 30.044
    N, L = 160, 60.0
    m = MR2(A=14.0, B=FRAC * B_CRIT, k1=1.0, k_2r=0.1, k3=1.0, k5=0.9,
            D_G=1.0, D_X=1.0, D_Y=12.0, N=N, L=L, dt=0.002)
    rng = np.random.default_rng(2)
    m.pX += 1e-4 * rng.standard_normal((N, N))
    m.pG += 1e-4 * rng.standard_normal((N, N))
    m.pY += 1e-4 * rng.standard_normal((N, N))

    CHECK = 1.0
    t = 0.0
    log = []
    t0 = time.time()

    def count_components_2d(field, thresh):
        mask = field > thresh
        visited = np.zeros_like(mask, dtype=bool)
        ny, nx = mask.shape
        count = 0
        for j in range(ny):
            for i in range(nx):
                if mask[j, i] and not visited[j, i]:
                    count += 1
                    stack = [(j, i)]
                    visited[j, i] = True
                    while stack:
                        cy, cx = stack.pop()
                        for dy, dx_ in ((1,0),(-1,0),(0,1),(0,-1)):
                            ny_, nx_ = (cy+dy) % ny, (cx+dx_) % nx
                            if mask[ny_, nx_] and not visited[ny_, nx_]:
                                visited[ny_, nx_] = True
                                stack.append((ny_, nx_))
        return count

    while t < T_TOTAL:
        m.run(CHECK)
        t += CHECK
        maxv = float(m.pX.max())
        ncomp = count_components_2d(m.pX, thresh=max(1.0, maxv*0.3)) if maxv > 0.5 else 0
        log.append((t, ncomp, maxv))
        print(f"  t={t:6.1f}  components={ncomp:4d}  max(pX)={maxv:.4f}")
    print(f"  wall time: {time.time()-t0:.1f}s")
    return log


if __name__ == '__main__':
    which = sys.argv[1] if len(sys.argv) > 1 else 'both'
    results = {}
    if which in ('1', 'both'):
        results['subcritical'] = test1_subcritical_no_spontaneous_nucleation()
    if which in ('2', 'both'):
        T2 = float(sys.argv[2]) if len(sys.argv) > 2 else 60.0
        results['supercritical'] = test2_supercritical_global_vs_trickle(T2)
    with open('/home/claude/creation_test_results.json', 'w') as f:
        json.dump(results, f)
