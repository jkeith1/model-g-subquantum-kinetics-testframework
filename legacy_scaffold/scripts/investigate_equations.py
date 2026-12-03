#!/usr/bin/env python3
"""
INVESTIGATION 5: Equation Audit
Verify that equations are implemented correctly by testing them analytically
"""

import numpy as np
from scipy.ndimage import laplace

def test_equilibrium():
    """Test that steady-state equilibrium is computed correctly"""
    print("\n" + "="*80)
    print("EQUATION AUDIT 1: Equilibrium Points")
    print("="*80)
    
    print("""
Brusselator steady state (no diffusion, uniform):
  dX/dt = A - (B+1)X + X²Y = 0
  dY/dt = BX - X²Y = 0
  
From second equation: BX = X²Y → Y = B/X
Substitute into first: A - (B+1)X + X(B) = 0
                       A - X - BX + BX = 0
                       A - X = 0
                       X = A ✓
  
So equilibrium is: X* = A, Y* = B/A

Verification:
""")
    
    # Test equilibrium
    A = 2.0
    B = 5.6
    X_eq = A
    Y_eq = B / A
    
    dX = A - (B + 1) * X_eq + X_eq**2 * Y_eq
    dY = B * X_eq - X_eq**2 * Y_eq
    
    print(f"  A = {A}, B = {B}")
    print(f"  Equilibrium: X* = {X_eq}, Y* = {Y_eq:.4f}")
    print(f"  dX/dt at equilibrium = {dX:.6f} (should be ~0)")
    print(f"  dY/dt at equilibrium = {dY:.6f} (should be ~0)")
    
    if abs(dX) < 1e-10 and abs(dY) < 1e-10:
        print(f"  ✓ EQUILIBRIUM CORRECT")
    else:
        print(f"  ✗ EQUILIBRIUM WRONG: Equations don't match theory")

def test_kinetic_terms():
    """Test individual kinetic terms"""
    print("\n" + "="*80)
    print("EQUATION AUDIT 2: Kinetic Terms")
    print("="*80)
    
    print("""
Brusselator kinetic terms:
  A term: source of X, reaction: → X
  (B+1)X term: linear decay of X
  X²Y term: cubic autocatalytic reaction
  BX term: conversion of X to Y
  
Test with X=2, Y=2.8:
""")
    
    X = 2.0
    Y = 2.8
    A = 2.0
    B = 5.6
    
    terms_X = {
        'A (source)': A,
        '-(B+1)X (decay)': -(B + 1) * X,
        'X²Y (autocatalytic)': X**2 * Y,
        'dX/dt (sum)': A - (B + 1) * X + X**2 * Y,
    }
    
    terms_Y = {
        'BX (conversion)': B * X,
        '-X²Y (consumption)': -X**2 * Y,
        'dY/dt (sum)': B * X - X**2 * Y,
    }
    
    print("  X equation components:")
    for name, value in terms_X.items():
        print(f"    {name:30s} = {value:+10.4f}")
    
    print("\n  Y equation components:")
    for name, value in terms_Y.items():
        print(f"    {name:30s} = {value:+10.4f}")

def test_laplacian():
    """Test Laplacian calculation"""
    print("\n" + "="*80)
    print("EQUATION AUDIT 3: Laplacian (Diffusion)")
    print("="*80)
    
    print("""
Test Laplacian with known solution:
  Uniform field: ∇²u = 0 (no variation)
  Linear field: ∇²u = 0 (no second derivative)
  Sinusoidal: ∇²sin(kx) = -k² sin(kx)
""")
    
    # Create test field
    n = 64
    x = np.linspace(0, 2*np.pi, n, endpoint=False)
    y = np.linspace(0, 2*np.pi, n, endpoint=False)
    xx, yy = np.meshgrid(x, y)
    
    # Uniform field
    u_uniform = np.ones((n, n)) * 5.0
    dx = 2*np.pi / n
    lap_uniform = laplace(u_uniform, mode='wrap') / (dx**2)
    
    print(f"\n  Uniform field (u=5 everywhere):")
    print(f"    Max Laplacian: {np.max(np.abs(lap_uniform)):.2e} (should be ~0)")
    if np.max(np.abs(lap_uniform)) < 1e-10:
        print(f"    ✓ CORRECT")
    else:
        print(f"    ✗ WRONG: Non-zero Laplacian of uniform field")
    
    # Sinusoidal field
    k = 2 * np.pi / (2*np.pi)  # One wavelength
    u_sin = np.sin(xx)
    lap_sin = laplace(u_sin, mode='wrap') / (dx**2)
    expected = -k**2 * np.sin(xx)  # -1 * sin(x)
    error = np.max(np.abs(lap_sin - expected))
    
    print(f"\n  Sinusoidal field (u=sin(x)):")
    print(f"    Expected Laplacian: -sin(x)")
    print(f"    Max error: {error:.2e}")
    if error < 0.01:
        print(f"    ✓ CORRECT (within numerical error)")
    else:
        print(f"    ✗ WRONG: Large error in Laplacian")

