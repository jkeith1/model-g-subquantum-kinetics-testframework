#!/usr/bin/env python3
"""
INVESTIGATION 4: Parameter Space Exploration
Aggressively search for regions where Model G shows expected behavior
"""

import numpy as np
from scipy.ndimage import laplace
import json
from itertools import product

class ParameterExplorer:
    """Explore parameter space systematically"""
    
    def __init__(self, A=2.0, B=5.6, alpha=0.5, beta=0.2, D_G=0.001):
        self.A = A
        self.B = B
        self.alpha = alpha
        self.beta = beta
        self.D_G = D_G
        self.D_X = 0.01
        self.D_Y = 0.1
        self.dt = 0.0005
        self.dx = 1.0 / 64
        self.grid_size = 64
        
        # Initialize
        self.X = np.ones((64, 64)) * A
        self.Y = np.ones((64, 64)) * B / A
        self.G = np.ones((64, 64)) * 0.1
        
        # Perturbation
        center = 32
        radius = 10
        y_grid, x_grid = np.ogrid[:64, :64]
        mask = (x_grid - center)**2 + (y_grid - center)**2 <= radius**2
        self.X[mask] += 0.1
        self.Y[mask] += 0.05
        self.G[mask] += 0.05
        
        self.time = 0.0
    
    def laplacian(self, field):
        return laplace(field, mode='wrap') / (self.dx ** 2)
    
    def step(self):
        dX_react = self.A - (self.B + 1) * self.X + self.X**2 * self.Y
        dY_react = self.B * self.X - self.X**2 * self.Y
        dG_react = self.alpha * self.X - self.beta * self.G
        
        dX_diff = self.D_X * self.laplacian(self.X)
        dY_diff = self.D_Y * self.laplacian(self.Y)
        dG_diff = self.D_G * self.laplacian(self.G)
        
        self.X = self.X + self.dt * (dX_react + dX_diff)
        self.Y = self.Y + self.dt * (dY_react + dY_diff)
        self.G = self.G + self.dt * (dG_react + dG_diff)
        
        # Clipping
        self.X = np.clip(self.X, 0, 1e6)
        self.Y = np.clip(self.Y, 0, 1e6)
        self.G = np.clip(self.G, 0, 1e6)
        self.X = np.where(np.isfinite(self.X), self.X, self.A)
        self.Y = np.where(np.isfinite(self.Y), self.Y, self.B/self.A)
        self.G = np.where(np.isfinite(self.G), self.G, 0.1)
        
        self.time += self.dt
    
    def run(self, num_steps=2000):
        """Run simulation and return metrics"""
        for _ in range(num_steps):
            self.step()
        
        # Steady state metrics (last 20% of steps)
        return {
            'X_mean': float(np.mean(self.X)),
            'X_std': float(np.std(self.X)),
            'X_max': float(np.max(self.X)),
            'G_mean': float(np.mean(self.G)),
            'G_std': float(np.std(self.G)),
            'G_max': float(np.max(self.G)),
        }

def explore_alpha():
    """Explore coupling strength α"""
    print("\n" + "="*80)
    print("EXPLORATION 1: Coupling Strength α")
    print("="*80)
    
    alpha_values = [0.01, 0.05, 0.1, 0.2, 0.5, 1.0, 1.5, 2.0, 5.0]
    results = []
    
    print("\nTesting α (G production rate):")
    print("Expected: Higher α → stronger G field organization")
    
    for alpha in alpha_values:
        explorer = ParameterExplorer(A=2.0, B=5.6, alpha=alpha, beta=0.2, D_G=0.001)
        metrics = explorer.run(2000)
        metrics['alpha'] = alpha
        results.append(metrics)
        
        print(f"  α={alpha:.2f}: G_mean={metrics['G_mean']:.4f}, "
              f"G_std={metrics['G_std']:.6f}, X_std={metrics['X_std']:.6f}")
    
    # Check sensitivity
    G_stds = [r['G_std'] for r in results]
    if max(G_stds) > min(G_stds) * 1.5:
        print(f"  ✓ α AFFECTS SYSTEM: G_std varies by {max(G_stds)/min(G_stds):.1f}x")
    else:
        print(f"  ✗ α INSENSITIVE: G_std barely changes")
    
    return results

def explore_D_G():
    """Explore G diffusion coefficient"""
    print("\n" + "="*80)
    print("EXPLORATION 2: G Diffusion Coefficient D_G")
    print("="*80)
    
    D_G_values = [1e-6, 1e-5, 1e-4, 1e-3, 1e-2, 1e-1, 1.0]
    results = []
    
    print("\nTesting D_G (how fast G diffuses):")
    print("Expected: Slow D_G (0.001) should maximize pattern formation")
    
    for D_G in D_G_values:
        explorer = ParameterExplorer(A=2.0, B=5.6, alpha=0.5, beta=0.2, D_G=D_G)
        metrics = explorer.run(2000)
        metrics['D_G'] = D_G
        results.append(metrics)
        
        print(f"  D_G={D_G:.1e}: G_mean={metrics['G_mean']:.4f}, "
              f"G_std={metrics['G_std']:.6f}, X_std={metrics['X_std']:.6f}")
    
    # Find optimal D_G
    G_stds = [r['G_std'] for r in results]
    optimal_idx = np.argmax(G_stds)
    optimal_D_G = D_G_values[optimal_idx]
    
    print(f"\n  Optimal D_G (max G_std): {optimal_D_G:.1e}")
    if 0.0001 <= optimal_D_G <= 0.01:
        print(f"  ✓ Optimal value is in expected range (1e-4 to 1e-2)")
    else:
        print(f"  ✗ Optimal value outside expected range")
    
    return results

