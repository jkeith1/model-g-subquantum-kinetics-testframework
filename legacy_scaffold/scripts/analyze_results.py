#!/usr/bin/env python3
"""
Analysis and visualization of Model G simulation results
"""

import json
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path
import argparse

class ResultAnalyzer:
    """Analyze Model G simulation results"""
    
    def __init__(self, results_dir):
        self.results_dir = Path(results_dir)
        self.load_data()
    
    def load_data(self):
        """Load results and configuration"""
        
        results_file = self.results_dir / 'results.json'
        config_file = self.results_dir / 'config.json'
        
        with open(results_file, 'r') as f:
            self.results = json.load(f)
        
        with open(config_file, 'r') as f:
            self.config = json.load(f)
        
        # Convert to numpy arrays
        self.time = np.array(self.results['time'])
        self.X_mean = np.array(self.results['X_mean'])
        self.Y_mean = np.array(self.results['Y_mean'])
        self.G_mean = np.array(self.results['G_mean'])
        self.X_max = np.array(self.results['X_max'])
        self.G_max = np.array(self.results['G_max'])
        self.criticality = np.array(self.results['criticality'])
        
        print(f"Loaded {len(self.time)} time steps from {results_file}")
        print(f"Total simulation time: {self.time[-1]:.3f}")
    
    def compute_metrics(self):
        """Compute summary metrics"""
        
        # Skip initial transient (first 20% of simulation)
        transient_idx = len(self.time) // 5
        
        metrics = {
            'A': self.config['A'],
            'B': self.config['B'],
            'alpha': self.config.get('alpha', 'N/A'),
            'beta': self.config.get('beta', 'N/A'),
            'D_G': self.config.get('D_G', 'N/A'),
            'steps': self.config['total_steps'],
            'time_final': float(self.time[-1]),
            
            # Initial values
            'X_mean_init': float(self.X_mean[0]),
            'G_mean_init': float(self.G_mean[0]),
            'criticality_init': float(self.criticality[0]),
            
            # Final values
            'X_mean_final': float(self.X_mean[-1]),
            'X_max_final': float(self.X_max[-1]),
            'G_mean_final': float(self.G_mean[-1]),
            'G_max_final': float(self.G_max[-1]),
            'criticality_final': float(self.criticality[-1]),
            
            # Steady-state values (last 20%)
            'X_mean_ss': float(np.mean(self.X_mean[transient_idx:])),
            'X_max_ss': float(np.mean(self.X_max[transient_idx:])),
            'X_std_ss': float(np.std(self.X_max[transient_idx:])),
            'G_mean_ss': float(np.mean(self.G_mean[transient_idx:])),
            'G_max_ss': float(np.mean(self.G_max[transient_idx:])),
            'criticality_ss': float(np.mean(self.criticality[transient_idx:])),
            'criticality_std_ss': float(np.std(self.criticality[transient_idx:])),
            
            # Bifurcation point
            'A_val': self.config['A'],
            'B_crit': 1 + self.config['A']**2,
            'regime': self._classify_regime()
        }
        
        return metrics
    
    def _classify_regime(self):
        """Classify system regime based on B value"""
        
        B = self.config['B']
        A = self.config['A']
        B_crit = 1 + A**2
        
        if B < B_crit - 0.1:
            return "subcritical"
        elif abs(B - B_crit) < 0.1:
            return "critical"
        else:
            return "supercritical"
    
    def plot_time_series(self, output_file=None):
        """Plot time evolution of key variables"""
        
        fig, axes = plt.subplots(2, 2, figsize=(14, 10))
        fig.suptitle(f"Model G Time Series: A={self.config['A']}, B={self.config['B']}, "
                    f"α={self.config.get('alpha', 'N/A')}, D_G={self.config.get('D_G', 'N/A')}")
        
        # X concentration
        axes[0, 0].plot(self.time, self.X_mean, label='Mean', linewidth=2)
        axes[0, 0].fill_between(self.time, 
                               np.array(self.results['X_min']), 
                               self.X_max, 
                               alpha=0.3, label='Min-Max')
        axes[0, 0].set_ylabel('X Concentration')
        axes[0, 0].set_xlabel('Time')
        axes[0, 0].legend()
        axes[0, 0].grid(True, alpha=0.3)
        axes[0, 0].set_title('Primary Etheron Field (X)')
        
        # G field
        axes[0, 1].plot(self.time, self.G_mean, label='Mean', linewidth=2)
        axes[0, 1].plot(self.time, self.G_max, label='Max', linewidth=2, alpha=0.7)
        axes[0, 1].set_ylabel('G Field Value')
        axes[0, 1].set_xlabel('Time')
        axes[0, 1].legend()
        axes[0, 1].grid(True, alpha=0.3)
        axes[0, 1].set_title('Criticality Field (G)')
        
        # Criticality metric
        axes[1, 0].plot(self.time, self.criticality, linewidth=2, color='red')
        axes[1, 0].set_ylabel('Criticality (Var(G))')
        axes[1, 0].set_xlabel('Time')
        axes[1, 0].grid(True, alpha=0.3)
        axes[1, 0].set_title('System Criticality Over Time')
        axes[1, 0].set_yscale('log')
        
        # Phase space
        axes[1, 1].plot(self.X_mean, self.G_mean, alpha=0.7, linewidth=1)
        axes[1, 1].scatter(self.X_mean[0], self.G_mean[0], c='green', s=100, 
                          marker='o', label='Start', zorder=5)
        axes[1, 1].scatter(self.X_mean[-1], self.G_mean[-1], c='red', s=100, 
                          marker='x', label='End', zorder=5)
        axes[1, 1].set_xlabel('X Mean')
        axes[1, 1].set_ylabel('G Mean')
        axes[1, 1].legend()
        axes[1, 1].grid(True, alpha=0.3)
        axes[1, 1].set_title('Phase Space Trajectory')
        
        plt.tight_layout()
        
        if output_file:
            plt.savefig(output_file, dpi=150)
            print(f"Saved plot to {output_file}")
        else:
            plt.show()
    
    def plot_comparison(self, other_results_files, output_file=None):
        """Compare multiple simulation results"""
        
        fig, axes = plt.subplots(1, 2, figsize=(14, 5))
        fig.suptitle("Model G Comparison Across Parameter Sets")
        
        results_list = [(self.results, self.config)]
        
        for results_file in other_results_files:
            results_dir = Path(results_file).parent
            with open(results_file, 'r') as f:
                results = json.load(f)
            with open(results_dir / 'config.json', 'r') as f:
                config = json.load(f)
            results_list.append((results, config))
        
        # Plot criticality comparison
        for results, config in results_list:
            time = np.array(results['time'])
            criticality = np.array(results['criticality'])
            label = f"B={config['B']:.1f}, α={config.get('alpha', 0.5):.1f}"
            axes[0].plot(time, criticality, label=label, linewidth=2)
        
        axes[0].set_xlabel('Time')
        axes[0].set_ylabel('Criticality (Var(G))')
        axes[0].set_yscale('log')
        axes[0].legend()
        axes[0].grid(True, alpha=0.3)
        axes[0].set_title('Criticality Comparison')
        
        # Plot G_max comparison
        for results, config in results_list:
            time = np.array(results['time'])
            G_max = np.array(results['G_max'])
            label = f"B={config['B']:.1f}, α={config.get('alpha', 0.5):.1f}"
            axes[1].plot(time, G_max, label=label, linewidth=2)
        
        axes[1].set_xlabel('Time')
        axes[1].set_ylabel('G Maximum Value')
        axes[1].legend()
        axes[1].grid(True, alpha=0.3)
        axes[1].set_title('G Field Maximum Comparison')
        
        plt.tight_layout()
        
        if output_file:
            plt.savefig(output_file, dpi=150)
            print(f"Saved comparison plot to {output_file}")
        else:
            plt.show()
    
    def print_summary(self):
        """Print analysis summary"""
        
        metrics = self.compute_metrics()
        
        print("\n" + "="*80)
        print("MODEL G ANALYSIS SUMMARY")
        print("="*80)
        print(f"\nConfiguration:")
        print(f"  A = {metrics['A']}")
        print(f"  B = {metrics['B']} (B_critical = {metrics['B_crit']:.2f})")
        print(f"  Regime: {metrics['regime'].upper()}")
        print(f"  α = {metrics['alpha']}")
        print(f"  D_G = {metrics['D_G']}")
        
        print(f"\nInitial Conditions:")
        print(f"  X_mean = {metrics['X_mean_init']:.4f}")
        print(f"  G_mean = {metrics['G_mean_init']:.4f}")
        print(f"  criticality = {metrics['criticality_init']:.6f}")
        
        print(f"\nFinal State (at t={metrics['time_final']:.3f}):")
        print(f"  X_mean = {metrics['X_mean_final']:.4f}")
        print(f"  X_max = {metrics['X_max_final']:.4f}")
        print(f"  G_mean = {metrics['G_mean_final']:.4f}")
        print(f"  G_max = {metrics['G_max_final']:.4f}")
        print(f"  criticality = {metrics['criticality_final']:.6f}")
        
        print(f"\nSteady-State Values (last 20% of simulation):")
        print(f"  X_mean = {metrics['X_mean_ss']:.4f} ± {metrics['X_std_ss']:.4f}")
        print(f"  X_max (avg) = {metrics['X_max_ss']:.4f}")
        print(f"  G_mean = {metrics['G_mean_ss']:.4f}")
        print(f"  G_max (avg) = {metrics['G_max_ss']:.4f}")
        print(f"  criticality = {metrics['criticality_ss']:.6f} ± {metrics['criticality_std_ss']:.6f}")
        
        print(f"\nInterpretation:")
        if metrics['regime'] == 'subcritical':
            print("  ✗ Subcritical regime: Expect convergence to uniform steady state")
            print(f"    Actual criticality: {metrics['criticality_ss']:.6f} (should be ≈ 0)")
        elif metrics['regime'] == 'critical':
            print("  ○ Critical regime: At bifurcation point")
            print(f"    Actual criticality: {metrics['criticality_ss']:.6f}")
        else:
            print("  ✓ Supercritical regime: Expect pattern formation")
            print(f"    Actual criticality: {metrics['criticality_ss']:.6f}")
            if metrics['criticality_ss'] > 0.01:
                print("    → HIGH: Strong spatial organization detected (consistent with prediction)")
            elif metrics['criticality_ss'] > 0.001:
                print("    → MEDIUM: Some spatial variation present")
            else:
                print("    → LOW: Minimal pattern formation (inconsistent with supercritical prediction)")
        
        print("\n" + "="*80)
        
        return metrics

def main():
    parser = argparse.ArgumentParser(description='Analyze Model G simulation results')
    parser.add_argument('results_dir', help='Directory containing results.json and config.json')
    parser.add_argument('--plot', action='store_true', help='Generate plots')
    parser.add_argument('--compare', nargs='+', help='Compare with other results files')
    parser.add_argument('--output', help='Output file for plots')
    
    args = parser.parse_args()
    
    analyzer = ResultAnalyzer(args.results_dir)
    metrics = analyzer.print_summary()
    
    if args.plot:
        output_file = args.output or f"{args.results_dir}/analysis.png"
        analyzer.plot_time_series(output_file)
    
    if args.compare:
        output_file = args.output or f"{args.results_dir}/comparison.png"
        analyzer.plot_comparison(args.compare, output_file)

if __name__ == '__main__':
    main()
