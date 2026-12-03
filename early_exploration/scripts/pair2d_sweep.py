import sys, time
sys.path.insert(0, '/home/claude')
from pair2d_scan import run_pair

if __name__ == '__main__':
    angle = float(sys.argv[1]) if len(sys.argv) > 1 else 0.0
    seps = [4, 6, 8, 10, 12, 16, 20]
    for r in seps:
        t0 = time.time()
        ncores, minX, locs = run_pair(r, angle, T=120.0)
        print(f"angle={angle:5.1f}  r={r:5.2f}  cores={ncores}  minX={minX:+.3f}  "
              f"locs={locs[:6]}  wall={time.time()-t0:.0f}s", flush=True)