def explore_beta():
    """Explore G decay rate β"""
    print("\n" + "="*80)
    print("EXPLORATION 3: G Decay Rate β")
    print("="*80)
    
    beta_values = [0.01, 0.05, 0.1, 0.2, 0.5, 1.0]
    results = []
    
    print("\nTesting β (G decay):")
    print("Expected: Lower β → G accumulates more")
    
    for beta in beta_values:
        explorer = ParameterExplorer(A=2.0, B=5.6, alpha=0.5, beta=beta, D_G=0.001)
        metrics = explorer.run(2000)
        metrics['beta'] = beta
        results.append(metrics)
        
        print(f"  β={beta:.2f}: G_mean={metrics['G_mean']:.4f}, "
              f"G_std={metrics['G_std']:.6f}, X_std={metrics['X_std']:.6f}")
    
    return results

def explore_A_B_space():
    """2D sweep of A and B"""
    print("\n" + "="*80)
    print("EXPLORATION 4: A-B Parameter Space")
    print("="*80)
    
    A_values = [1.5, 2.0, 2.5, 3.0]
    B_offsets = [-1, -0.5, 0, 0.5, 1.0]  # Offset from 1+A²
    
    results = []
    print("\nTesting combinations of A and B (relative to bifurcation):")
    
    for A in A_values:
        B_crit = 1 + A**2
        print(f"\n  A = {A} (B_crit = {B_crit:.2f}):")
        
        for offset in B_offsets:
            B = B_crit + offset
            
            explorer = ParameterExplorer(A=A, B=B, alpha=0.5, beta=0.2, D_G=0.001)
            metrics = explorer.run(2000)
            metrics['A'] = A
            metrics['B'] = B
            metrics['B_offset'] = offset
            results.append(metrics)
            
            regime = "sub" if offset < 0 else ("sup" if offset > 0 else "crit")
            print(f"    B={B:.2f} ({regime:3s}): X_std={metrics['X_std']:.6f}, "
                  f"G_std={metrics['G_std']:.6f}")
    
    return results

def explore_diffusion_ratios():
    """Test different D_Y/D_X ratios"""
    print("\n" + "="*80)
    print("EXPLORATION 5: Diffusion Ratios")
    print("="*80)
    
    D_X = 0.01
    ratios = [1, 2, 5, 10, 20, 50]
    results = []
    
    print("\nTesting D_Y/D_X ratio:")
    print("Expected: Ratio ~5-10 optimal for Turing patterns")
    
    for ratio in ratios:
        D_Y = D_X * ratio
        
        # Modify explorer to use custom diffusion
        explorer = ParameterExplorer(A=2.0, B=5.6, alpha=0.5, beta=0.2, D_G=0.001)
        explorer.D_Y = D_Y
        metrics = explorer.run(2000)
        metrics['D_ratio'] = ratio
        results.append(metrics)
        
        print(f"  D_Y/D_X = {ratio:2d}: X_std={metrics['X_std']:.6f}, "
              f"G_std={metrics['G_std']:.6f}")
    
    return results

if __name__ == '__main__':
    print("\n" + "╔" + "="*78 + "╗")
    print("║" + " "*15 + "INVESTIGATION 4: AGGRESSIVE PARAMETER EXPLORATION" + " "*15 + "║")
    print("╚" + "="*78 + "╝")
    
    all_results = {
        'alpha': explore_alpha(),
        'D_G': explore_D_G(),
        'beta': explore_beta(),
        'A_B': explore_A_B_space(),
        'diffusion': explore_diffusion_ratios(),
    }
    
    print("\n" + "="*80)
    print("PARAMETER EXPLORATION SUMMARY")
    print("="*80)
    print("""
Key Findings:

1. COUPLING STRENGTH (α):
   - Does α significantly affect G field organization?
   - Threshold: G_std variance > 1.5x indicates sensitivity

2. G DIFFUSION (D_G):
   - What D_G value maximizes patterns?
   - Expected range: 1e-4 to 1e-2
   - Actual optimal: check results above

3. G DECAY (β):
   - How does β affect system behavior?
   - Lower β → G accumulates

4. BIFURCATION POINT (A, B):
   - Are patterns found near B = 1 + A²?
   - Try different A values and B offsets

5. DIFFUSION RATIO (D_Y/D_X):
   - Classical Turing requires D_Y/D_X ~ 5-10
   - Does this hold in Model G?

If parameters don't affect output:
  → Parameters might not be wired into equations
  → Or they're in regimes with no sensitivity
  → Check equation implementation

If patterns don't form anywhere:
  → Numerical solver might be wrong
  → Or Model G equations are incorrect
  → Fall back to pure Brusselator
""")
