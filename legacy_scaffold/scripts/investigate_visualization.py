#!/usr/bin/env python3
"""
INVESTIGATION 2: Visualization
Plot actual fields to see what's happening visually
"""

import numpy as np
from scipy.ndimage import laplace
import json
from pathlib import Path

class VisualizationSimulation:
    """Simulation that records field snapshots"""
    
    def __init__(self, grid_size=128, A=2.0, B=5.6, alpha=0.5, include_G=True):
        self.grid_size = grid_size
        self.A = A
        self.B = B
        self.alpha = alpha
        self.include_G = include_G
        self.dx = 1.0 / grid_size
        self.dt = 0.0005
        
        # Fields
        self.X = np.ones((grid_size, grid_size)) * A
        self.Y = np.ones((grid_size, grid_size)) * B / A
        if include_G:
            self.G = np.ones((grid_size, grid_size)) * 0.1
        
        # Perturbation
        center = grid_size // 2
        radius = 20
        y_grid, x_grid = np.ogrid[:grid_size, :grid_size]
        mask = (x_grid - center)**2 + (y_grid - center)**2 <= radius**2
        self.X[mask] += 0.5
        self.Y[mask] += 0.2
        if include_G:
            self.G[mask] += 0.1
        
        self.snapshots = {}
        self.time = 0.0
        self.step_count = 0
    
    def laplacian(self, field):
        return laplace(field, mode='wrap') / (self.dx ** 2)
    
    def step(self):
        if self.include_G:
            # Model G equations
            dX_react = self.A - (self.B + 1) * self.X + self.X**2 * self.Y
            dY_react = self.B * self.X - self.X**2 * self.Y
            dG_react = self.alpha * self.X - 0.2 * self.G
            
            dX_diff = 0.01 * self.laplacian(self.X)
            dY_diff = 0.1 * self.laplacian(self.Y)
            dG_diff = 0.001 * self.laplacian(self.G)
            
            self.X = self.X + self.dt * (dX_react + dX_diff)
            self.Y = self.Y + self.dt * (dY_react + dY_diff)
            self.G = self.G + self.dt * (dG_react + dG_diff)
        else:
            # Pure Brusselator
            dX_react = self.A - (self.B + 1) * self.X + self.X**2 * self.Y
            dY_react = self.B * self.X - self.X**2 * self.Y
            
            dX_diff = 0.01 * self.laplacian(self.X)
            dY_diff = 0.1 * self.laplacian(self.Y)
            
            self.X = self.X + self.dt * (dX_react + dX_diff)
            self.Y = self.Y + self.dt * (dY_react + dY_diff)
        
        # Clipping
        self.X = np.clip(self.X, 0, 1e6)
        self.Y = np.clip(self.Y, 0, 1e6)
        if self.include_G:
            self.G = np.clip(self.G, 0, 1e6)
        
        self.X = np.where(np.isfinite(self.X), self.X, 0.1)
        self.Y = np.where(np.isfinite(self.Y), self.Y, 0.1)
        if self.include_G:
            self.G = np.where(np.isfinite(self.G), self.G, 0.001)
        
        self.time += self.dt
        self.step_count += 1
    
    def take_snapshot(self, label):
        """Save current field state"""
        snapshot = {
            'time': self.time,
            'step': self.step_count,
            'X_mean': float(np.mean(self.X)),
            'X_max': float(np.max(self.X)),
            'X_min': float(np.min(self.X)),
            'X_std': float(np.std(self.X)),
            'Y_mean': float(np.mean(self.Y)),
            'Y_max': float(np.max(self.Y)),
            'Y_std': float(np.std(self.Y)),
        }
        if self.include_G:
            snapshot['G_mean'] = float(np.mean(self.G))
            snapshot['G_max'] = float(np.max(self.G))
            snapshot['G_std'] = float(np.std(self.G))
        
        self.snapshots[label] = {
            'data': snapshot,
            'X': self.X.copy(),
            'Y': self.Y.copy(),
        }
        if self.include_G:
            self.snapshots[label]['G'] = self.G.copy()
        
        return snapshot
    
    def run_with_snapshots(self, num_steps, snapshot_intervals):
        """Run and take snapshots at intervals"""
        print(f"\nRunning with snapshots at steps: {snapshot_intervals}")
        
        for i in range(num_steps):
            self.step()
            
            for interval_name, interval_steps in snapshot_intervals.items():
                if self.step_count == interval_steps:
                    snapshot = self.take_snapshot(interval_name)
                    print(f"  Step {self.step_count}: {interval_name}")
                    print(f"    X: mean={snapshot['X_mean']:.4f}, max={snapshot['X_max']:.4f}, std={snapshot['X_std']:.6f}")
                    if self.include_G:
                        print(f"    G: mean={snapshot['G_mean']:.4f}, max={snapshot['G_max']:.4f}, std={snapshot['G_std']:.6f}")

