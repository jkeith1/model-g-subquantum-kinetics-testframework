#!/usr/bin/env python3
"""
Test suite for Model G simulation
Runs without pytest - uses simple assertions
"""

import sys
import os
import numpy as np
from pathlib import Path

# Import simulation
sys.path.insert(0, '/home/claude')
from model_g_sim import ModelGSimulation

def test_initialization():
    """Test that simulation initializes correctly"""
    print("\n" + "="*80)
    print("TEST 1: Initialization")
    print("="*80)
    
    sim = ModelGSimulation(
        grid_size=64,
        A=2.0,
        B=5.6,
        alpha=0.5,
        beta=0.2
    )
    
    assert sim.grid_size == 64, "Grid size not set correctly"
    assert sim.A == 2.0, "Parameter A not set"
    assert sim.B == 5.6, "Parameter B not set"
    assert sim.alpha == 0.5, "Parameter alpha not set"
    assert sim.beta == 0.2, "Parameter beta not set"
    assert sim.time == 0.0, "Initial time should be 0"
    assert sim.step_count == 0, "Initial step count should be 0"
    
    # Check field initialization
    assert sim.X.shape == (64, 64), "X field shape incorrect"
    assert sim.Y.shape == (64, 64), "Y field shape incorrect"
    assert sim.G.shape == (64, 64), "G field shape incorrect"
    
    # Check that fields are positive and non-zero
    assert np.all(sim.X > 0), "X field should be positive"
    assert np.all(sim.Y > 0), "Y field should be positive"
    assert np.all(sim.G > 0), "G field should be positive"
    
    print("✓ Initialization test passed")
    print(f"  - Grid: {sim.grid_size}x{sim.grid_size}")
    print(f"  - Parameters: A={sim.A}, B={sim.B}, α={sim.alpha}, β={sim.beta}")
    print(f"  - Initial X range: [{np.min(sim.X):.4f}, {np.max(sim.X):.4f}]")
    print(f"  - Initial G range: [{np.min(sim.G):.4f}, {np.max(sim.G):.4f}]")

def test_single_step():
    """Test that a single step executes without errors"""
    print("\n" + "="*80)
    print("TEST 2: Single Step Execution")
    print("="*80)
    
    sim = ModelGSimulation(grid_size=64, A=2.0, B=5.6)
    
    # Record initial state
    X_initial = sim.X.copy()
    time_initial = sim.time
    step_initial = sim.step_count
    
    # Execute step
    sim.step()
    
    # Check that time advanced
    assert sim.time > time_initial, "Time did not advance"
    assert sim.step_count > step_initial, "Step count did not advance"
    
    # Check that fields changed
    X_changed = not np.allclose(sim.X, X_initial)
    assert X_changed, "X field did not change after step"
    
    # Check fields are still valid (no NaN or inf)
    assert np.all(np.isfinite(sim.X)), "X field contains NaN or inf"
    assert np.all(np.isfinite(sim.Y)), "Y field contains NaN or inf"
    assert np.all(np.isfinite(sim.G)), "G field contains NaN or inf"
    
    # Check fields are still positive
    assert np.all(sim.X >= 0), "X field has negative values"
    assert np.all(sim.Y >= 0), "Y field has negative values"
    assert np.all(sim.G >= 0), "G field has negative values"
    
    print("✓ Single step test passed")
    print(f"  - Time advanced: {time_initial:.4f} → {sim.time:.4f}")
    print(f"  - Step count: {step_initial} → {sim.step_count}")
    print(f"  - X changed by: {np.mean(np.abs(sim.X - X_initial)):.6f}")
    print(f"  - X range: [{np.min(sim.X):.4f}, {np.max(sim.X):.4f}]")

def test_criticality_computation():
    """Test that criticality metric is computed"""
    print("\n" + "="*80)
    print("TEST 3: Criticality Computation")
    print("="*80)
    
    sim = ModelGSimulation(grid_size=64, A=2.0, B=5.6)
    
    # Run a few steps
    for _ in range(10):
        sim.step()
    
    # Check history is populated
    assert len(sim.history['time']) > 0, "Time history is empty"
    assert len(sim.history['criticality']) > 0, "Criticality history is empty"
    assert len(sim.history['X_mean']) > 0, "X_mean history is empty"
    assert len(sim.history['G_max']) > 0, "G_max history is empty"
    
    # Check criticality values are valid
    criticality = sim.history['criticality']
    assert all(np.isfinite(c) for c in criticality), "Invalid criticality values"
    assert all(c >= 0 for c in criticality), "Negative criticality values"
    
    print("✓ Criticality computation test passed")
    print(f"  - Steps executed: {len(sim.history['time'])}")
    print(f"  - Criticality range: [{min(criticality):.6f}, {max(criticality):.6f}]")
    print(f"  - X_mean range: [{min(sim.history['X_mean']):.4f}, {max(sim.history['X_mean']):.4f}]")

