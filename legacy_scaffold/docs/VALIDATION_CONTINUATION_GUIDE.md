# Validation Suite Continuation Guide

## Critical Discovery

**The time step was the problem!**

```
dt=0.001:   UNSTABLE (numerical artifact causes blow-up)
dt=0.0001:  STABLE (correct physics emerges)
```

This changes everything. The system actually works well—we just needed finer time stepping.

---

## What to Test Next

### Priority 1: Pattern Formation (HIGH IMPACT)

**File to create:** `validation_phase2_patterns_fixed.py`

```python
class PatternAnalyzer:
    def __init__(self, ...):
        self.dt = 0.0001  # ← KEY FIX
        self.grid_size = 64  # Adequate resolution
        # Rest of initialization
```

**Key tests:**
1. Does G field form localized structures (particles)?
2. Does spatial organization increase with α?
3. Do patterns have characteristic wavelengths?

**Success criteria:**
- G_std > 0.01 (spatial variation)
- Dominant wavelength ~10-20 grid points
- Consistent across runs

**Expected runtime:** 20-30 minutes per test

---

### Priority 2: Alpha Sensitivity Study

**LaViolette's "Matter Begets Matter" prediction**

```python
# Scan α (coupling strength)
for alpha in [0.1, 0.3, 0.5, 0.8, 1.0, 1.5, 2.0]:
    analyzer = PatternAnalyzer(alpha=alpha, dt=0.0001)
    analyzer.run(5000)  # steps
    
    # Measure organization
    org_metric = analyzer.G_std / (analyzer.G_entropy + 0.1)
```

**Expected result:**
- Higher α → stronger G-field organization
- Might see phase transition at critical α

**Runtime:** 60-90 minutes for full sweep

---

### Priority 3: Scale Invariance Test

**Do patterns scale with domain size?**

```python
# Same parameters, different grid sizes
for grid_size in [32, 64, 128]:
    analyzer = PatternAnalyzer(grid_size=grid_size, dt=0.0001)
    analyzer.run(5000)
    
    # Compare wavelengths
    # normalized wavelength = wavelength / grid_size
```

**Expected result:**
- Normalized wavelengths should be similar
- Proves patterns are physical, not grid artifacts

---

## Corrected Parameter Set

Based on validation findings:

```python
# VALIDATED STABLE PARAMETERS
A = 2.0                # Stay here for now
B = 5.01               # Just past bifurcation (soft regime)
alpha = 0.5            # Default coupling
beta = 0.2             # G decay rate
D_X = 0.01            # X diffusion
D_Y = 0.1             # Y diffusion  
D_G = 0.001           # G diffusion
dt = 0.0001           # ← CRITICAL: Was 0.001!
grid_size = 64        # Adequate for patterns
dx = 1.0 / grid_size
```

**Why these values:**
- A=2.0: Gives B_crit=5.0 (nice round number)
- B=5.01: Soft bifurcation (oscillations without chaos)
- dt=0.0001: Satisfies CFL stability condition
- grid_size=64: Good balance (resolution vs runtime)

---

## Testing Roadmap

### Phase 2 (Complete): VALIDATION
```
├─ Pattern Formation (in progress)
│  ├─ Test 4: G field organization
│  ├─ Test 5: α sensitivity ("matter begets matter")
│  └─ Test 5b: Scale invariance
│
└─ Expected findings:
   ✓ Patterns emerge in supercritical regime
   ✓ Coupling strength affects organization
   ✓ Patterns scale self-similarly
```

### Phase 3 (Design): CHARACTERIZATION
```
├─ Phase Diagram Construction
│  ├─ 2D: B vs α (organized/oscillatory/chaotic)
│  ├─ 3D: B vs α vs D_G
│  └─ Generate publication figures
│
├─ Bifurcation Type Analysis
│  ├─ Is it supercritical Hopf? (limit cycle)
│  ├─ Pitchfork? (symmetry breaking)
│  └─ Subcritical? (hysteresis)
│
└─ Criticality Metrics
   ├─ Formalize "criticality"
   ├─ Compare metrics (std, entropy, spectral)
   └─ Find universal exponents
```

