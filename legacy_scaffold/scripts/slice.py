#!/usr/bin/env python3
"""
FOCUSED SLICE: k_2r x D_Y, at A=0.5, k1=k3=k5=1, D_G=D_X=1.

Two questions:
  1. How far does the soliton-supporting (subcritical) region extend?
  2. Does LaViolette's claim about k_2r survive? He identifies LARGE k_2r as the
     feedback enabling localized structures. The known hit sits at k_2r = 0.1,
     the smallest value previously tried, so this pushes k_2r well below 0.01
     including exactly zero.

Note on k_2r = 0: the X -> G reverse reaction vanishes, so J[G,X] = 0, but the
forward G -> X coupling J[X,G] = k2 = 1 remains. G is still upstream and still
drives X; only the feedback from X back into G is removed. This is a legitimate
limit, not a degenerate one, and is exactly the case LaViolette says should NOT
support solitons.

Each point is classified before the expensive part:
  no_instability  - uniform state stable for all B
  Hopf            - fastest-growing mode is at k = 0 (no spatial structure)
  then quench-tested for subcriticality.
"""

import numpy as np, json, sys, time, itertools
from pathlib import Path

np.seterr(all='ignore')
exec(open('/home/claude/scan.py').read().split("def probe(")[0])

STORE = Path('/mnt/user-data/outputs/SLICE_RESULTS.json')

FIXED = dict(A=0.5, k1=1.0, k3=1.0, k5=1.0, D_G=1.0, D_X=1.0)
K2R = [0.0, 0.001, 0.003, 0.01, 0.03, 0.1, 0.3, 1.0, 3.0]
DY  = [10.0, 20.0, 35.0, 50.0, 80.0, 120.0]


def classify_and_probe(k_2r, D_Y, N=128, L=64.0, dt=0.01,
                       sat=300.0, hold=400.0, quench=0.93, _retry=0):
    p = dict(FIXED, k_2r=k_2r, D_Y=D_Y)
    m0 = ModelG1D(N=N, L=L, dt=dt, **p)
    bc = m0.B_crit()
    if bc is None:
        return dict(p, B_c=None, k_star=None, a_sat=None, a_q=None,
                    status="no_instability")
    m0.B = 1.25 * bc
    lam, ks = m0.lam_max()
    if ks < 1e-6:
        return dict(p, B_c=bc, k_star=ks, a_sat=None, a_q=None, status="Hopf")

    # make sure the box holds several wavelengths of the unstable mode
    wl = 2 * np.pi / ks
    Luse = max(L, 8 * wl)
    Nuse = int(2 ** np.ceil(np.log2(max(N, Luse / (wl / 16)))))
    Nuse = min(Nuse, 2048)

    m = ModelG1D(N=Nuse, L=Luse, dt=dt, B=1.25 * bc, **p)
    rng = np.random.default_rng(3)
    m.X = m.X + 1e-3 * rng.standard_normal(Nuse)
    try:
        m.run(sat)
    except FloatingPointError:
        if _retry < 3:
            return classify_and_probe(k_2r, D_Y, N, L, dt / 4, sat, hold,
                                      quench, _retry + 1)
        return dict(p, B_c=bc, k_star=ks, a_sat=None, a_q=None,
                    status="diverged", dt_used=dt)
    a_sat = m.amp()
    if a_sat < 1e-3:
        return dict(p, B_c=bc, k_star=ks, a_sat=a_sat, a_q=0.0,
                    status="no_pattern", L=Luse, N=Nuse)
    m.B = quench * bc
    try:
        m.run(hold)
    except FloatingPointError:
        if _retry < 3:
            return classify_and_probe(k_2r, D_Y, N, L, dt / 4, sat, hold,
                                      quench, _retry + 1)
        return dict(p, B_c=bc, k_star=ks, a_sat=a_sat, a_q=None,
                    status="diverged", dt_used=dt)
    a_q = m.amp()
    return dict(p, B_c=bc, k_star=ks, a_sat=a_sat, a_q=a_q, L=Luse, N=Nuse,
                dt_used=dt, status="SUBCRITICAL" if a_q > 1e-2 else "supercritical")


def main(budget=240.0):
    done = {}
    if STORE.exists():
        for r in json.loads(STORE.read_text()):
            done[(r["k_2r"], r["D_Y"])] = r
    todo = [(r, d) for r in K2R for d in DY if (r, d) not in done]
    print(f"slice {len(K2R)}x{len(DY)}={len(K2R)*len(DY)}; done {len(done)}; todo {len(todo)}")
    sys.stdout.flush()
    t0 = time.time()
    for (r, d) in todo:
        if time.time() - t0 > budget:
            break
        rec = classify_and_probe(r, d)
        done[(r, d)] = rec
        tag = rec["status"]
        bcs = "-" if rec['B_c'] is None else f"{rec['B_c']:.4f}"
        asat = "-" if rec['a_sat'] is None else f"{rec['a_sat']:.3f}"
        aq = "-" if rec['a_q'] is None else f"{rec['a_q']:.3e}"
        print(f"  k_2r={r:<7g} D_Y={d:<6g} {tag:14} B_c={bcs:>8} "
              f"a_sat={asat:>8} a_q={aq:>10}")
        sys.stdout.flush()
    STORE.write_text(json.dumps(list(done.values()), indent=1))
    print(f"\n  {len(done)}/{len(K2R)*len(DY)} done in this session "
          f"({time.time()-t0:.0f}s)")


if __name__ == "__main__":
    main(float(sys.argv[1]) if len(sys.argv) > 1 else 240.0)
