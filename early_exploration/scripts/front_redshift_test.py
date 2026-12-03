#!/usr/bin/env python3
"""TEST_25 -- does a genuinely MOVING disturbance in Model G lose energy
(amplitude) or slow down as it propagates, the way LaViolette's "tired
light" / intrinsic-redshift proposal requires for photons traveling
through the subquantum medium over long distances?

This project already found (TEST_9/19) that the bound, particle-like
solitons do NOT move at all -- four independent searches came up empty.
So they cannot be the thing that "propagates and redshifts". The only
genuinely moving disturbance found anywhere in this whole project is a
FRONT: an invading boundary between the patterned and flat states, just
outside the pinning band (frac >= 0.88 in the established corner),
moving at a real, finite, nonzero velocity (TEST_9: 4.7e-3 to 5.3e-3
in frac 0.88-0.94, growing smoothly with distance from the pinning
threshold).

This is the most literal thing in Model G that could stand in for "a
disturbance that travels through the medium" -- so this test asks the
honest question of a traveling front instead: does ITS velocity or
amplitude change as a function of how far/long it has traveled?
Constant velocity + constant amplitude = no energy-loss-with-distance
mechanism is present here. A measurable decline in either, systematically
with distance (not just numerical drift), would be the first real
candidate for something like the claimed mechanism.

Honesty note on scope: this tests whether the SPECIFIC traveling object
Model G actually produces (an invasion front) shows any redshift-like
attenuation. It does not and cannot speak to LaViolette's own stated
mechanism in his own words, since that text isn't in hand here -- this
is testing the equations' own behavior against the most natural reading
of what "a thing that propagates" would have to be in this system.
"""
import numpy as np, sys, time, json
sys.path.insert(0, '/home/claude')
from modelg_rosenbrock import ModelG1D as MR

tpl = np.load('/home/claude/single_pos_isolated.npz')
bc_B, k2r = float(tpl['bc']), float(tpl['k_2r'])

L, N, dx = 6000.0, 12000, 0.5
T_TOTAL = float(sys.argv[1]) if len(sys.argv) > 1 else 1300.0
FRAC = float(sys.argv[2]) if len(sys.argv) > 2 else 1.1
CHECK = 20.0
SEED_HALF = 60

def leading_edge(pX, thresh=1.0):
    """Rightward leading edge: first index (scanning from the right half
    outward) where pX crosses above `thresh`, i.e. the front's position."""
    n = len(pX)
    mid = n // 2
    right = pX[mid:]
    above = np.where(right > thresh)[0]
    if len(above) == 0:
        return None, None
    edge_i = mid + above[-1]
    # local peak amplitude near the edge (max of a small window behind it)
    lo = max(mid, edge_i - 40)
    amp = float(pX[lo:edge_i+1].max())
    return edge_i * dx, amp

def run():
    m = MR(A=0.5, k1=1.0, k_2r=k2r, k3=1.0, k5=1.0, D_G=1.0, D_X=1.0, D_Y=50.0,
           N=N, L=L, dt=0.01, bc='periodic', B=FRAC * bc_B)
    # flat-top seed, well above the critical nucleus, centered
    x = np.arange(N) * dx
    c = L / 2
    m.pX[:] = m.X0 + 2.0 * (np.abs(x - c) < SEED_HALF)
    m.pG[:] = m.G0
    m.pY[:] = m.Y0 + 0.5 * (np.abs(x - c) < SEED_HALF)
    # NOTE: deliberately NOT adding ambient noise to the whole domain here.
    # At this comfortably-supercritical frac, the flat background itself is
    # linearly unstable, so global noise eventually grows into a SEPARATE,
    # spontaneous peak elsewhere in the domain (confirmed by a first attempt
    # that showed the tracked "front" position suddenly jump across most of
    # the box -- that was this second, unrelated peak being picked up, not
    # the real front accelerating). The seeded bump alone is what drives the
    # front; no added noise is needed for it to invade.

    t = 0.0
    hist = []
    pos0, amp0 = leading_edge(m.pX)
    hist.append((0.0, pos0, amp0))
    t0 = time.time()
    while t < T_TOTAL:
        m.run(CHECK)
        t += CHECK
        pos, amp = leading_edge(m.pX)
        hist.append((t, pos, amp))
        if pos is not None and (pos - c) > (L / 2 - SEED_HALF - 50):
            print(f"  stopping early at t={t:.0f}: front nearing domain edge/wrap")
            break
        if not np.isfinite(m.pX).all():
            print("  blew up"); break
    print(f"  wall time: {time.time()-t0:.1f}s, final t={t:.0f}")
    return hist

if __name__ == '__main__':
    print(f"frac={FRAC}, B={FRAC*bc_B:.4f}, T_TOTAL={T_TOTAL}, L={L}, N={N}")
    hist = run()
    with open('/home/claude/front_redshift_hist.json', 'w') as f:
        json.dump(hist, f)

    ts = np.array([h[0] for h in hist])
    xs = np.array([h[1] if h[1] is not None else np.nan for h in hist])
    amps = np.array([h[2] if h[2] is not None else np.nan for h in hist])
    good = np.isfinite(xs)
    ts, xs, amps = ts[good], xs[good], amps[good]

    print(f"\n{'t':>8} {'pos':>10} {'amp':>8}")
    for i in range(0, len(ts), max(1, len(ts)//20)):
        print(f"{ts[i]:8.0f} {xs[i]:10.3f} {amps[i]:8.4f}")

    n = len(ts)
    if n >= 8:
        q = n // 4
        def vfit(i0, i1):
            A = np.polyfit(ts[i0:i1], xs[i0:i1], 1)
            return A[0]
        v_first = vfit(0, 2*q) if 2*q > 1 else float('nan')
        v_last = vfit(n-2*q, n) if 2*q > 1 else float('nan')
        a_first = float(np.mean(amps[0:q])) if q > 0 else float('nan')
        a_last = float(np.mean(amps[-q:])) if q > 0 else float('nan')
        dist_first = xs[2*q-1] - xs[0]
        dist_last = xs[-1] - xs[n-2*q]
        print(f"\nvelocity, first half of run: {v_first:.6e}  (over distance {dist_first:.1f})")
        print(f"velocity, second half of run: {v_last:.6e}  (over distance {dist_last:.1f})")
        print(f"amplitude, first quarter mean: {a_first:.6f}")
        print(f"amplitude, last quarter mean:  {a_last:.6f}")
        print(f"velocity ratio (last/first): {v_last/v_first:.6f}")
        print(f"amplitude ratio (last/first): {a_last/a_first:.6f}")