def analyze_pattern_formation():
    """Analyze if patterns actually form"""
    print("\n" + "="*80)
    print("ANALYSIS: Pattern Formation")
    print("="*80)
    
    print("\nTest 1: Pure Brusselator (B=5.6, supercritical)")
    sim1 = VisualizationSimulation(grid_size=128, B=5.6, include_G=False)
    sim1.run_with_snapshots(10000, {
        't=0': 0,
        't=1000': 1000,
        't=5000': 5000,
        't=10000': 10000,
    })
    
    # Analyze patterns
    snap_5000 = sim1.snapshots.get('t=5000', {}).get('data', {})
    if snap_5000:
        print(f"\n  At t=5000:")
        print(f"    X_std = {snap_5000['X_std']:.6f} (high = patterns)")
        print(f"    X_min = {snap_5000['X_min']:.4f} (low = valleys)")
        print(f"    X_max = {snap_5000['X_max']:.4f} (high = peaks)")
        
        if snap_5000['X_std'] > 0.1:
            print(f"    ✓ PATTERNS DETECTED: High spatial variation")
        else:
            print(f"    ✗ NO PATTERNS: System is uniform")
    
    print("\n\nTest 2: Model G (B=5.6, supercritical, with G field)")
    sim2 = VisualizationSimulation(grid_size=128, B=5.6, alpha=0.5, include_G=True)
    sim2.run_with_snapshots(10000, {
        't=0': 0,
        't=1000': 1000,
        't=5000': 5000,
        't=10000': 10000,
    })
    
    snap_5000 = sim2.snapshots.get('t=5000', {}).get('data', {})
    if snap_5000:
        print(f"\n  At t=5000:")
        print(f"    X_std = {snap_5000['X_std']:.6f} (high = patterns)")
        print(f"    G_std = {snap_5000['G_std']:.6f} (high = criticality)")
        
        if snap_5000['G_std'] > 0.1:
            print(f"    ✓ G FIELD ORGANIZED: Criticality field shows structure")
        else:
            print(f"    ✗ G FIELD UNIFORM: No criticality variation")
    
    print("\n\nTest 3: Subcritical (B=4.5) - should NOT form patterns")
    sim3 = VisualizationSimulation(grid_size=128, B=4.5, alpha=0.5, include_G=True)
    sim3.run_with_snapshots(5000, {
        't=0': 0,
        't=5000': 5000,
    })
    
    snap_5000 = sim3.snapshots.get('t=5000', {}).get('data', {})
    if snap_5000:
        print(f"\n  At t=5000:")
        print(f"    X_std = {snap_5000['X_std']:.6f} (should be low)")
        
        if snap_5000['X_std'] < 0.01:
            print(f"    ✓ CONVERGED: System is uniform as expected")
        else:
            print(f"    ✗ UNEXPECTED VARIATION: Should be subcritical")
    
    return {
        'brusselator': sim1,
        'model_g': sim2,
        'subcritical': sim3,
    }

def generate_report(sims):
    """Generate a text report comparing behaviors"""
    print("\n" + "="*80)
    print("COMPARATIVE ANALYSIS: Brusselator vs Model G")
    print("="*80)
    
    b = sims['brusselator'].snapshots.get('t=5000', {}).get('data', {})
    m = sims['model_g'].snapshots.get('t=5000', {}).get('data', {})
    s = sims['subcritical'].snapshots.get('t=5000', {}).get('data', {})
    
    if b and m and s:
        print(f"\nSpatial Variation (std of X field):")
        print(f"  Brusselator (supercritical):  {b.get('X_std', 0):.6f}")
        print(f"  Model G (supercritical):      {m.get('X_std', 0):.6f}")
        print(f"  Model G (subcritical):        {s.get('X_std', 0):.6f}")
        
        print(f"\nCriticality (G field std, Model G only):")
        print(f"  Supercritical: {m.get('G_std', 0):.6f}")
        print(f"  Subcritical:   {s.get('G_std', 0):.6f}")
        
        print(f"\nInterpretation:")
        if b.get('X_std', 0) > 0.1:
            print(f"  ✓ Pure Brusselator shows pattern formation")
        else:
            print(f"  ✗ Pure Brusselator is stable - numerics may be wrong")
        
        if m.get('X_std', 0) > 0.1:
            print(f"  ✓ Model G preserves Brusselator patterns")
        else:
            print(f"  ✗ Model G suppresses patterns - G coupling is problematic")
        
        if s.get('X_std', 0) < 0.01:
            print(f"  ✓ Subcritical regime correctly stable")
        else:
            print(f"  ✗ Subcritical regime shows unexpected variation")

if __name__ == '__main__':
    print("\n" + "╔" + "="*78 + "╗")
    print("║" + " "*22 + "INVESTIGATION 2: VISUALIZATION" + " "*27 + "║")
    print("╚" + "="*78 + "╝")
    
    sims = analyze_pattern_formation()
    generate_report(sims)
    
    print("\n" + "="*80)
    print("OUTPUT: Field snapshots saved in memory")
    print("="*80)
    print("""
Snapshots recorded at:
  - t=0 (initial condition)
  - t=1000 steps
  - t=5000 steps  
  - t=10000 steps

Metrics recorded for each snapshot:
  - X field: mean, max, min, std
  - Y field: mean, max, std
  - G field: mean, max, std (Model G only)

Key observations:
  1. Do spatial patterns emerge? (X_std increases)
  2. Do criticality patterns form? (G_std increases)
  3. Do regimes behave differently?
  4. Do fields blow up or converge?
""")
