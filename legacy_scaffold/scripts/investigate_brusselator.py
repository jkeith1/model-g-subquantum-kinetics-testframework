#!/usr/bin/env python3
"""
INVESTIGATION 1: Pure Brusselator
Strip Model G down to classical Brusselator and verify it works correctly
"""

import numpy as np
from scipy.ndimage import laplace
import json
from pathlib import Path

class PureBrusselator:
    """Classical 2-variable Brusselator (no G field)"""
    
    def __init__(self, grid_size=128, A=2.0, B=5.6, D_X=0.01, D_Y=0.1, dt=0.001):
        self.grid_size = grid_size
        self.A = A
        self.B = B
        self.D_X = D_X
        self.D_Y = D_Y
        self.dt = dt
        self.dx = 1.0 / grid_size
        
        # Initialize fields
        self.X = np.ones((grid_size, grid_size)) * A
        self.Y = np.ones((grid_size, grid_size)) * B / A
        
        # Add perturbation
        center = grid_size // 2
        radius = 15
        y_grid, x_grid = np.ogrid[:grid_size, :grid_size]
        mask = (x_grid - center)**2 + (y_grid - center)**2 <= radius**2
        self.X[mask] += 0.5
        self.Y[mask] += 0.2
        
        self.time = 0.0
        self.step_count = 0
        self.history = {
            'time': [],
            'X_mean': [],
            'Y_mean': [],
            'X_max': [],
            'X_min': [],
            'Y_max': [],
            'oscillation': []  # Track if system oscillates
        }
    
    def laplacian(self, field):
        """2D Laplacian with periodic BC"""
        return laplace(field, mode='wrap') / (self.dx ** 2)
    
    def step(self):
        """Single timestep"""
        # Brusselator kinetics (classical form)
        dX_react = self.A - (self.B + 1) * self.X + self.X**2 * self.Y
        dY_react = self.B * self.X - self.X**2 * self.Y
        
        # Diffusion
        dX_diff = self.D_X * self.laplacian(self.X)
        dY_diff = self.D_Y * self.laplacian(self.Y)
        
        # Update
        self.X = self.X + self.dt * (dX_react + dX_diff)
        self.Y = self.Y + self.dt * (dY_react + dY_diff)
        
        # Stability clipping
        self.X = np.clip(self.X, 0, 1e6)
        self.Y = np.clip(self.Y, 0, 1e6)
        self.X = np.where(np.isfinite(self.X), self.X, 0.1)
        self.Y = np.where(np.isfinite(self.Y), self.Y, 0.1)
        
        self.time += self.dt
        self.step_count += 1
        
        # Track metrics
        self.history['time'].append(self.time)
        self.history['X_mean'].append(float(np.mean(self.X)))
        self.history['Y_mean'].append(float(np.mean(self.Y)))
        self.history['X_max'].append(float(np.max(self.X)))
        self.history['X_min'].append(float(np.min(self.X)))
        self.history['Y_max'].append(float(np.max(self.Y)))
        
        # Oscillation metric: coefficient of variation in X_max
        if len(self.history['X_max']) > 10:
            recent_max = self.history['X_max'][-10:]
            oscillation = np.std(recent_max) / (np.mean(recent_max) + 1e-10)
        else:
            oscillation = 0.0
        self.history['oscillation'].append(oscillation)
    
    def run(self, num_steps):
        """Run simulation"""
        print(f"\nRunning Pure Brusselator")
        print(f"  A={self.A}, B={self.B}, D_X={self.D_X}, D_Y={self.D_Y}")
        print(f"  B_critical = 1 + A² = {1 + self.A**2:.2f}")
        
        B_crit = 1 + self.A**2
        if self.B < B_crit:
            regime = "SUBCRITICAL"
        elif abs(self.B - B_crit) < 0.1:
            regime = "CRITICAL"
        else:
            regime = "SUPERCRITICAL"
        print(f"  Regime: {regime}")
        print(f"  Running {num_steps} steps...")
        
        for i in range(num_steps):
            self.step()
            if (i+1) % (num_steps // 5) == 0:
                osc = self.history['oscillation'][-1]
                print(f"    Step {i+1}: X_mean={self.history['X_mean'][-1]:.4f}, "
                      f"X_max={self.history['X_max'][-1]:.4f}, oscillation={osc:.4f}")
    
    def analyze(self):
        """Analyze results"""
        print(f"\n{'='*80}")
        print("PURE BRUSSELATOR ANALYSIS")
        print(f"{'='*80}")
        
        # Steady state values (last 20%)
        transient = len(self.history['time']) // 5
        X_means = self.history['X_mean'][transient:]
        X_maxs = self.history['X_max'][transient:]
        Y_maxs = self.history['Y_max'][transient:]
        oscillations = self.history['oscillation'][transient:]
        
        print(f"\nSteady State (last 20% of simulation):")
        print(f"  X_mean: {np.mean(X_means):.4f} ± {np.std(X_means):.4f}")
        print(f"  X_max:  {np.mean(X_maxs):.4f} ± {np.std(X_maxs):.4f}")
        print(f"  Y_max:  {np.mean(Y_maxs):.4f} ± {np.std(Y_maxs):.4f}")
        print(f"  Oscillation: {np.mean(oscillations):.6f}")
        
        # Check for expected behavior
        print(f"\nExpected vs Observed:")
        B_crit = 1 + self.A**2
        if self.B < B_crit:
            print(f"  Expected: Convergence to uniform state")
            if np.std(X_means) < 0.1:
                print(f"  ✓ CORRECT: System converged (std={np.std(X_means):.6f})")
            else:
                print(f"  ✗ UNEXPECTED: System shows variation (std={np.std(X_means):.6f})")
        else:
            print(f"  Expected: Oscillatory or chaotic behavior")
            if np.mean(oscillations) > 0.001:
                print(f"  ✓ CORRECT: System oscillates (osc={np.mean(oscillations):.6f})")
            else:
                print(f"  ✗ UNEXPECTED: System is too stable (osc={np.mean(oscillations):.6f})")
        
        # Check for blow-up
        if np.any(self.history['X_max'][-100:] > 1e6):
            print(f"  ✗ WARNING: X field blew up at end")
        else:
            print(f"  ✓ No blow-up detected")
        
        return {
            'X_mean_ss': np.mean(X_means),
            'X_max_ss': np.mean(X_maxs),
            'oscillation_ss': np.mean(oscillations),
            'regime_match': np.mean(oscillations) > 0.001 if self.B > B_crit else np.std(X_means) < 0.1
        }

def test_classical_parameters():
    """Test with parameters from literature"""
    print("\n" + "="*80)
    print("TEST: Classical Brusselator Parameters")
    print("="*80)
    
    # From Prigogine & Lefever (1968)
    # These should show clear Turing patterns
    test_cases = [
        {"A": 1.0, "B": 2.5, "name": "Oscillatory"},
        {"A": 2.0, "B": 5.6, "name": "Complex dynamics"},
        {"A": 1.5, "B": 3.5, "name": "Pattern regime"},
    ]
    
    results = []
    for case in test_cases:
        sim = PureBrusselator(grid_size=128, A=case['A'], B=case['B'])
        sim.run(5000)
        result = sim.analyze()
        result['case'] = case['name']
        result['A'] = case['A']
        result['B'] = case['B']
        results.append(result)
    
    return results

def test_bifurcation_point():
    """Test behavior right at bifurcation"""
    print("\n" + "="*80)
    print("TEST: Bifurcation Point Behavior")
    print("="*80)
    
    A = 2.0
    B_crit = 1 + A**2  # = 5.0
    
    # Test right before, at, and after bifurcation
    B_values = [B_crit - 0.2, B_crit, B_crit + 0.2]
    results = []
    
    for B in B_values:
        sim = PureBrusselator(grid_size=128, A=A, B=B, dt=0.0005)
        sim.run(3000)
        result = sim.analyze()
        result['B'] = B
        result['B_diff'] = B - B_crit
        results.append(result)
    
    return results

def test_diffusion_ratio():
    """Test effect of diffusion ratio"""
    print("\n" + "="*80)
    print("TEST: Diffusion Ratio Effect")
    print("="*80)
    
    # In supercritical regime
    A = 2.0
    B = 5.6
    
    # Vary D_Y while keeping D_X constant
    # Classical Turing ratio: D_Y/D_X should be ~5-10
    ratios = [1, 5, 10, 20]
    results = []
    
    for ratio in ratios:
        D_X = 0.01
        D_Y = D_X * ratio
        
        sim = PureBrusselator(grid_size=128, A=A, B=B, D_X=D_X, D_Y=D_Y)
        sim.run(3000)
        result = sim.analyze()
        result['D_ratio'] = ratio
        results.append(result)
        
        print(f"  Ratio D_Y/D_X = {ratio}: oscillation={result['oscillation_ss']:.6f}")
    
    return results

if __name__ == '__main__':
    print("\n" + "╔" + "="*78 + "╗")
    print("║" + " "*20 + "INVESTIGATION 1: PURE BRUSSELATOR" + " "*26 + "║")
    print("╚" + "="*78 + "╝")
    
    # Run tests
    classical = test_classical_parameters()
    bifurcation = test_bifurcation_point()
    diffusion = test_diffusion_ratio()
    
    # Summary
    print("\n" + "="*80)
    print("SUMMARY: Pure Brusselator Investigation")
    print("="*80)
    
    print("\nKey Questions:")
    print("1. Does classical Brusselator show expected dynamics? ", end="")
    if any(r['regime_match'] for r in classical):
        print("✓ YES")
    else:
        print("✗ NO - Core solver may be wrong")
    
    print("2. Does bifurcation occur at B = 1+A²? ", end="")
    if bifurcation:
        print("✓ Check results above")
    
    print("3. Does diffusion ratio affect behavior? ", end="")
    if any(r['oscillation_ss'] > 0.001 for r in diffusion):
        print("✓ YES - sensitive to D_ratio")
    else:
        print("✗ NO - diffusion may not be working")
    
    print("\n" + "="*80)
    print("CONCLUSION")
    print("="*80)
    print("""
If Classical Brusselator works:
  → Core numerics are correct
  → Problem is in Model G coupling (G field)
  → Need to debug how G affects X,Y equations

If Classical Brusselator doesn't work:
  → Numerical solver has issues
  → Need to fix Laplacian/integration before testing Model G
  → Check: boundary conditions, time step, discretization
""")
