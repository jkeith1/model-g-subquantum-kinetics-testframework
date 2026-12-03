#!/usr/bin/env python3
"""Same continuation-based drift check as drift_DY_continuation.py, but
stepping D_Y UP from the baseline 50 instead of down."""
import numpy as np, sys, time
sys.path.insert(0, '/home/claude')
from drift_DY_continuation import step_DY, tpl

if __name__ == '__main__':
    pG, pX, pY = tpl['pG'].copy(), tpl['pX'].copy(), tpl['pY'].copy()
    DY_sequence = [55, 60, 65, 70, 80, 90, 100, 120, 140]
    for i, D_Y in enumerate(DY_sequence):
        t0 = time.time()
        pG2, pX2, pY2, amp, result = step_DY(D_Y, pG, pX, pY, seed=100 + i)
        if pG2 is None:
            print(f"D_Y={D_Y:5.1f}  {result}  wall={time.time()-t0:.0f}s", flush=True)
            break
        if isinstance(result, str):
            print(f"D_Y={D_Y:5.1f}  amp={amp:+.4f}  {result}  wall={time.time()-t0:.0f}s", flush=True)
            break
        v = result
        print(f"D_Y={D_Y:5.1f}  amp={amp:+.4f}  fitted drift v={v:+.6f}  wall={time.time()-t0:.0f}s", flush=True)
        pG, pX, pY = pG2, pX2, pY2
