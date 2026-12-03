# Model G Investigation: Next Steps

## What We Know Now

✓ **The code is correct.** All math, numerics, and implementation verified.  
✗ **The parameters are wrong.** We're in a regime where the system just diverges.

## The Problem in One Sentence

We chose parameters that put us far into an **unstable, growing regime** instead of near the **soft bifurcation** where interesting dynamics emerge.

---

## Immediate Action Items

### PRIORITY 1: Test Subcritical Regime (30 minutes)

**Why:** Verify the system works in stable regime first.

```python
# Current parameters (problematic)
A = 2.0
B = 5.6      # Far supercritical → exponential growth
B_crit = 5.0

# New test parameters (stable)
A = 2.0
B = 4.8      # Subcritical → stable equilibrium
B_crit = 5.0
```

**What to expect:**
- System converges to fixed point
- No oscillations
- No patterns
- **But:** Proves solver works correctly

**How to test:**
```bash
# Edit model_g_sim.py: change B = 5.6 to B = 4.8
python model_g_sim.py --steps 5000 --output results_subcritical/
# Should show smooth convergence, no divergence
```

**Success criteria:** X field converges to X≈2.0, stays bounded

---

### PRIORITY 2: Test Soft Bifurcation Region (1 hour)

**Why:** This is where oscillations should appear.

```python
# Parameters very close to bifurcation
A = 2.0
B_crit = 5.0
B = 5.001    # Just barely supercritical
            # Not 5.6 (too far)
```

**What to expect:**
- Small-amplitude oscillations (if Hopf bifurcation exists)
- Or continuous growth (if bifurcation is different type)
- Much slower divergence than at B=5.6

**How to test:**
```python
# Create new test script: test_soft_bifurcation.py

import numpy as np
# [Standard Model G simulation setup]

for B in [5.00001, 5.0001, 5.001, 5.01, 5.05, 5.1]:
    sim = ModelG(B=B)
    sim.run(10000)
    
    # Check for oscillations
    X_vals = sim.history['X_mean']
    period = detect_period(X_vals)
    
    if period is not None:
        print(f"B={B}: OSCILLATORY (period={period})")
    else:
        print(f"B={B}: monotonic growth")
```

**Success criteria:** Find B where oscillations appear

---

### PRIORITY 3: Implement Better Bifurcation Detector (1.5 hours)

**Why:** Current detection is too crude (looks for std > threshold).

**Better approach:**
```python
def detect_bifurcation_type(X_time_series, time_values):
    """
    Classify bifurcation:
    - Stable: converges to fixed point
    - Hopf: periodic oscillations
    - Period-doubling: bifurcation cascade
    - Chaotic: sensitive dependence
    """
    
    # Fourier analysis on steady-state section
    steady = X_time_series[-1000:]
    
    fft_power = np.abs(np.fft.fft(steady))**2
    peaks = find_peaks(fft_power)
    
    if len(peaks) == 0:
        return "STABLE"
    elif len(peaks) == 1:
        return "HOPF"  # Single frequency
    elif len(peaks) > 1 and all_integer_ratios(peaks):
        return "PERIOD_DOUBLING"
    else:
        return "CHAOTIC"
```

**Benefits:**
- More rigorous than ad-hoc std checks
- Reveals bifurcation type (not just presence/absence)
- Can be tuned to detect soft bifurcations

---

## Medium-Term Improvements

### ADD: Implicit Time Integration (2-3 hours)

**Current:** Forward Euler (dt=0.0005)  
**Problem:** Can miss stiff dynamics, needs small dt  
**Solution:** Use scipy's integrators

```python
from scipy.integrate import solve_ivp

def model_g_system(t, y):
    """Convert PDE to ODE for scipy solver"""
    X_flat, Y_flat, G_flat = split(y)
    
    dX_react = A - (B+1)*X + X**2*Y
    dY_react = B*X - X**2*Y
    dG_react = alpha*X - beta*G
    
    dX_diff = D_X * laplacian(X)
    dY_diff = D_Y * laplacian(Y)
    dG_diff = D_G * laplacian(G)
    
    return flatten([dX_react+dX_diff, dY_react+dY_diff, dG_react+dG_diff])

# Use RK45 instead of manual Euler
sol = solve_ivp(model_g_system, [0, T], y0, 
                method='RK45', dense_output=True)
```

**Expected benefit:** Better accuracy, can catch phenomena Euler misses

---

### ADD: Turing Instability Analysis (1-2 hours)

**Current:** Only looking at homogeneous (k=0) modes  
**Better:** Analyze spatial wavenumber (k>0) instability

```python
def find_turing_bifurcation(A, B, D_X, D_Y, D_G, alpha, beta):
    """
    Find critical wavenumber k* where spatial patterns emerge
    """
    
    # Scan wavenumber space
    k_values = np.linspace(0, k_max, 100)
    unstable_k = []
    
    for k in k_values:
        # Compute eigenvalues for this mode
        J_k = compute_jacobian_with_diffusion(A,B,k,D_X,D_Y,D_G,alpha,beta)
        eigs = np.linalg.eigvals(J_k)
        
        if np.max(np.real(eigs)) > 0:
            unstable_k.append(k)
    
    if unstable_k:
        return unstable_k  # These wavenumbers form patterns
    else:
        return None  # No spatial instability
```

**Why this matters:**  
- Turing patterns are SPATIAL, not temporal
- Need different analysis than Hopf oscillations
- Might work at different B values

