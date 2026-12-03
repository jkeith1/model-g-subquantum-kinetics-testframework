#!/usr/bin/env python3
"""
EXISTENCE WINDOW, done properly.

Design fixed against the TEST_7 failures:
  - seed flat-top half-width 60, ABOVE the critical nucleus (~55-60, TEST_1)
  - L = 512, 8.5x the nucleus, so the box is not the constraint
  - judged by PLATEAU or machine zero, never by amplitude at a fixed time
  - max t = 2000, early exit when the verdict is unambiguous

Grid: k_2r in {0, 0.1, 1.0} x frac in {0.70, 0.80, 0.88, 0.94} = 12 runs.

Checkpointed: each completed run is appended to WINDOW_RESULTS.json and skipped
on restart. Donors are cached to disk so they are computed once per k_2r.
Run repeatedly until it reports DONE.
"""
import numpy as np, json, sys, time, os
from pathlib import Path
sys.path.insert(0, '/home/claude')
from modelg_rosenbrock import ModelG1D as MR

STORE = Path('/mnt/user-data/outputs/WINDOW_RESULTS.json')
DONOR = Path('/home/claude/donors')
DONOR.mkdir(exist_ok=True)

L, N, DT = 512.0, 2048, 0.01
SEED_HALFWIDTH = 60.0
K2R = [0.0, 0.1, 1.0]
FRACS = [0.70, 0.80, 0.88, 0.94]
TMAX = 2000.0
CHECK = 100.0


def base_for(r):
    return dict(A=0.5, k1=1.0, k_2r=r, k3=1.0, k5=1.0, D_G=1.0, D_X=1.0, D_Y=50.0)


def get_donor(r):
    """Saturated supercritical pattern, cached. Returns (B_c, seed arrays)."""
    f = DONOR / f"donor_{r:g}.npz"
    if f.exists():
        d = np.load(f)
        return float(d['bc']), d['sG'], d['sX'], d['sY']
    b = base_for(r)
    bc = MR(N=N, L=L, bc='periodic', **b).B_crit()
    ms = MR(N=N, L=L, dt=DT, bc='periodic', B=1.25 * bc, **b)
    ms.pX[:] = 1e-3 * np.random.default_rng(3).standard_normal(N)
    ms.run(300.0)
    env = np.exp(-((ms.xg - L / 2) / SEED_HALFWIDTH) ** 8)
    sG = (ms.G - ms.G.mean()) * env
    sX = (ms.X - ms.X.mean()) * env
    sY = (ms.Y - ms.Y.mean()) * env
    np.savez(f, bc=bc, sG=sG, sX=sX, sY=sY)
    return bc, sG, sX, sY


def one_run(r, frac, budget_end):
    """Returns a result dict, or None if the time budget ran out mid-run."""
    b = base_for(r)
    bc, sG, sX, sY = get_donor(r)
    m = MR(N=N, L=L, dt=DT, bc='periodic', B=frac * bc, **b)
    m.pG[:] = sG; m.pX[:] = sX; m.pY[:] = sY
    traj = []
    t = 0.0
    verdict = None
    while t < TMAX:
        if time.time() > budget_end:
            return None                      # abandon; redone from scratch later
        try:
            m.run(CHECK)
        except FloatingPointError:
            verdict = 'diverged'; break
        t += CHECK
        a = float(m.pX.max())
        traj.append((t, a))
        if a < 1e-10:
            verdict = 'DEAD'; break
        if t >= 600 and len(traj) >= 4:
            prev = traj[-4][1]
            if prev > 0 and abs(a - prev) / prev < 0.003:
                verdict = 'PLATEAU'; break
    if verdict is None:
        verdict = 'still-changing'
    npk = int(((m.pX[1:-1] > m.pX[:-2]) & (m.pX[1:-1] > m.pX[2:]) &
               (m.pX[1:-1] > 0.3)).sum()) if np.all(np.isfinite(m.pX)) else -1
    return dict(k_2r=r, frac=frac, B_c=bc, verdict=verdict, t_end=t,
                amp=traj[-1][1] if traj else None, peaks=npk,
                traj=[[float(a), float(v)] for a, v in traj])


def load():
    return json.loads(STORE.read_text()) if STORE.exists() else []


def main(budget=250.0):
    done = load()
    have = {(round(d['k_2r'], 6), round(d['frac'], 6)) for d in done}
    todo = [(r, f) for r in K2R for f in FRACS if (round(r, 6), round(f, 6)) not in have]
    print(f"{len(done)}/{len(K2R)*len(FRACS)} complete; {len(todo)} remaining")
    sys.stdout.flush()
    end = time.time() + budget
    for (r, f) in todo:
        if time.time() > end - 20:
            break
        res = one_run(r, f, end)
        if res is None:
            print(f"  k_2r={r:<5g} frac={f:<5g}  (budget exhausted mid-run, will redo)")
            break
        done.append(res)
        STORE.write_text(json.dumps(done, indent=1))
        print(f"  k_2r={r:<5g} frac={f:<5g}  {res['verdict']:>14}  "
              f"amp={res['amp']:.4e}  t={res['t_end']:.0f}  peaks={res['peaks']}")
        sys.stdout.flush()
    done = load()
    if len(done) == len(K2R) * len(FRACS):
        print("\nDONE — full table:\n")
        print(f"{'k_2r':>6} | " + "".join(f"{f:>16}" for f in FRACS))
        print("-" * (8 + 16 * len(FRACS)))
        for r in K2R:
            row = f"{r:6.2f} | "
            for f in FRACS:
                d = next(x for x in done if abs(x['k_2r']-r) < 1e-9 and abs(x['frac']-f) < 1e-9)
                row += f"{d['verdict']+' '+format(d['amp'],'.3f'):>16}" if d['verdict'] == 'PLATEAU' \
                       else f"{d['verdict']:>16}"
            print(row)
    else:
        print(f"\nnot finished ({len(done)}/{len(K2R)*len(FRACS)}) — run again")


if __name__ == '__main__':
    main(float(sys.argv[1]) if len(sys.argv) > 1 else 250.0)
