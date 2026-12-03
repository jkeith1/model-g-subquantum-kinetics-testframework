#!/usr/bin/env python3
"""Extracts the real simulated radial soliton profile (pX, from the
established A=0.5 corner's single-soliton template) for use in the 3D
field-rendering view (TEST_24). Not a new simulation -- just a lookup-
table extraction + honesty check on where the measured data actually
ends (the template's isolation envelope forces it to exactly zero past
a certain radius, which is an artifact of how the template was built
for a periodic domain, not a physical feature of the real tail).
"""
import numpy as np

d = np.load('/home/claude/single_pos_isolated.npz')
pX = d['pX']
dx = float(d['dx'])
i0 = int(pX.argmax())
core_val = float(pX[i0])

n = 200
vals = pX[i0:i0 + n]
sampled = vals[::2]          # dx_eff = 2*dx = 0.5
dr = 2 * dx

# find where the envelope forces it to a hard zero (the artifact)
zero_start = None
for i, v in enumerate(sampled):
    if abs(v) < 1e-9:
        zero_start = i
        break

print(f"core value: {core_val:.4f}")
print(f"dr (sample spacing): {dr}")
print(f"forced-to-zero (envelope artifact) starting at index {zero_start}, "
      f"r={zero_start*dr if zero_start is not None else 'n/a'}")
print(f"-> treating indices [0, {zero_start-1}] (r=0 to r={(zero_start-1)*dr}) "
      f"as REAL measured data; everything from there on is the template's "
      f"isolation-envelope artifact, not physical.")

measured = sampled[:zero_start]
print(f"\n{len(measured)} measured points:")
print('[' + ','.join(f'{v:.4f}' for v in measured) + ']')

np.savetxt('/home/claude/profile_measured.csv', measured, delimiter=',')
