#!/usr/bin/env python3
"""
INVESTIGATION 3: Bifurcation Analysis
Systematically sweep B parameter to find actual bifurcation point
"""

import numpy as np
from scipy.ndimage import laplace
from scipy.optimize import fsolve
import json

class BifurcationSimulation:
    """Simulation optimized for bifurcation analysis"""
    
    def __init__(self, grid_size=64, A=2.0, B=5.0, dt=0.0005):
        self.grid_size = grid_size
        self.A = A
        self.B = B
        self.dt = dt
        self.dx = 1.0 / grid_size
        
        # Initialize at equilibrium
        self.X = np.ones((grid_size, grid_size)) * A
        self.Y = np.ones((grid_size, grid_size)) * B / A
        
        # Small perturbation
        center = grid_size // 2
        radius = 10
        y_grid, x_grid = np.ogrid[:grid_size, :grid_size]
        mask = (x_grid - center)**2 + (y_grid - center)**2 <= radius**2
        self.X[mask] += 0.1
        self.Y[mask] += 0.05
        
        self.time = 0.0
        self.step_count = 0
        self.metrics = []
    
    def laplacian(self, field):
        return laplace(field, mode='wrap') / (self.dx ** 2)
    
    def step(self):
        dX_react = self.A - (self.B + 1) * self.X + self.X**2 * self.Y
        dY_react = self.B * self.X - self.X**2 * self.Y
        
        dX_diff = 0.01 * self.laplacian(self.X)
        dY_diff = 0.1 * self.laplacian(self.Y)
        
        self.X = self.X + self.dt * (dX_react + dX_diff)
        self.Y = self.Y + self.dt * (dY_react + dY_diff)
        
        self.X = np.clip(self.X, 0, 1e6)
        self.Y = np.clip(self.Y, 0, 1e6)
        self.X = np.where(np.isfinite(self.X), self.X, self.A)
        self.Y = np.where(np.isfinite(self.Y), self.Y, self.B/self.A)
        
        self.time += self.dt
        self.step_count += 1
    
    def compute_metrics(self):
        """Compute bifurcation diagnostic metrics"""
        # Amplitude of oscillation in X_max
        if len(self.metrics) > 20:
            recent = [m['X_max'] for m in self.metrics[-20:]]
            amplitude = (max(recent) - min(recent)) / 2
        else:
            amplitude = 0
        
        # Deviation from uniform state
        deviation = float(np.std(self.X))
        
        return {
            'time': self.time,
            'X_mean': float(np.mean(self.X)),
            'X_max': float(np.max(self.X)),
            'X_std': float(np.std(self.X)),
            'Y_mean': float(np.mean(self.Y)),
            'amplitude': amplitude,
            'deviation': deviation,
        }
    
    def run_to_steady_state(self, max_steps=10000, convergence_tol=1e-6):
        """Run until steady state or oscillation emerges"""
        X_means = []
        
        for i in range(max_steps):
            self.step()
            
            if i % 50 == 0:
                metric = self.compute_metrics()
                self.metrics.append(metric)
                X_means.append(metric['X_mean'])
                
                # Check for convergence (stable fixed point)
                if len(X_means) > 20:
                    recent_variation = np.std(X_means[-10:])
                    if recent_variation < convergence_tol:
                        return 'converged', self.metrics[-1]
                
                # Check for oscillation (periodic orbit)
                if len(self.metrics) > 30:
                    amplitudes = [m['amplitude'] for m in self.metrics[-20:]]
                    if np.mean(amplitudes) > 0.01:
                        return 'oscillating', self.metrics[-1]
        
        # Didn't converge or oscillate clearly
        return 'unclear', self.metrics[-1] if self.metrics else {}

def bifurcation_sweep():
    """Sweep B parameter and track bifurcation"""
    print("\n" + "="*80)
    print("BIFURCATION ANALYSIS: Sweep B parameter")
    print("="*80)
    
    A = 2.0
    B_crit_theory = 1 + A**2  # = 5.0
    
    # Sweep B from subcritical to supercritical
    B_values = np.linspace(4.0, 6.5, 26)
    
    results = []
    print(f"\nTheoretical bifurcation point: B = {B_crit_theory:.2f}")
    print(f"Sweeping B from {B_values[0]:.2f} to {B_values[-1]:.2f}...\n")
    
    for i, B in enumerate(B_values):
        sim = BifurcationSimulation(grid_size=64, A=A, B=B, dt=0.0005)
        regime, final = sim.run_to_steady_state(max_steps=5000)
        
        result = {
            'B': float(B),
            'B_minus_Bcrit': float(B - B_crit_theory),
            'regime': regime,
            'X_mean': final.get('X_mean', 0),
            'X_std': final.get('X_std', 0),
            'amplitude': final.get('amplitude', 0),
            'deviation': final.get('deviation', 0),
        }
        results.append(result)
        
        print(f"  B={B:.2f} ({B-B_crit_theory:+.2f} from Bcrit): {regime:12s} | "
              f"X_std={result['X_std']:.6f} | amplitude={result['amplitude']:.6f}")
    
    return B_values, results