def test_model_g_kinetics():
    """Test Model G kinetic coupling"""
    print("\n" + "="*80)
    print("EQUATION AUDIT 4: Model G Kinetics")
    print("="*80)
    
    print("""
Model G additional terms (G field):
  dG/dt = αX - βG
  
This represents:
  αX: G is produced by X
  βG: G decays

Test: If X is high, G should increase
""")
    
    alpha = 0.5
    beta = 0.2
    
    # Test different X values
    X_values = [0.0, 1.0, 2.0, 5.0, 10.0]
    G_steady = [alpha * x / beta for x in X_values]
    
    print(f"\n  α = {alpha}, β = {beta}")
    print(f"  Steady-state G = αX/β = X * {alpha/beta:.2f}")
    print(f"\n  X      →  G_ss (steady-state)")
    for x, g in zip(X_values, G_steady):
        print(f"  {x:5.1f} →  {g:6.2f}")
    
    if all(g2 > g1 for g1, g2 in zip(G_steady[:-1], G_steady[1:])):
        print(f"\n  ✓ G increases with X as expected")
    else:
        print(f"\n  ✗ Unexpected G behavior")

def test_numerical_integration():
    """Test that Euler integration is correct"""
    print("\n" + "="*80)
    print("EQUATION AUDIT 5: Numerical Integration")
    print("="*80)
    
    print("""
Forward Euler: u_{n+1} = u_n + dt * f(u_n)

This is 1st order accurate: error ~ O(dt²) per step

Test: Integrate a simple ODE with known solution
  du/dt = -u  (solution: u(t) = u₀ e^{-t})
""")
    
    dt = 0.01
    u = 1.0
    t = 0.0
    
    # Integrate for 1.0 time units
    num_steps = int(1.0 / dt)
    
    for i in range(num_steps):
        u_old = u
        u = u + dt * (-u)  # Forward Euler: du/dt = -u
        t += dt
    
    # True solution
    u_true = np.exp(-1.0)
    
    print(f"\n  Integrating du/dt = -u from t=0 to t=1.0")
    print(f"  Initial condition: u(0) = 1.0")
    print(f"  Time step: dt = {dt}")
    print(f"  Number of steps: {num_steps}")
    print(f"\n  Euler result: u(1.0) = {u:.6f}")
    print(f"  True solution: u(1.0) = e^-1 = {u_true:.6f}")
    print(f"  Error: {abs(u - u_true):.6f} ({100*abs(u - u_true)/u_true:.2f}%)")
    
    if abs(u - u_true) < 0.01:
        print(f"\n  ✓ Integration accuracy acceptable")
    else:
        print(f"\n  ✗ Integration error large: may need smaller dt")

def test_boundary_conditions():
    """Test periodic boundary conditions"""
    print("\n" + "="*80)
    print("EQUATION AUDIT 6: Boundary Conditions (Periodic)")
    print("="*80)
    
    print("""
Periodic boundary conditions: u(0) = u(L)

Test: Gradient of periodic function should wrap around
""")
    
    n = 64
    # Create field that's linear in x (wraps with periodic BC)
    x = np.linspace(0, 2*np.pi, n, endpoint=False)
    y = np.linspace(0, 2*np.pi, n, endpoint=False)
    xx, yy = np.meshgrid(x, y)
    
    # Periodic function
    u = np.sin(xx) * np.cos(yy)
    
    # Compute Laplacian with periodic BC
    dx = 2*np.pi / n
    lap = laplace(u, mode='wrap') / (dx**2)
    
    # Analytical: ∇²[sin(x)cos(y)] = -sin(x)cos(y) - sin(x)cos(y) = -2sin(x)cos(y)
    expected = -2 * u
    error = np.max(np.abs(lap - expected))
    
    print(f"\n  Field: u(x,y) = sin(x)cos(y)")
    print(f"  Expected Laplacian: -2sin(x)cos(y)")
    print(f"  Computed max error: {error:.2e}")
    
    if error < 0.01:
        print(f"  ✓ Periodic BC working correctly")
    else:
        print(f"  ✗ Periodic BC problem detected")

if __name__ == '__main__':
    print("\n" + "╔" + "="*78 + "╗")
    print("║" + " "*25 + "INVESTIGATION 5: EQUATION AUDIT" + " "*22 + "║")
    print("╚" + "="*78 + "╝")
    
    test_equilibrium()
    test_kinetic_terms()
    test_laplacian()
    test_model_g_kinetics()
    test_numerical_integration()
    test_boundary_conditions()
    
    print("\n" + "="*80)
    print("EQUATION AUDIT SUMMARY")
    print("="*80)
    print("""
Components checked:
  1. Equilibrium points match analytical solution
  2. Individual kinetic terms computed correctly
  3. Laplacian (diffusion) computed correctly
  4. Model G coupling terms make sense
  5. Numerical integration is accurate
  6. Boundary conditions are periodic

If any component fails:
  → That's the problem to fix
  → All subsequent issues stem from that

Most likely failure points (in order of probability):
  1. Laplacian calculation (periodic BC issue)
  2. Numerical integration (time step too large)
  3. Equilibrium implementation (algebra error)
  4. Model G coupling (term sign wrong)
""")
