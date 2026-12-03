import sys, time
sys.path.insert(0, '/home/claude')
from pair2d_scan import run_pair

if __name__ == '__main__':
    for r in (8, 10, 12):
        t0 = time.time()
        ncores, minX, locs = run_pair(r, 45.0, T=120.0)
        print(f"angle=45.0  r={r:5.2f}  cores={ncores}  minX={minX:+.3f}  "
              f"locs={locs[:6]}  wall={time.time()-t0:.0f}s", flush=True)
