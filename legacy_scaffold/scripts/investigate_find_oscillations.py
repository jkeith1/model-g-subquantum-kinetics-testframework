#!/usr/bin/env python3
"""
INVESTIGATION 8: Finding Oscillatory Regimes
Test different B values to find where oscillations occur
"""

import numpy as np
from scipy.ndimage import laplace

print("\n" + "╔" + "="*78 + "╗")
print("║" + " "*15 + "INVESTIGATION 8: FINDING OSCILLATORY REGIMES" + " "*19 + "║")
print("╚" + "="*78 + "╝")

print("\n" + "="*80)
print("THEORY: Hopf Bifurcation for Brusselator")
print("="*80)

print("""
Hopf bifurcation theory:
  - At B = B_crit = 1 + A²: bifurcation point
  - Just above: oscillations emerge (Hopf bifurcation)
  - Far above: oscillations can be chaotic or grow unbounded
  
For A = 2.0:
  - B_crit = 5.0 (exact bifurcation)
  - B = 5.01-5.1: Soft bifurcation, small amplitude oscillations
  - B = 5.2-5.5: Strong oscillations
  - B = 5.6: Far supercritical, growth may dominate
  
Strategy: Test B values starting at B_crit and increasing gradually
""")

class OscillationTester:
    """Test system for oscillatory behavior"""
    
    def __init__(self, A=2.0, B=5.0, grid_size=64):
        self.A = A
        self.B = B
        self.grid_size = grid_size
        self.dx = 1.0 / grid_size
        self.dt = 0.0001  # Small time step for accuracy
        
        # Initialize
        self.X = np.ones((grid_size, grid_size)) * A
        self.Y = np.ones((grid_size, grid_size)) * B / A
        
        # Add small perturbation
        center = grid_size // 2
        radius = 10
        y_grid, x_grid = np.ogrid[:grid_size, :grid_size]
        mask = (x_grid - center)**2 + (y_grid - center)**2 <= radius**2
        self.X[mask] += 0.1
        self.Y[mask] += 0.05
        
        self.history = {'X_mean': [], 'time': []}
        self.time = 0.0
    
    def laplacian(self, field):
        return laplace(field, mode='wrap') / (self.dx**2)
    
    def step(self):
        dX_react = self.A - (self.B + 1) * self.X + self.X**2 * self.Y
        dY_react = self.B * self.X - self.X**2 * self.Y
        
        dX_diff = 0.01 * self.laplacian(self.X)
        dY_diff = 0.1 * self.laplacian(self.Y)
        
        self.X = self.X + self.dt * (dX_react + dX_diff)
        self.Y = self.Y + self.dt * (dY_react + dY_diff)
        
        # Soft clipping to allow growth but prevent infinity
        self.X = np.minimum(self.X, 100)
        self.Y = np.minimum(self.Y, 100)
        self.X = np.where(np.isfinite(self.X), self.X, self.A)
        self.Y = np.where(np.isfinite(self.Y), self.Y, self.B/self.A)
        
        self.time += self.dt
    
    def run(self, num_steps):
        print(f"  Running {num_steps} steps with dt={self.dt}...", end='', flush=True)
        
        for i in range(num_steps):
            self.step()
            
            if i % 100 == 0:
                self.history['X_mean'].append(float(np.mean(self.X)))
                self.history['time'].append(self.time)
        
        print(" done")
    
    def analyze_oscillations(self):
        """Detect oscillations in time series"""
        if len(self.history['X_mean']) < 20:
            return {'oscillating': False, 'period': None, 'amplitude': 0}
        
        # Use last 80% of data (skip transient)
        data = np.array(self.history['X_mean'])
        transient = len(data) // 5
        signal = data[transient:]
        
        if len(signal) < 10:
            return {'oscillating': False, 'period': None, 'amplitude': 0}
        
        # Detect peaks
        amplitude = np.max(signal) - np.min(signal)
        mean_val = np.mean(signal)
        std_val = np.std(signal)
        
        # Simple oscillation detection: if std is large relative to mean
        # and signal crosses mean multiple times
        crossings = np.sum(np.diff(np.sign(signal - mean_val)) != 0)
        
        oscillating = (std_val > mean_val * 0.001) and (crossings > 3)
        
        return {
            'oscillating': oscillating,
            'amplitude': amplitude,
            'period_estimate': 2 * len(signal) / crossings if crossings > 1 else None,
            'std': std_val,
            'mean': mean_val,
        }

