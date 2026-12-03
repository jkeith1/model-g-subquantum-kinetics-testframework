#!/usr/bin/env python3
"""Swift-Hohenberg near-threshold amplitude sweep: amp(r) vs the analytic
single-mode prediction amp = sqrt(2r/3), fit using only small-r points and
checked against both the functional form (sqrt-law) AND the exact
theoretical coefficient (0.8165), then extrapolated to larger r.

This is a stronger test than TEST_47 (Model G) or the Brusselator sweep:
there we only had the shape amp~sqrt(mu) to fit empirically. Here we have
the actual coefficient from amplitude-equation theory, so we check both
the exponent and the prefactor."""
import numpy as np, json, time
from scipy.optimize import curve_fit
import sys
sys.path.insert(0, '/home/claude')
from swift_hohenberg import SwiftHohenberg1D

r_values = [0.02, 0.05, 0.1, 0.2, 0.5, 1.0, 2.0]
T_TOTAL = 800.0
CHECK = 50.0

results = {}
for r in r_values:
    m = SwiftHohenberg1D(r=r, N=1024, L=40*np.pi, dt=0.02)
    m.reset(seed=1, amp=1e-3)
    t0 = time.time()
    t = 0.0
    while t < T_TOTAL:
        m.run(CHECK)
        t += CHECK
    amp = m.amp()
    kdom = m.dominant_k()
    predicted = np.sqrt(2.0*r/3.0)
    results[r] = {"amp": amp, "k_dominant": kdom, "predicted_analytic": predicted}
    print(f"r={r:5.3f}  amp={amp:7.4f}  k_dom={kdom:.3f}  "
          f"analytic_predicted={predicted:7.4f}  "
          f"diff={100*(amp-predicted)/predicted:+6.2f}%  wall={time.time()-t0:.0f}s", flush=True)

# fit C*sqrt(r) using only the near-threshold points (r<=0.1)
fit_rs = np.array([r for r in r_values if r <= 0.1])
fit_amps = np.array([results[r]["amp"] for r in fit_rs])

def model(r, C):
    return C*np.sqrt(r)

popt, _ = curve_fit(model, fit_rs, fit_amps)
C_fit = popt[0]
C_analytic = np.sqrt(2.0/3.0)
print(f"\nFitted coefficient C (from r<=0.1 only): {C_fit:.4f}")
print(f"Analytic coefficient sqrt(2/3):          {C_analytic:.4f}")
print(f"Difference: {100*(C_fit-C_analytic)/C_analytic:+.2f}%")

print("\nExtrapolation check -- fitted model vs actual, full range:")
for r in r_values:
    pred = model(r, C_fit)
    actual = results[r]["amp"]
    print(f"  r={r:5.3f}  fit_predicted={pred:7.4f}  actual={actual:7.4f}  "
          f"error={100*(pred-actual)/actual:+6.2f}%")

out = {"r_values": r_values, "results": results, "C_fit": C_fit, "C_analytic": C_analytic}
json.dump(out, open('/home/claude/sh_r_sweep_result.json', 'w'))
print("\nDONE")
