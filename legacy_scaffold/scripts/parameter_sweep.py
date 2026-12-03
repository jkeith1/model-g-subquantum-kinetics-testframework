#!/usr/bin/env python3
"""
Parameter sweep for Model G simulations
Tests different criticality regimes and compares results
"""

import subprocess
import json
import numpy as np
from pathlib import Path
import itertools
from datetime import datetime

class ParameterSweep:
    """Run multiple Model G simulations with varying parameters"""
    
    def __init__(self, base_dir='sweep_results'):
        self.base_dir = Path(base_dir)
        self.base_dir.mkdir(exist_ok=True)
        self.sweep_log = []
    
    def run_simulation(self, run_id, **kwargs):
        """Execute a single simulation"""
        
        output_dir = self.base_dir / f"run_{run_id:04d}"
        output_dir.mkdir(exist_ok=True)
        
        cmd = [
            'python', 'model_g_sim.py',
            '--steps', str(kwargs.get('steps', 20000)),
            '--grid-size', str(kwargs.get('grid_size', 256)),
            '--A', str(kwargs.get('A', 2.0)),
            '--B', str(kwargs.get('B', 5.6)),
            '--alpha', str(kwargs.get('alpha', 0.5)),
            '--beta', str(kwargs.get('beta', 0.2)),
            '--D-X', str(kwargs.get('D_X', 0.01)),
            '--D-Y', str(kwargs.get('D_Y', 0.10)),
            '--D-G', str(kwargs.get('D_G', 0.001)),
            '--dt', str(kwargs.get('dt', 0.001)),
            '--output', str(output_dir),
            '--save-interval', str(kwargs.get('save_interval', 1000))
        ]
        
        print(f"\n[Run {run_id:04d}] Starting: {' '.join(cmd[-6:])}")
        
        try:
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=3600)
            
            if result.returncode == 0:
                # Load results
                results_file = output_dir / 'results.json'
                with open(results_file, 'r') as f:
                    results = json.load(f)
                
                # Extract key metrics
                metrics = {
                    'run_id': run_id,
                    'output_dir': str(output_dir),
                    'params': kwargs,
                    'X_mean_final': results['X_mean'][-1],
                    'X_max_final': results['X_max'][-1],
                    'G_mean_final': results['G_mean'][-1],
                    'G_max_final': results['G_max'][-1],
                    'criticality_final': results['criticality'][-1],
                    'X_mean_avg': np.mean(results['X_mean'][1000:]),
                    'G_mean_avg': np.mean(results['G_mean'][1000:]),
                    'criticality_avg': np.mean(results['criticality'][1000:]),
                    'status': 'success'
                }
                
                print(f"  [Success] X_mean={metrics['X_mean_final']:.4f}, "
                      f"G_max={metrics['G_max_final']:.4f}, "
                      f"criticality={metrics['criticality_final']:.6f}")
                
                self.sweep_log.append(metrics)
                return metrics
            else:
                print(f"  [Error] Simulation failed")
                print(f"  stdout: {result.stdout[:200]}")
                print(f"  stderr: {result.stderr[:200]}")
                self.sweep_log.append({'run_id': run_id, 'status': 'failed'})
                return None
        
        except subprocess.TimeoutExpired:
            print(f"  [Timeout] Simulation exceeded 1 hour")
            self.sweep_log.append({'run_id': run_id, 'status': 'timeout'})
            return None
        except Exception as e:
            print(f"  [Exception] {str(e)}")
            self.sweep_log.append({'run_id': run_id, 'status': 'exception', 'error': str(e)})
            return None
    
    def sweep_criticality_space(self):
        """
        Test different criticality regimes
        Criticality determined by: B = 1 + A²
        - B < 1+A²: Stable fixed point (subcritical)
        - B = 1+A²: Critical bifurcation (critical)
        - B > 1+A²: Oscillatory/chaotic (supercritical)
        """
        
        print("=" * 80)
        print("SWEEP 1: Criticality Space")
        print("=" * 80)
        
        A_values = [1.5, 2.0, 2.5]
        
        run_id = 0
        for A in A_values:
            # Bifurcation point
            B_critical = 1 + A**2
            
            # Test regimes around bifurcation
            B_values = [
                B_critical - 0.5,  # Subcritical
                B_critical,        # Critical
                B_critical + 0.5   # Supercritical
            ]
            
            for B in B_values:
                regime = "subcritical" if B < B_critical else ("critical" if B == B_critical else "supercritical")
                
                self.run_simulation(run_id,
                    A=A,
                    B=B,
                    alpha=0.5,
                    beta=0.2,
                    steps=20000,
                    grid_size=256
                )
                run_id += 1
    
    def sweep_diffusion_ratios(self):
        """
        Test different diffusion coefficient ratios
        LaViolette suggests slow diffusion of G is key
        """
        
        print("\n" + "=" * 80)
        print("SWEEP 2: Diffusion Ratios")
        print("=" * 80)
        
        # Base parameters (supercritical regime)
        A = 2.0
        B = 5.6
        
        # Vary G diffusion ratio
        D_G_values = [0.0001, 0.001, 0.01, 0.1]
        
        run_id = 100
        for D_G in D_G_values:
            self.run_simulation(run_id,
                A=A,
                B=B,
                alpha=0.5,
                beta=0.2,
                D_X=0.01,
                D_Y=0.10,
                D_G=D_G,  # This is the key variable
                steps=20000,
                grid_size=256
            )
            run_id += 1
    
    def sweep_coupling_strength(self):
        """
        Test different coupling strengths between G field and particle formation
        This tests the 'matter begets matter' prediction
        """
        
        print("\n" + "=" * 80)
        print("SWEEP 3: G-Field Coupling Strength")
        print("=" * 80)
        
        A = 2.0
        B = 5.6
        
        # Vary alpha (G production from X)
        alpha_values = [0.1, 0.3, 0.5, 0.8, 1.2]
        
        run_id = 200
        for alpha in alpha_values:
            self.run_simulation(run_id,
                A=A,
                B=B,
                alpha=alpha,
                beta=0.2,
                steps=20000,
                grid_size=256
            )
            run_id += 1
    
    def save_sweep_results(self):
        """Save all sweep results to JSON"""
        
        output_file = self.base_dir / 'sweep_results.json'
        with open(output_file, 'w') as f:
            json.dump(self.sweep_log, f, indent=2)
        
        # Create summary
        summary_file = self.base_dir / 'summary.txt'
        with open(summary_file, 'w') as f:
            f.write("MODEL G PARAMETER SWEEP SUMMARY\n")
            f.write("=" * 80 + "\n")
            f.write(f"Date: {datetime.now().isoformat()}\n")
            f.write(f"Total runs: {len(self.sweep_log)}\n")
            f.write(f"Successful: {sum(1 for r in self.sweep_log if r.get('status') == 'success')}\n")
            f.write(f"Failed: {sum(1 for r in self.sweep_log if r.get('status') != 'success')}\n")
            f.write("\n" + "=" * 80 + "\n")
            f.write("SUCCESSFUL RUNS:\n")
            f.write("=" * 80 + "\n")
            
            for run in sorted(self.sweep_log, key=lambda x: x.get('run_id', -1)):
                if run.get('status') == 'success':
                    params = run.get('params', {})
                    f.write(f"\nRun {run['run_id']:04d}: A={params.get('A')}, B={params.get('B')}, "
                           f"alpha={params.get('alpha')}, D_G={params.get('D_G')}\n")
                    f.write(f"  Final: X={run['X_mean_final']:.4f}, "
                           f"G_max={run['G_max_final']:.4f}, "
                           f"criticality={run['criticality_final']:.6f}\n")
                    f.write(f"  Average: X={run['X_mean_avg']:.4f}, "
                           f"G={run['G_mean_avg']:.4f}, "
                           f"criticality={run['criticality_avg']:.6f}\n")
        
        print(f"\nSweep results saved to {self.base_dir}/")
        return output_file

def main():
    sweep = ParameterSweep()
    
    # Run all sweeps
    sweep.sweep_criticality_space()
    sweep.sweep_diffusion_ratios()
    sweep.sweep_coupling_strength()
    
    # Save results
    sweep.save_sweep_results()
    
    print("\n" + "=" * 80)
    print("PARAMETER SWEEP COMPLETE")
    print("=" * 80)
    print(f"Results directory: {sweep.base_dir}")
    print("Check sweep_results.json for full data")

if __name__ == '__main__':
    main()