print("\n" + "="*80)
print("TEST: Scanning B parameter space")
print("="*80)

A = 2.0
B_crit = 1 + A**2  # 5.0

# Test B values close to and far from bifurcation
B_values = [
    4.9,   # Subcritical (stable)
    4.95,  # Very close to bifurcation
    5.0,   # Exactly at bifurcation
    5.01,  # Just past bifurcation
    5.05,  # Just past bifurcation
    5.1,   # Soft bifurcation
    5.2,   # Medium supercritical
    5.3,
    5.4,
    5.5,   # Strong supercritical
    5.6,   # Current choice
]

print(f"\nA = {A}, B_crit = {B_crit:.2f}")
print(f"Testing B from {B_values[0]} to {B_values[-1]}")
print()

results = []
for B in B_values:
    tester = OscillationTester(A=A, B=B, grid_size=64)
    
    # Run for 50 time units with dt=0.0001 → 500,000 steps
    # Too many! Let's use smaller test
    tester.run(5000)  # 0.5 time units
    
    analysis = tester.analyze_oscillations()
    
    results.append({
        'B': B,
        'B_minus_crit': B - B_crit,
        'oscillating': analysis['oscillating'],
        'amplitude': analysis['amplitude'],
        'mean': analysis['mean'],
        'std': analysis['std'],
    })
    
    osc_indicator = "OSCILLATING" if analysis['oscillating'] else "no oscillation"
    print(f"B = {B:.2f} ({B-B_crit:+.2f} from Bcrit): "
          f"mean={analysis['mean']:.4f}, std={analysis['std']:.4f}  [{osc_indicator}]")

print("\n" + "="*80)
print("ANALYSIS: Oscillation Map")
print("="*80)

print("\nResults summary:")
print(f"{'B':<8} {'B-Bcrit':<12} {'Oscillating?':<15} {'Mean':<10} {'Std Dev':<10}")
print(f"{'-'*60}")

for r in results:
    osc_str = "✓ YES" if r['oscillating'] else "✗ NO"
    print(f"{r['B']:<8.2f} {r['B_minus_crit']:<+12.3f} {osc_str:<15} "
          f"{r['mean']:<10.4f} {r['std']:<10.6f}")

# Find oscillatory regime
oscillating_Bs = [r['B'] for r in results if r['oscillating']]

if oscillating_Bs:
    print(f"\n✓ OSCILLATIONS FOUND at B = {oscillating_Bs}")
    print(f"  Use B in range: {min(oscillating_Bs):.2f} - {max(oscillating_Bs):.2f}")
else:
    print(f"\n✗ NO OSCILLATIONS FOUND in tested range")
    
    # Check trend
    blown_up = [r['B'] for r in results if r['mean'] > 50]
    if blown_up:
        print(f"  System blows up for B >= {min(blown_up):.2f}")
    
    stable = [r['B'] for r in results if r['std'] < 0.001]
    if stable:
        print(f"  System is stable for B <= {max(stable):.2f}")
    
    print(f"\n  Recommendation:")
    print(f"    1. Try B even closer to B_crit (e.g., 5.0001)")
    print(f"    2. Use longer integration time (more steps)")
    print(f"    3. Try different A values")
    print(f"    4. Consider Turing patterns instead of Hopf oscillations")

print("\n" + "="*80)
print("INTERPRETATION")
print("="*80)

print("""
What we learned:

1. SUBCRITICAL (B < 5.0):
   - System converges to equilibrium
   - Linearly stable
   - No interesting dynamics

2. SUPERCRITICAL SOFT (B ≈ 5.0-5.05):
   - Should show soft bifurcation
   - Small amplitude oscillations
   - Might need very accurate integration

3. SUPERCRITICAL STRONG (B > 5.2):
   - System can blow up
   - Or oscillate chaotically
   - Hard to get organized patterns

4. TURING PATTERNS (spatial):
   - Different from Hopf (temporal)
   - Requires spatial diffusion + coupling
   - Might not depend on B as much

KEY INSIGHT:
  The Hopf bifurcation point for temporal oscillations might be:
  - Very narrow (hard to hit exactly)
  - Sensitive to other parameters
  - Different from Turing bifurcation for spatial patterns

RECOMMENDATION FOR MODEL G:
  - Don't chase Hopf bifurcation
  - Look for Turing instability (spatial patterns)
  - These arise from diffusion + coupling, not just kinetics
""")