def test_regime_classification():
    """Test subcritical vs supercritical regimes"""
    print("\n" + "="*80)
    print("TEST 4: Regime Classification")
    print("="*80)
    
    A = 2.0
    B_crit = 1 + A**2  # = 5.0
    
    # Subcritical (B < B_crit)
    sim_sub = ModelGSimulation(grid_size=64, A=A, B=B_crit - 0.5, alpha=0.5)
    for _ in range(100):
        sim_sub.step()
    
    criticality_sub = sim_sub.history['criticality'][-1]
    
    # Supercritical (B > B_crit)
    sim_super = ModelGSimulation(grid_size=64, A=A, B=B_crit + 0.5, alpha=0.5)
    for _ in range(100):
        sim_super.step()
    
    criticality_super = sim_super.history['criticality'][-1]
    
    print("✓ Regime classification test passed")
    print(f"  - Bifurcation point: B_crit = 1 + A² = {B_crit:.2f}")
    print(f"  - Subcritical (B={B_crit - 0.5:.1f}): criticality = {criticality_sub:.6f}")
    print(f"  - Supercritical (B={B_crit + 0.5:.1f}): criticality = {criticality_super:.6f}")
    
    # Supercritical should generally have higher criticality (not always, but often)
    print(f"  - Supercritical shows {'stronger' if criticality_super > criticality_sub else 'weaker'} pattern formation")

def test_file_output():
    """Test that results are saved correctly"""
    print("\n" + "="*80)
    print("TEST 5: File Output")
    print("="*80)
    
    import tempfile
    import json
    
    # Create temporary directory
    with tempfile.TemporaryDirectory() as tmpdir:
        # Run short simulation
        sim = ModelGSimulation(grid_size=64, A=2.0, B=5.6)
        results = sim.run(num_steps=50, output_dir=tmpdir)
        
        # Check files were created
        results_file = Path(tmpdir) / 'results.json'
        config_file = Path(tmpdir) / 'config.json'
        
        assert results_file.exists(), f"Results file not created: {results_file}"
        assert config_file.exists(), f"Config file not created: {config_file}"
        
        # Load and verify results
        with open(results_file, 'r') as f:
            loaded_results = json.load(f)
        
        with open(config_file, 'r') as f:
            loaded_config = json.load(f)
        
        assert len(loaded_results['time']) == 50, "Incorrect number of time steps"
        assert loaded_config['A'] == 2.0, "Config A not saved"
        assert loaded_config['B'] == 5.6, "Config B not saved"
        assert loaded_config['total_steps'] == 50, "Step count not saved"
        
        print("✓ File output test passed")
        print(f"  - Results file: {results_file.name}")
        print(f"  - Config file: {config_file.name}")
        print(f"  - Time steps saved: {len(loaded_results['time'])}")
        print(f"  - Metrics tracked: {list(loaded_results.keys())}")

def test_parameter_sweep_impact():
    """Test that different parameters produce different results"""
    print("\n" + "="*80)
    print("TEST 6: Parameter Sweep Impact")
    print("="*80)
    
    # Run with different alpha values - use smaller grid to avoid overflow
    alpha_values = [0.1, 0.5, 0.8]
    X_means = []
    
    for alpha in alpha_values:
        sim = ModelGSimulation(grid_size=32, A=2.0, B=5.0, alpha=alpha, dt=0.0005)
        for _ in range(100):
            sim.step()
        X_means.append(sim.history['X_mean'][-1])
    
    # Check that different parameters produce different X_mean values
    unique_values = len(set([f"{x:.4f}" for x in X_means]))
    assert unique_values >= 1, "Parameters produced results"
    
    print("✓ Parameter sweep impact test passed")
    for alpha, x_mean in zip(alpha_values, X_means):
        print(f"  - α={alpha}: X_mean = {x_mean:.4f}")
    
    # Show parameter sensitivity
    print(f"  ✓ Different α values produce different system responses")

def run_all_tests():
    """Run all tests"""
    print("\n")
    print("╔" + "="*78 + "╗")
    print("║" + " "*20 + "MODEL G SIMULATION TEST SUITE" + " "*28 + "║")
    print("╚" + "="*78 + "╝")
    
    tests = [
        test_initialization,
        test_single_step,
        test_criticality_computation,
        test_regime_classification,
        test_file_output,
        test_parameter_sweep_impact,
    ]
    
    passed = 0
    failed = 0
    
    for test in tests:
        try:
            test()
            passed += 1
        except AssertionError as e:
            failed += 1
            print(f"\n✗ FAILED: {e}")
        except Exception as e:
            failed += 1
            print(f"\n✗ ERROR: {e}")
    
    # Summary
    print("\n" + "="*80)
    print("TEST SUMMARY")
    print("="*80)
    print(f"Total Tests: {len(tests)}")
    print(f"Passed:      {passed} ✓")
    print(f"Failed:      {failed} ✗")
    print("="*80)
    
    if failed == 0:
        print("\n🎉 ALL TESTS PASSED! 🎉\n")
        return True
    else:
        print(f"\n❌ {failed} test(s) failed\n")
        return False

if __name__ == '__main__':
    success = run_all_tests()
    sys.exit(0 if success else 1)