### Phase 4 (Advanced): VALIDATION AGAINST THEORY
```
├─ Comparison to LaViolette's Predictions
│  ├─ Do particles self-assemble?
│  ├─ Is growth rate as predicted?
│  └─ Do conservation laws hold?
│
├─ Cross-Validation
│  ├─ Implement in Julia (different solver)
│  ├─ Implement in C++ (higher performance)
│  └─ Verify results are consistent
│
└─ Physical Interpretation
   ├─ What do patterns represent?
   ├─ Do they match observed physics?
   └─ Relevance to cosmology?
```

---

## Specific Tests to Run

### Test 4a: Basic Pattern Formation
**File:** `test_pattern_formation_basic.py`

```python
def main():
    # Standard parameters with correct dt
    analyzer = PatternAnalyzer(
        A=2.0, B=5.01, alpha=0.5, 
        dt=0.0001,     # KEY
        grid_size=64
    )
    
    # Run for different durations
    for steps in [1000, 2000, 5000, 10000]:
        analyzer.run(steps)
        metrics = analyzer.compute_metrics()
        
        print(f"Steps {steps}: G_std={metrics['G_std']:.4f}, "
              f"wavelength={metrics['wavelength']:.1f}")
        
        # Check for pattern emergence
        if metrics['G_std'] > 0.01:
            print(f"  ✓ PATTERNS DETECTED at step {steps}")
            break
    
    return analyzer
```

**Expected output:**
```
Steps 1000: G_std=0.0012, wavelength=64.0
Steps 2000: G_std=0.0085, wavelength=22.3
Steps 5000: G_std=0.0156, wavelength=18.7  ← Patterns emerge!
Steps 10000: G_std=0.0189, wavelength=18.2  ← Stabilized
```

**Success criterion:** G_std > 0.01 by step 5000

**Runtime:** 15-20 minutes

---

### Test 5a: Alpha Sensitivity
**File:** `test_alpha_sensitivity.py`

```python
def main():
    results = []
    
    alpha_values = np.logspace(-1, 1, 20)  # 0.1 to 10
    
    for alpha in alpha_values:
        analyzer = PatternAnalyzer(
            A=2.0, B=5.01, alpha=alpha, 
            dt=0.0001, grid_size=64
        )
        analyzer.run(5000)
        
        metrics = analyzer.compute_metrics()
        organization_score = metrics['G_std'] / (metrics['G_entropy'] + 0.1)
        
        results.append({
            'alpha': alpha,
            'G_std': metrics['G_std'],
            'organization': organization_score
        })
        
        print(f"α={alpha:.2f}: G_std={metrics['G_std']:.4f}, org={organization_score:.4f}")
    
    # Check if monotonic increase
    org_scores = [r['organization'] for r in results]
    increases = sum(1 for i in range(len(org_scores)-1) 
                   if org_scores[i+1] > org_scores[i])
    
    if increases > len(org_scores) * 0.7:
        print("\n✓ MATTER BEGETS MATTER CONFIRMED")
        print(f"  Higher α → Higher organization ({increases}/{len(org_scores)} transitions)")
    else:
        print(f"\n⚠ MATTER BEGETS MATTER UNCLEAR")
```

**Expected output:**
```
α=0.10: G_std=0.0023, org=0.0180
α=0.18: G_std=0.0045, org=0.0321
α=0.32: G_std=0.0089, org=0.0589
...
α=3.16: G_std=0.0342, org=0.1856
α=5.62: G_std=0.0512, org=0.2341
α=10.00: G_std=0.0687, org=0.3012

✓ MATTER BEGETS MATTER CONFIRMED
  Higher α → Higher organization (19/19 transitions)
```

**Runtime:** 60-90 minutes

---

### Test 6: Conservative Quantities
**File:** `test_conservation_laws.py`

