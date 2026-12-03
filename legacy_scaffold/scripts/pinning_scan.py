#!/usr/bin/env python3
"""
LOCATE THE PINNING BAND.

TEST_8 showed every surviving structure is a slowly EXPANDING front, not a
stationary soliton. Genuinely pinned localized states live where the front
velocity is exactly zero.

Observable: the structure's span (first to last point above threshold), and its
late-time rate of change. Amplitude is the wrong observable here -- it plateaus
while the structure keeps widening.

  d(span)/dt > 0  -> pattern invades
  d(span)/dt ~ 0  -> PINNED, a genuine stationary localized state
  d(span)/dt < 0  -> pattern retreats, structure shrinking toward collapse

Same validated setup as TEST_8: seed above the critical nucleus, L >> nucleus,
judged on late-time behaviour rather than a fixed-time snapshot.

Checkpointed and resumable; run repeatedly until DONE.
"""
import numpy as np, json, sys, time
from pathlib import Path
sys.path.insert(0, '/home/claude')
from modelg_rosenbrock import ModelG1D as MR

STORE = Path('/mnt/user-data/outputs/PINNING_SCAN.json')
DONOR = Path('/home/claude/donors'); DONOR.mkdir(exist_ok=True)

L, N, DT = 512.0, 2048, 0.01
SEED_HW = 60.0
K2R = 0.1
FRACS = [0.82, 0.84, 0.86, 0.88, 0.90, 0.92, 0.94]
TMAX = 1500.0
CHECK = 50.0
THR = 0.3


def base():
    return dict(A=0.5, k1=1.0, k_2r=K2R, k3=1.0, k5=1.0,
                D_G=1.0, D_X=1.0, D_Y=50.0)


def donor():
    f = DONOR / f"pin_donor_{K2R:g}.npz"
    if f.exists():
        d = np.load(f)
        return float(d['bc']), d['sG'], d['sX'], d['sY']
    b = base()
    bc = MR(N=N, L=L, bc='periodic', **b).B_crit()
    ms = MR(N=N, L=L, dt=DT, bc='periodic', B=1.25 * bc, **b)
    ms.pX[:] = 1e-3 * np.random.default_rng(3).standard_normal(N)
    ms.run(300.0)
    env = np.exp(-((ms.xg - L / 2) / SEED_HW) ** 8)
    sG = (ms.G - ms.G.mean()) * env
    sX = (ms.X - ms.X.mean()) * env
    sY = (ms.Y - ms.Y.mean()) * env
    np.savez(f, bc=bc, sG=sG, sX=sX, sY=sY)
    return bc, sG, sX, sY


def span(m):
    idx = np.where(m.pX > THR)[0]
    return 0.0 if len(idx) == 0 else float(idx.max() - idx.min()) * m.dx


def run_one(frac, end):
    b = base()
    bc, sG, sX, sY = donor()
    m = MR(N=N, L=L, dt=DT, bc='periodic', B=frac * bc, **b)
    m.pG[:] = sG; m.pX[:] = sX; m.pY[:] = sY
    traj = []
    t = 0.0
    while t < TMAX:
        if time.time() > end:
            return None
        try:
            m.run(CHECK)
        except FloatingPointError:
            return dict(frac=frac, B_c=bc, status='diverged', traj=traj)
        t += CHECK
        s = span(m); a = float(m.pX.max())
        traj.append((t, s, a))
        if a < 1e-10:
            return dict(frac=frac, B_c=bc, status='DEAD', v=None,
                        span=0.0, amp=a, peaks=0,
                        traj=[[float(x) for x in r] for r in traj])
    tt = np.array([r[0] for r in traj]); ss = np.array([r[1] for r in traj])
    late = tt >= 0.55 * TMAX
    v = float(np.polyfit(tt[late], ss[late], 1)[0]) / 2.0     # per-front velocity
    npk = int(((m.pX[1:-1] > m.pX[:-2]) & (m.pX[1:-1] > m.pX[2:]) &
               (m.pX[1:-1] > THR)).sum())
    return dict(frac=frac, B_c=bc, status='alive', v=v, span=float(ss[-1]),
                amp=float(m.pX.max()), peaks=npk,
                traj=[[float(x) for x in r] for r in traj])


def main(budget=250.0):
    done = json.loads(STORE.read_text()) if STORE.exists() else []
    have = {round(d['frac'], 6) for d in done}
    todo = [f for f in FRACS if round(f, 6) not in have]
    print(f"{len(done)}/{len(FRACS)} complete; {len(todo)} remaining")
    sys.stdout.flush()
    end = time.time() + budget
    for f in todo:
        if time.time() > end - 20:
            break
        r = run_one(f, end)
        if r is None:
            print(f"  frac={f}  (budget exhausted mid-run, will redo)")
            break
        done.append(r)
        STORE.write_text(json.dumps(done, indent=1))
        if r['status'] == 'alive':
            print(f"  frac={f:<5g} v={r['v']:+9.3e}  span={r['span']:7.1f}  "
                  f"amp={r['amp']:.4f}  peaks={r['peaks']}")
        else:
            print(f"  frac={f:<5g} {r['status']}")
        sys.stdout.flush()
    done = json.loads(STORE.read_text())
    if len(done) == len(FRACS):
        print("\nDONE\n")
        print(f"{'frac':>6} | {'front v':>11} | {'span':>8} | {'amp':>8} | {'peaks':>6} | state")
        print("-" * 68)
        prev = None
        for f in FRACS:
            d = next(x for x in done if abs(x['frac'] - f) < 1e-9)
            if d['status'] != 'alive':
                print(f"{f:6.2f} | {'-':>11} | {'-':>8} | {'-':>8} | {'-':>6} | {d['status']}")
                continue
            v = d['v']
            st = "PINNED" if abs(v) < 2e-4 else ("invades" if v > 0 else "retreats")
            print(f"{f:6.2f} | {v:+11.3e} | {d['span']:8.1f} | {d['amp']:8.4f} | "
                  f"{d['peaks']:6d} | {st}")
            if prev is not None and prev[1] * v < 0:
                print(f"       -> front velocity changes sign between "
                      f"frac={prev[0]} and {f}: PINNING BAND")
            prev = (f, v)
    else:
        print(f"\nnot finished ({len(done)}/{len(FRACS)}) — run again")


if __name__ == '__main__':
    main(float(sys.argv[1]) if len(sys.argv) > 1 else 250.0)