def analyze_bifurcation(B_values, results):
    """Analyze bifurcation structure"""
    print("\n" + "="*80)
    print("BIFURCATION ANALYSIS RESULTS")
    print("="*80)
    
    # Find transition point
    X_stds = [r['X_std'] for r in results]
    amplitudes = [r['amplitude'] for r in results]
    
    # Find where amplitude becomes significant
    threshold = 0.001
    transition_idx = None
    for i, amp in enumerate(amplitudes):
        if amp > threshold:
            transition_idx = i
            break
    
    if transition_idx:
        B_transition = B_values[transition_idx]
        B_crit_theory = 1 + 2.0**2
        
        print(f"\nObserved Bifurcation Transition:")
        print(f"  Theoretical B_crit: {B_crit_theory:.2f}")
        print(f"  Observed B_transition: {B_transition:.2f}")
        print(f"  Error: {abs(B_transition - B_crit_theory):.2f}")
        
        if abs(B_transition - B_crit_theory) < 0.1:
            print(f"  ✓ PREDICTION CORRECT: Bifurcation matches theory")
        else:
            print(f"  ✗ PREDICTION WRONG: Bifurcation doesn't match theory")
    else:
        print(f"\n✗ NO CLEAR BIFURCATION: No amplitude growth detected")
        print(f"  Maximum amplitude observed: {max(amplitudes):.6f}")
    
    # Check regimes
    subcritical = [r for r in results if r['B'] < 1 + 2.0**2]
    supercritical = [r for r in results if r['B'] > 1 + 2.0**2]
    
    if subcritical:
        sub_stds = [r['X_std'] for r in subcritical]
        print(f"\nSubcritical regimes (B < Bcrit):")
        print(f"  Average X_std: {np.mean(sub_stds):.6f}")
        print(f"  Expected: converge to uniform (X_std → 0)")
        if np.mean(sub_stds) < 0.01:
            print(f"  ✓ Behavior correct")
        else:
            print(f"  ✗ Unexpected variation")
    
    if supercritical:
        sup_stds = [r['X_std'] for r in supercritical]
        print(f"\nSupercritical regimes (B > Bcrit):")
        print(f"  Average X_std: {np.mean(sup_stds):.6f}")
        print(f"  Expected: instability (X_std > 0)")
        if np.mean(sup_stds) > 0.01:
            print(f"  ✓ Behavior correct")
        else:
            print(f"  ✗ Should be unstable but isn't")
    
    return transition_idx, results

def eigenvalue_analysis():
    """Analytical bifurcation analysis (steady state)"""
    print("\n" + "="*80)
    print("ANALYTICAL BIFURCATION: Eigenvalue Analysis")
    print("="*80)
    
    print("""
Brusselator at uniform steady state (X=A, Y=B/A):
  
Jacobian of kinetics:
  [∂f_X/∂X  ∂f_X/∂Y]   [-(B+1) + 2XY    X²]
  [∂f_Y/∂X  ∂f_Y/∂Y] = [    B - 2XY    -X²]

At equilibrium (X=A, Y=B/A):
  [-(B+1-2B)    A²]     [-(B-1)    A²]
  [     B-2B   -A²]  =  [   -B    -A²]

For Turing instability with diffusion:
  Bifurcation occurs when largest eigenvalue of:
    J + D∇² = 0  (eigenvalue analysis)
  
For homogeneous perturbations only:
  λ₁,λ₂ = (-(B-1) - A²) ± sqrt((B-1+A²)² - 4AB)
""")
    
    A = 2.0
    B_crit_exact = (A + 1)**2 / A  # Exact bifurcation formula
    
    print(f"\nFor A = {A}:")
    print(f"  B_simple = 1 + A² = {1 + A**2:.2f}")
    print(f"  B_exact = (A+1)²/A = {B_crit_exact:.2f}")
    print(f"  Difference: {abs(B_crit_exact - (1 + A**2)):.4f}")
    
    # Check eigenvalues at different B
    B_test = [4.5, 5.0, 5.5]
    for B in B_test:
        # Jacobian at steady state
        J = np.array([
            [-(B-1), A**2],
            [-B, -A**2]
        ])
        
        eigenvalues = np.linalg.eigvals(J)
        max_eigenvalue = np.max(np.real(eigenvalues))
        
        status = "stable" if max_eigenvalue < 0 else "unstable"
        print(f"  B = {B}: λ_max = {max_eigenvalue:.4f} ({status})")

if __name__ == '__main__':
    print("\n" + "╔" + "="*78 + "╗")
    print("║" + " "*20 + "INVESTIGATION 3: BIFURCATION ANALYSIS" + " "*22 + "║")
    print("╚" + "="*78 + "╝")
    
    # Numerical bifurcation sweep
    B_values, results = bifurcation_sweep()
    transition_idx, results = analyze_bifurcation(B_values, results)
    
    # Analytical check
    eigenvalue_analysis()
    
    # Summary
    print("\n" + "="*80)
    print("BIFURCATION INVESTIGATION SUMMARY")
    print("="*80)
    print("""
Key Questions:
1. Where does system transition from stable to oscillatory?
2. Does it match theoretical prediction B = 1 + A²?
3. Is the transition sharp (true bifurcation) or gradual?

If bifurcation is at wrong B:
  → Need to check stability analysis
  → May need to look at Turing instability (spatial + diffusion)

If no clear bifurcation:
  → Numerical solver might be too dissipative
  → Or parameters are wrong for this grid size
""")
