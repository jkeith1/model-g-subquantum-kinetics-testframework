#!/usr/bin/env python3
"""Extracts sparse (x,y,z,value) point lists from the TEST_27 3D creation
snapshots, for the painted volumetric rendering. Keeps only points whose
|value| exceeds a per-frame-adaptive threshold, so empty/near-flat early
frames stay tiny and the dense burst frames stay visually legible rather
than a solid cube.
"""
import numpy as np, json, struct

d = np.load('/home/claude/creation_3d_snapshots.npz')
times = d['times']
fields = d['fields']
N = int(d['N'])
L = float(d['L'])

log = json.load(open('/home/claude/creation_3d_log.json'))
ncomp_by_t = {round(t, 1): n for t, n, _ in log}

MAX_POINTS = 6000

frames = []
for ti, t in enumerate(times):
    f = fields[ti]
    maxv, minv = float(f.max()), float(f.min())
    scale = max(abs(maxv), abs(minv), 1e-6)
    thresh = scale * 0.12
    mask = np.abs(f) > thresh
    idx = np.argwhere(mask)
    vals = f[mask]
    if len(idx) > MAX_POINTS:
        # keep the most extreme-valued points
        order = np.argsort(-np.abs(vals))[:MAX_POINTS]
        idx = idx[order]
        vals = vals[order]
    frames.append({
        't': float(t),
        'n': len(idx),
        'maxv': maxv,
        'minv': minv,
        'ncomp': ncomp_by_t.get(round(float(t), 1), 0),
        'xyz': idx.astype(np.int16).tolist(),
        'v': [round(float(v), 4) for v in vals],
    })
    print(f"t={t:5.1f}  kept {len(idx):5d} points  max={maxv:.4f}  min={minv:.4f}")

out = {'N': N, 'L': L, 'frames': frames}
with open('/home/claude/field_frames.json', 'w') as fp:
    json.dump(out, fp)

import os
print('file size MB:', os.path.getsize('/home/claude/field_frames.json') / 1e6)
