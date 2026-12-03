#!/usr/bin/env python3
"""TEST_27 -- does TEST_26's "creation is one synchronized event, not a
trickle" finding survive in genuine 3D (not just 2D)? Also saves field
snapshots through the burst + coarsening for a 3D rendering.
"""
import numpy as np, sys, time, json
sys.path.insert(0, '/home/claude')
from modelg_3d import ModelG3D

N, L = 32, 32.0
FRAC = 1.05
B_CRIT = 30.044
T_TOTAL = float(sys.argv[1]) if len(sys.argv) > 1 else 85.0
CHECK = 1.0
SNAP_EVERY = 2.0

m = ModelG3D(A=14.0, B=FRAC * B_CRIT, k1=1.0, k_2r=0.1, k3=1.0, k5=0.9,
             D_G=1.0, D_X=1.0, D_Y=12.0, N=N, L=L, dt=0.002)
rng = np.random.default_rng(2)
m.pX += 1e-4 * rng.standard_normal((N, N, N))
m.pG += 1e-4 * rng.standard_normal((N, N, N))
m.pY += 1e-4 * rng.standard_normal((N, N, N))


def count_components_3d(field, thresh):
    mask = field > thresh
    if not mask.any():
        return 0
    visited = np.zeros_like(mask, dtype=bool)
    n = mask.shape[0]
    count = 0
    coords = np.argwhere(mask)
    coordset = set(map(tuple, coords))
    for c0 in coords:
        c0 = tuple(c0)
        if visited[c0]:
            continue
        count += 1
        stack = [c0]
        visited[c0] = True
        while stack:
            cz, cy, cx = stack.pop()
            for dz, dy, dx_ in ((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1)):
                nb = ((cz+dz) % n, (cy+dy) % n, (cx+dx_) % n)
                if mask[nb] and not visited[nb]:
                    visited[nb] = True
                    stack.append(nb)
    return count


t = 0.0
log = []
snapshots = []
t0 = time.time()
next_snap = 0.0
while t < T_TOTAL:
    m.run(CHECK)
    t += CHECK
    maxv = float(m.pX.max())
    ncomp = count_components_3d(m.pX, thresh=max(1.0, maxv * 0.3)) if maxv > 0.5 else 0
    log.append((t, ncomp, maxv))
    print(f"  t={t:6.1f}  components={ncomp:4d}  max(pX)={maxv:.4f}  wall={time.time()-t0:.0f}s", flush=True)
    if t >= next_snap:
        snapshots.append((t, m.pX.copy()))
        next_snap += SNAP_EVERY

print(f"total wall time: {time.time()-t0:.1f}s")

with open('/home/claude/creation_3d_log.json', 'w') as f:
    json.dump(log, f)

np.savez('/home/claude/creation_3d_snapshots.npz',
         times=np.array([s[0] for s in snapshots]),
         fields=np.array([s[1] for s in snapshots]),
         N=N, L=L)
print(f"saved {len(snapshots)} snapshots")
