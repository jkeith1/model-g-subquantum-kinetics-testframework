#!/usr/bin/env python3
"""
INVESTIGATION 6: Manual Step-by-Step Verification
Walk through actual computation to find where divergence occurs
"""

import numpy as np
from scipy.ndimage import laplace

class VerboseSimulation:
    """Simulation with detailed step-by-step output"""
    
    def __init__(self, grid_size=16, A=2.0, B=5.6):  # Small grid for readable output
        self.grid_size = grid_size
        self.A = A
        self.B = B
        self.dx = 1.0 / grid_size
        self.dt = 0.001  # Slower to see changes
        
        # Initialize to equilibrium
        self.X = np.ones((grid_size, grid_size)) * A
        self.Y = np.ones((grid_size, grid_size)) * B / A
        
        print(f"Initialization:")
        print(f"  Grid size: {grid_size}x{grid_size}")
        print(f"  dx = {self.dx:.4f}")
        print(f"  dt = {self.dt:.4f}")
        print(f"  Equilibrium: X* = {A}, Y* = {B/A:.4f}")
    
    def laplacian(self, field):
        """Compute Laplacian with detailed output"""
        lap = laplace(field, mode='wrap') / (self.dx ** 2)
        return lap
    
    def step_verbose(self, step_num):
        """Single step with detailed output"""
        print(f"\n{'='*80}")
        print(f"STEP {step_num}")
        print(f"{'='*80}")
        
        # Before step
        print(f"\nBefore step:")
        print(f"  X: mean={np.mean(self.X):.6f}, max={np.max(self.X):.6f}, min={np.min(self.X):.6f}")
        print(f"  Y: mean={np.mean(self.Y):.6f}, max={np.max(self.Y):.6f}, min={np.min(self.Y):.6f}")
        
        # Compute kinetic terms
        print(f"\nKinetic terms (at center point X[8,8], Y[8,8]):")
        ix, iy = 8, 8
        
        X_val = self.X[ix, iy]
        Y_val = self.Y[ix, iy]
        
        term_A = self.A
        term_B1 = -(self.B + 1) * X_val
        term_B2 = X_val**2 * Y_val
        
        dX_kinetic = term_A + term_B1 + term_B2
        
        term_C = self.B * X_val
        term_D = -X_val**2 * Y_val
        
        dY_kinetic = term_C + term_D
        
        print(f"  X[8,8] = {X_val:.6f}, Y[8,8] = {Y_val:.6f}")
        print(f"  dX_kinetic/dt = A - (B+1)X + X²Y")
        print(f"              = {term_A:.6f} + {term_B1:.6f} + {term_B2:.6f}")
        print(f"              = {dX_kinetic:.6f}")
        print(f"  dY_kinetic/dt = BX - X²Y")
        print(f"              = {term_C:.6f} + {term_D:.6f}")
        print(f"              = {dY_kinetic:.6f}")
        
        # Compute diffusion terms
        print(f"\nDiffusion terms:")
        lap_X = self.laplacian(self.X)
        lap_Y = self.laplacian(self.Y)
        
        dX_diffusion = 0.01 * lap_X[ix, iy]
        dY_diffusion = 0.1 * lap_Y[ix, iy]
        
        print(f"  ∇²X[8,8] = {lap_X[ix, iy]:.6f}")
        print(f"  dX_diffusion/dt = 0.01 * ∇²X = {dX_diffusion:.6f}")
        print(f"  ∇²Y[8,8] = {lap_Y[ix, iy]:.6f}")
        print(f"  dY_diffusion/dt = 0.1 * ∇²Y = {dY_diffusion:.6f}")
        
        # Total derivatives
        print(f"\nTotal derivatives at [8,8]:")
        dX_total = dX_kinetic + dX_diffusion
        dY_total = dY_kinetic + dY_diffusion
        
        print(f"  dX/dt = {dX_kinetic:.6f} + {dX_diffusion:.6f} = {dX_total:.6f}")
        print(f"  dY/dt = {dY_kinetic:.6f} + {dY_diffusion:.6f} = {dY_total:.6f}")
        
        # Update step
        print(f"\nEuler step (u_new = u_old + dt * du/dt):")
        X_new_center = self.X[ix, iy] + self.dt * dX_total
        Y_new_center = self.Y[ix, iy] + self.dt * dY_total
        
        print(f"  X_new[8,8] = {self.X[ix, iy]:.6f} + {self.dt:.4f} * {dX_total:.6f}")
        print(f"             = {X_new_center:.6f}")
        print(f"  Y_new[8,8] = {self.Y[ix, iy]:.6f} + {self.dt:.4f} * {dY_total:.6f}")
        print(f"             = {Y_new_center:.6f}")
        
        # Apply update to all points
        dX_react = self.A - (self.B + 1) * self.X + self.X**2 * self.Y
        dY_react = self.B * self.X - self.X**2 * self.Y
        
        dX_diff = 0.01 * self.laplacian(self.X)
        dY_diff = 0.1 * self.laplacian(self.Y)
        
        self.X = self.X + self.dt * (dX_react + dX_diff)
        self.Y = self.Y + self.dt * (dY_react + dY_diff)
        
        # Check for anomalies
        print(f"\nAfter step:")
        print(f"  X: mean={np.mean(self.X):.6f}, max={np.max(self.X):.6f}, min={np.min(self.X):.6f}")
        print(f"  Y: mean={np.mean(self.Y):.6f}, max={np.max(self.Y):.6f}, min={np.min(self.Y):.6f}")
        
        if np.max(self.X) > 100:
            print(f"  ⚠ WARNING: X growing large")
        if np.min(self.X) < 0:
            print(f"  ⚠ WARNING: X went negative")
        if np.any(~np.isfinite(self.X)):
            print(f"  ✗ ERROR: X contains NaN or inf")