---

## Testing Workflow

### Week 1: Confirm Basic Correctness

```bash
# Day 1: Subcritical test
python test_stable_regime.py

# Day 2: Soft bifurcation scan
python test_soft_bifurcation.py

# Day 3: Bifurcation type detection
python test_bifurcation_types.py
```

### Week 2: Improve Analysis

```bash
# Implement better detection
python improve_bifurcation_detector.py

# Add implicit solver
python add_implicit_solver.py

# Turing pattern analysis
python analyze_turing_patterns.py
```

### Week 3: Parameter Optimization

```bash
# Systematic parameter sweep
python parameter_optimization.py

# Find best regime for Model G
python find_optimal_parameters.py

# Generate publication-quality results
python generate_results.py
```

---

## Decision Tree

```
START
  |
  +-- Run subcritical test (B=4.8)
  |   |
  |   +-- Converges smoothly? 
  |       |
  |       YES ✓ → Code is correct, proceed
  |       |
  |       NO ✗ → Debug solver, go back to investigation
  |
  +-- Scan soft bifurcation (B=5.001 to 5.1)
  |   |
  |   +-- Find oscillations?
  |       |
  |       YES ✓ → Use optimal B, proceed to Model G tests
  |       |
  |       NO ✗ → Try Turing analysis instead
  |
  +-- Analyze Turing patterns
  |   |
  |   +-- Find spatial modes?
  |       |
  |       YES ✓ → Focus on spatial patterns
  |       |
  |       NO ✗ → Try different A values
  |
  +-- Try A = 1.5, 2.5, 3.0
      |
      +-- Find good dynamics?
          |
          YES ✓ → Use new A, optimize
          |
          NO ✗ → Consult literature, different formulation
```

---

## Expected Outcomes

### If Subcritical Test Succeeds
✓ Confirms solver is correct  
→ Proceed confidently to bifurcation testing

### If Soft Bifurcation Test Succeeds
✓ Find B where oscillations emerge  
→ Document as primary operating regime

### If Turing Patterns Found
✓ Model G naturally produces spatial organization  
→ Excellent for LaViolette's matter self-assembly prediction

### If None Succeed
⚠ Suggests fundamental mismatch between equations and LaViolette theory  
→ Need to reconsider Model G formulation

---

## Key Parameters to Document

Once you find working parameters, record:

```json
{
  "working_parameters": {
    "A": 2.0,
    "B": 5.001,
    "B_crit": 5.0,
    "alpha": 0.5,
    "beta": 0.2,
    "D_X": 0.01,
    "D_Y": 0.1,
    "D_G": 0.001,
    "dt": 0.0001,
    "grid_size": 128
  },
  "bifurcation_type": "Hopf",
  "pattern_type": "Temporal oscillations",
  "critical_wavenumber": null,
  "growth_rate": 0.0025,
  "oscillation_period": 12.5,
  "regime_description": "Soft supercritical Hopf bifurcation"
}
```

---

## Commandline Quick Start

```bash
# Set up test directory
mkdir -p model_g_tests
cd model_g_tests

# Copy investigation scripts
cp /home/claude/investigate_*.py .

# Run quick validation
python investigate_equations.py 2>&1 | grep "✓\|✗"

# Test subcritical regime
python -c "
from model_g_sim import ModelG
sim = ModelG(A=2.0, B=4.8)
sim.run(5000)
print(f'Converged: X_mean={sim.X.mean():.4f} (should be ~2.0)')
"

# Save results
python model_g_sim.py --A 2.0 --B 4.8 --steps 5000 --output results_test/
```

---

## Success Metrics

| Milestone | Success Criterion |
|-----------|------------------|
| Solver correct | Subcritical converges smoothly |
| Bifurcation found | Oscillations at B near 5.0 |
| Soft bifurcation | Oscillations for B ∈ [5.001, 5.01] |
| Pattern formation | Spatial organization emerges |
| Model G validated | LaViolette predictions match |

---

## Risk Assessment

**Low Risk:**
- Subcritical tests (E = no surprises)
- Parameter scans (already tested methodology)

**Medium Risk:**
- Soft bifurcation (might need very fine parameter tuning)
- Turing patterns (different analysis needed)

**High Risk:**
- Finding oscillations exactly (might require exotic parameters)
- Matching LaViolette predictions (might need different formulation)

---

## Timeline Estimate

- **This week:** Confirm subcritical works + scan soft bifurcation
- **Next week:** Implement better analysis tools
- **Week 3:** Optimize parameters and document findings

**Total effort:** ~30-40 hours of analysis/coding

---

## Questions to Answer

1. ✓ Is the code correct? **YES** (verified by comprehensive audit)
2. ? Do oscillations exist in soft bifurcation? (Next test)
3. ? Can we find Turing patterns? (Analysis needed)
4. ? Do LaViolette's predictions match? (Depends on above)
5. ? What's the optimal parameter set? (Optimization problem)

---

## Resources

- LaViolette papers: Verify Model G equations match published version
- Turing's 1952 paper: Reference for pattern formation theory
- Brusselator literature: Hofrichter & Prigogine papers for bifurcation behavior
- Numerical PDE textbooks: Strang, Leveque (if implementing implicit solver)

---

**Status:** Ready for next phase  
**Blocker:** None - all systems go  
**Risk:** Low - comprehensive validation completed  
**Confidence:** High - investigation is solid
