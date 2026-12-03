# Quick Start Guide - Model G Simulation

Get up and running in 5 minutes.

## 1. Build the Docker Image

```bash
docker build -t model-g:latest .
```

## 2. Run a Quick Test (Local)

```bash
# Single 5-minute supercritical simulation
python model_g_sim.py --steps 5000 --output ./test_results

# Check results
ls -la test_results/
cat test_results/config.json
```

## 3. Analyze Results

```bash
python analyze_results.py test_results/ --plot
# Creates test_results/analysis.png
```

## 4. Deploy to Kubernetes

```bash
# Load image into your K8s cluster (if using local registry)
kind load docker-image model-g:latest

# Deploy
kubectl apply -f k8s-model-g-job.yaml

# Monitor
kubectl get jobs -n model-g
kubectl logs -n model-g job/model-g-single -f

# Retrieve results
kubectl cp model-g/model-g-single-xxxxx:/results ./results
```

## Testing LaViolette's Predictions

### Test 1: Does Pattern Formation Occur in Supercritical Regime?

```bash
# Run in supercritical regime (B > 1 + A²)
python model_g_sim.py \
  --A 2.0 \
  --B 5.6 \
  --alpha 0.5 \
  --steps 20000 \
  --output ./supercritical

python analyze_results.py ./supercritical/ --plot

# WHAT TO LOOK FOR:
# - criticality should INCREASE (not stay near zero)
# - G_max should reach > 0.2
# - Spatial patterns should emerge
```

### Test 2: Compare Subcritical vs Supercritical

```bash
# Subcritical (B < 1+A²)
python model_g_sim.py --A 2.0 --B 4.5 --alpha 0.5 --steps 10000 --output ./sub

# Critical (B = 1+A²)  
python model_g_sim.py --A 2.0 --B 5.0 --alpha 0.5 --steps 10000 --output ./crit

# Supercritical (B > 1+A²)
python model_g_sim.py --A 2.0 --B 5.6 --alpha 0.5 --steps 10000 --output ./super

# Compare
python analyze_results.py ./sub/ --compare ./crit/results.json ./super/results.json
```

### Test 3: Does Coupling Strength (α) Matter?

```bash
# Run with different α values
for alpha in 0.1 0.5 1.0; do
  python model_g_sim.py \
    --A 2.0 --B 5.6 \
    --alpha $alpha \
    --steps 10000 \
    --output ./alpha_$alpha
done

# Compare results
python analyze_results.py ./alpha_0.5/ \
  --compare ./alpha_0.1/results.json ./alpha_1.0/results.json

# EXPECTATION: Higher α → stronger pattern formation
```

### Test 4: Does Slow G-Field Diffusion Matter?

```bash
# Test different D_G values
for dg in 0.0001 0.001 0.01 0.1; do
  python model_g_sim.py \
    --A 2.0 --B 5.6 \
    --alpha 0.5 \
    --D-G $dg \
    --steps 10000 \
    --output ./D_G_${dg}
done

# Compare
python analyze_results.py ./D_G_0.001/ \
  --compare ./D_G_0.0001/results.json ./D_G_0.01/results.json ./D_G_0.1/results.json

# EXPECTATION: Moderate D_G (0.001) should maximize criticality
```

## Interpreting Results

### Key Metric: "Criticality"

Criticality = spatial variance of G field

- **< 0.001**: No pattern → suggests subcritical regime (✗ if you expected supercritical)
- **0.001-0.01**: Emerging patterns → bifurcation region (○)
- **> 0.01**: Strong patterns → supercritical regime (✓ if prediction is correct)

### What We're Looking For

LaViolette predicts that in supercritical regimes, Model G should show:

1. **Spontaneous spatial organization** → Look for G field to develop non-uniform structure
2. **Self-reinforcing peaks** → X and G concentrations should form stable "hot spots"
3. **Matter production** → Total mass (∫X dV) should increase (if criticality permits)
4. **Particle-like objects** → Connected regions of high X concentration

## Full Parameter Sweep (For Kubernetes)

Run all test combinations in parallel:

```bash
# Deploy parameter sweep job
kubectl apply -f k8s-model-g-job.yaml

# Monitor progress
watch kubectl get pods -n model-g

# When complete, retrieve all results
mkdir -p results_sweep
for pod in $(kubectl get pods -n model-g -o name); do
  kubectl cp $pod:/results results_sweep/$(echo $pod | cut -d/ -f2)
done

# Analyze all runs
for dir in results_sweep/*/; do
  python analyze_results.py "$dir"
done
```

## Hypothesis Testing

### If pattern formation occurs:

**Prediction 1 SUPPORTED**: Turing instability + reaction-diffusion can explain particle-like structures

**Next step**: Identify localized "solitons" and measure their properties
```bash
python analyze_results.py ./supercritical/ --extract-solitons
```

### If no pattern formation:

**Prediction 1 NOT SUPPORTED**: Model G parameters don't match LaViolette's implied values

**Next step**: Search parameter space more extensively
```bash
python parameter_sweep.py
```

## Cleanup

```bash
# Remove K8s resources
kubectl delete namespace model-g

# Remove local results
rm -rf test_results/ supercritical/ sub/ crit/ super/
```

## Troubleshooting

**Simulation too slow**
- Reduce `--grid-size` to 128
- Increase `--dt` to 0.002 (but watch for instability)

**Pattern not forming**
- Verify B > 1+A² (check regime classification in output)
- Try A=1.5, B=3.5 or A=2.5, B=7.5
- Increase alpha to 1.0-1.5

**Results look wrong/NaN**
- Decrease dt to 0.0005
- Reduce alpha to 0.1
- Verify diffusion coefficients are positive

---

**Remember**: Success here means the *mathematics* of Model G produces organized patterns—not that the theory is correct about the physical universe.
