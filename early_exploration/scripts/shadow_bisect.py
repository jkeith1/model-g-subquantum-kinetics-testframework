#!/usr/bin/env python3
"""Locate the D_G threshold between 10 (soliton survives) and 50 (decays)."""
import numpy as np, sys, time
sys.path.insert(0, '/home/claude')
from shadow_test import run_full

for D_G in (15, 20, 25, 30, 35, 40):
    t0 = time.time()
    c = run_full(D_G)
    print(f"D_G={D_G:5.1f}  core X = {c:+.4f}  wall={time.time()-t0:.0f}s", flush=True)