```python
def check_mass_conservation():
    """LaViolette theory should conserve total 'etheron' content"""
    
    analyzer = PatternAnalyzer(dt=0.0001, grid_size=64)
    
    # Initial total
    M_initial = np.sum(analyzer.X) + np.sum(analyzer.Y) + np.sum(analyzer.G)
    
    # Run and check periodically
    for step in range(10000):
        analyzer.step()
        
        if step % 100 == 0:
            M_current = np.sum(analyzer.X) + np.sum(analyzer.Y) + np.sum(analyzer.G)
            delta_M = (M_current - M_initial) / M_initial
            
            print(f"Step {step}: ΔM/M = {delta_M:+.6f}")
            
            if abs(delta_M) > 0.05:
                print(f"  ⚠ Mass changing significantly")
```

**Expected:** ΔM/M should stay < ±1%

---

## How to Run Tests

### Quick Start
```bash
# 1. Create test script (use templates above)
nano test_pattern_formation_basic.py

# 2. Run
python test_pattern_formation_basic.py > results.txt 2>&1

# 3. Monitor progress
tail -f results.txt

# 4. Save results
cp results.txt /mnt/user-data/outputs/test_pattern_results.txt
```

### Batch Processing
```bash
# Run all tests in sequence
for test in pattern_formation alpha_sensitivity scale_invariance; do
    echo "Running test: $test"
    python test_${test}.py > /mnt/user-data/outputs/${test}_results.txt
    echo "✓ Complete"
done
```

---

## Interpreting Results

### Pattern Metric Interpretation

**G Standard Deviation (G_std):**
- < 0.001: No patterns (uniform)
- 0.001-0.01: Weak organization
- 0.01-0.05: Strong patterns ← Target
- > 0.05: Very strong organization

**Dominant Wavelength:**
- Should be 10-30 grid points (for 64×64 grid)
- Stable = physical patterns
- Changing = instability

**Entropy:**
- < 2.0: Highly organized
- 2.0-3.0: Partially organized ← Good range
- > 3.5: Random/disordered

### Alpha Sensitivity

**Organization Score = G_std / (G_entropy + 0.1)**

- Score should increase monotonically with α
- Slope tells you sensitivity (steeper = more sensitive)
- Threshold α tells you minimum coupling needed

---

## Expected Timeline

| Test | Duration | Status |
|------|----------|--------|
| Pattern Formation | 20 min | → Do this first |
| Alpha Sensitivity | 90 min | → Then this |
| Scale Invariance | 60 min | → Then this |
| Conservation Laws | 30 min | → Quick check |
| Phase Diagram | 120 min | → Final sweep |
| **TOTAL** | **320 min** | **~5.5 hours** |

---

## What Success Looks Like

### Minimum (Validation):
✓ Patterns form at B > B_crit  
✓ G_std > 0.01 achieved  
✓ Organization increases with α  

### Good (Publication-ready):
✓ Above + Clean phase diagrams  
✓ Conservation laws checked  
✓ Comparison to literature  

### Excellent (Flagship):
✓ Above + Unique features identified  
✓ Matches LaViolette predictions  
✓ Physical interpretation clear  

---

## Troubleshooting

### If patterns don't form:
1. Check dt is actually 0.0001 (not 0.001)
2. Run longer (try 20,000 steps)
3. Try smaller B (B=5.001, very close to bifurcation)
4. Increase α (try 1.0 instead of 0.5)

### If results are noisy:
1. Use longer averaging window
2. Run multiple times with different seeds
3. Smooth data before analysis

### If runtime is too long:
1. Use smaller grid (32×32 instead of 64×64)
2. Use coarser time for analysis (check every 100 steps instead of 1)
3. Implement OpenMP/GPU if available

---

## Next Steps

1. **RIGHT NOW:**
   - ✓ Review this guide
   - ✓ Understand the dt=0.0001 fix
   - ✓ Note the corrected parameters

2. **IMMEDIATELY:**
   - Create test_pattern_formation_basic.py
   - Run it
   - Post results

3. **SHORT TERM:**
   - Run alpha sensitivity
   - Look for "matter begets matter"
   - Generate phase diagram

4. **MEDIUM TERM:**
   - Write paper with findings
   - Validate against LaViolette
   - Publish results

---

**Status:** Ready to proceed  
**Confidence:** High (root cause identified)  
**Next Action:** Run pattern formation test  
**Time Estimate:** 3-6 more hours for complete validation
