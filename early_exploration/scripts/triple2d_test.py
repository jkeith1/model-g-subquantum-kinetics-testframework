import sys, time
import numpy as np
sys.path.insert(0, '/home/claude')
from pair2d_scan import ModelG2D, seed_gaussian, count_cores, N, L, dt, PARAMS

def run_triangle(side, T=120.0):
    m = ModelG2D(N=N, L=L, dt=dt, **PARAMS)
    cx, cy = L/2, L/2
    h = side * np.sqrt(3) / 2
    # equilateral triangle centered on domain center
    pts = [(cx, cy + 2*h/3), (cx - side/2, cy - h/3), (cx + side/2, cy - h/3)]
    pG = pX = pY = 0
    for (px, py) in pts:
        gG, gX, gY = seed_gaussian(m, px, py)
        pG = pG + gG; pX = pX + gX; pY = pY + gY
    m.pG[:] = pG; m.pX[:] = pX; m.pY[:] = pY
    m.run(T)
    ncores, locs = count_cores(m.pX, m.dx, N)
    return ncores, float(m.pX.min()), locs

if __name__ == '__main__':
    side = float(sys.argv[1])
    T = float(sys.argv[2]) if len(sys.argv) > 2 else 120.0
    t0 = time.time()
    ncores, minX, locs = run_triangle(side, T)
    print(f"triangle side={side:5.2f}  cores={ncores}  minX={minX:+.3f}  "
          f"locs={locs[:8]}  wall={time.time()-t0:.0f}s", flush=True)