def verify_small_grid():
    """Verify with very small grid (16x16)"""
    print("\n" + "╔" + "="*78 + "╗")
    print("║" + " "*20 + "MANUAL VERIFICATION: Small Grid (16x16)" + " "*18 + "║")
    print("╚" + "="*78 + "╝")
    
    sim = VerboseSimulation(grid_size=16, A=2.0, B=5.6)
    
    print("\n" + "="*80)
    print("RUNNING 5 STEPS WITH DETAILED OUTPUT")
    print("="*80)
    
    for i in range(5):
        sim.step_verbose(i+1)
        if not np.all(np.isfinite(sim.X)):
            print("\n✗ DIVERGENCE DETECTED - Stopping")
            break

def compare_to_equilibrium():
    """Compare actual behavior to theoretical equilibrium"""
    print("\n" + "╔" + "="*78 + "╗")
    print("║" + " "*18 + "EQUILIBRIUM TRACKING: How far from steady state?" + " "*13 + "║")
    print("╚" + "="*78 + "╝")
    
    np.random.seed(42)
    grid_size = 64
    A = 2.0
    B = 5.6
    dx = 1.0 / grid_size
    dt = 0.001
    
    # Initialize at equilibrium
    X = np.ones((grid_size, grid_size)) * A
    Y = np.ones((grid_size, grid_size)) * B / A
    
    print(f"\nInitial condition: Uniform field at equilibrium")
    print(f"  X = {A}, Y = {B/A:.4f}")
    
    # Add small perturbation
    X += np.random.normal(0, 0.01, (grid_size, grid_size))
    Y += np.random.normal(0, 0.01, (grid_size, grid_size))
    
    print(f"Perturbation: Gaussian noise (std=0.01)")
    
    # Track distance from equilibrium
    distances = []
    
    print(f"\nRunning 1000 steps...")
    for step in range(1000):
        # Compute derivatives
        dX_react = A - (B + 1) * X + X**2 * Y
        dY_react = B * X - X**2 * Y
        
        dX_diff = 0.01 * laplace(X, mode='wrap') / (dx**2)
        dY_diff = 0.1 * laplace(Y, mode='wrap') / (dx**2)
        
        X = X + dt * (dX_react + dX_diff)
        Y = Y + dt * (dY_react + dY_diff)
        
        # Clip
        X = np.clip(X, 0, 1e6)
        Y = np.clip(Y, 0, 1e6)
        
        # Distance from equilibrium
        dist_X = np.mean(np.abs(X - A))
        dist_Y = np.mean(np.abs(Y - B/A))
        total_dist = np.sqrt(dist_X**2 + dist_Y**2)
        
        distances.append(total_dist)
        
        if (step + 1) % 200 == 0:
            print(f"  Step {step+1:4d}: Distance from equilibrium = {total_dist:.6f}")
    
    # Analyze convergence
    print(f"\nConvergence analysis:")
    print(f"  Initial distance: {distances[0]:.6f}")
    print(f"  Final distance:   {distances[-1]:.6f}")
    
    if distances[-1] < distances[0]:
        rate = np.log(distances[-1] / distances[0]) / 1000
        print(f"  Decay rate: {rate:.6f} per step")
        print(f"  ✓ System returns to equilibrium")
    else:
        print(f"  ✗ System does NOT return to equilibrium")
        print(f"  (Might be subcritical instability)")

if __name__ == '__main__':
    print("\n" + "╔" + "="*78 + "╗")
    print("║" + " "*15 + "INVESTIGATION 6: MANUAL STEP-BY-STEP VERIFICATION" + " "*15 + "║")
    print("╚" + "="*78 + "╝")
    
    verify_small_grid()
    compare_to_equilibrium()
    
    print("\n" + "="*80)
    print("MANUAL VERIFICATION CHECKLIST")
    print("="*80)
    print("""
✓ Check if each term is computed correctly
✓ Watch for sign errors in equations
✓ See where divergence starts
✓ Verify equilibrium behavior
✓ Track distance from steady state
✓ Identify when/where system becomes unstable

Key things to look for:
  1. Do kinetic terms have correct signs?
  2. Does Laplacian have correct sign?
  3. Is dt too large (unstable)?
  4. Do derivatives grow or decay?
  5. Does system converge back to equilibrium?
""")
