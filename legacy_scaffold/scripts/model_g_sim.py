#!/usr/bin/env python3
"""
Model G Subquantum Kinetics Simulation
Based on the three-variable reaction-diffusion Brusselator model
used by Paul LaViolette in Subquantum Kinetics
"""

import numpy as np
from scipy.ndimage import laplace
import json
import argparse
from pathlib import Path
from datetime import datetime
import sys

class ModelGSimulation:
    """
    Model G: Three-variable reaction-diffusion system
    Variables:
    - X: Primary etheron density
    - Y: Autocatalytic species
    - G: System criticality variable
    """
    
    def __init__(self, 
                 grid_size=256,
                 domain_size=1.0,
                 A=2.0,           # Feed parameter
                 B=5.6,            # Autocatalytic parameter
                 alpha=0.5,        # G production from X
                 beta=0.2,         # G decay
                 D_X=0.01,         # X diffusion coefficient
                 D_Y=0.10,         # Y diffusion coefficient
                 D_G=0.001,        # G diffusion coefficient (slow)
                 dt=0.001):        # Time step
        
        self.grid_size = grid_size
        self.domain_size = domain_size
        self.dx = domain_size / grid_size
        self.dt = dt
        
        # Parameters
        self.A = A
        self.B = B
        self.alpha = alpha
        self.beta = beta
        
        # Diffusion coefficients
        self.D_X = D_X
        self.D_Y = D_Y
        self.D_G = D_G
        
        # State fields
        self.X = np.ones((grid_size, grid_size)) * A
        self.Y = np.ones((grid_size, grid_size)) * B / A
        self.G = np.ones((grid_size, grid_size)) * 0.1
        
        # Add perturbation to seed patterns
        center = grid_size // 2
        radius = 20
        y_grid, x_grid = np.ogrid[:grid_size, :grid_size]
        mask = (x_grid - center)**2 + (y_grid - center)**2 <= radius**2
        self.X[mask] += 0.5
        self.Y[mask] += 0.2
        self.G[mask] += 0.1
        
        self.time = 0.0
        self.step_count = 0
        self.history = {
            'time': [],
            'X_mean': [],
            'Y_mean': [],
            'G_mean': [],
            'X_max': [],
            'X_min': [],
            'G_max': [],
            'criticality': []
        }
    
    def laplacian(self, field):
        """Compute 2D Laplacian with periodic boundary conditions"""
        return laplace(field, mode='wrap') / (self.dx ** 2)
    
    def model_g_kinetics(self, X, Y, G):
        """
        Model G reaction kinetics (Brusselator + G coupling)
        
        dX/dt = A - (B+1)X + X²Y + diffusion
        dY/dt = BX - X²Y + diffusion
        dG/dt = α*X - β*G + diffusion
        """
        
        dX_react = self.A - (self.B + 1) * X + X**2 * Y
        dY_react = self.B * X - X**2 * Y
        dG_react = self.alpha * X - self.beta * G
        
        return dX_react, dY_react, dG_react
    
    def step(self):
        """Single time step integration using forward Euler"""
        
        # Get reaction terms
        dX_react, dY_react, dG_react = self.model_g_kinetics(self.X, self.Y, self.G)
        
        # Get diffusion terms (Laplacian)
        dX_diff = self.D_X * self.laplacian(self.X)
        dY_diff = self.D_Y * self.laplacian(self.Y)
        dG_diff = self.D_G * self.laplacian(self.G)
        
        # Update state
        self.X = self.X + self.dt * (dX_react + dX_diff)
        self.Y = self.Y + self.dt * (dY_react + dY_diff)
        self.G = self.G + self.dt * (dG_react + dG_diff)
        
        # Clamp negative values (physical constraint)
        self.X = np.maximum(self.X, 0)
        self.Y = np.maximum(self.Y, 0)
        self.G = np.maximum(self.G, 0)
        
        self.time += self.dt
        self.step_count += 1
        
        # Record statistics
        self.history['time'].append(self.time)
        self.history['X_mean'].append(float(np.mean(self.X)))
        self.history['Y_mean'].append(float(np.mean(self.Y)))
        self.history['G_mean'].append(float(np.mean(self.G)))
        self.history['X_max'].append(float(np.max(self.X)))
        self.history['X_min'].append(float(np.min(self.X)))
        self.history['G_max'].append(float(np.max(self.G)))
        
        # Criticality measure: G field spatial variance
        criticality = float(np.var(self.G))
        self.history['criticality'].append(criticality)
    
    def run(self, num_steps, save_interval=None, output_dir='results'):
        """Run simulation for specified number of steps"""
        
        Path(output_dir).mkdir(exist_ok=True)
        
        print(f"Starting Model G simulation")
        print(f"  Grid: {self.grid_size}x{self.grid_size}")
        print(f"  Parameters: A={self.A}, B={self.B}, alpha={self.alpha}, beta={self.beta}")
        print(f"  Diffusion: D_X={self.D_X}, D_Y={self.D_Y}, D_G={self.D_G}")
        print(f"  Steps: {num_steps}, dt={self.dt}")
        
        for step in range(num_steps):
            self.step()
            
            if (step + 1) % 100 == 0:
                print(f"  Step {step + 1}/{num_steps}: "
                      f"t={self.time:.3f}, "
                      f"X={self.history['X_mean'][-1]:.4f}, "
                      f"G_max={self.history['G_max'][-1]:.4f}, "
                      f"criticality={self.history['criticality'][-1]:.6f}")
            
            if save_interval and (step + 1) % save_interval == 0:
                self.save_state(output_dir, step + 1)
        
        self.save_results(output_dir)
        return self.history
    
    def save_state(self, output_dir, step):
        """Save current field state"""
        state_file = f"{output_dir}/state_step_{step:06d}.npz"
        np.savez_compressed(state_file, X=self.X, Y=self.Y, G=self.G, time=self.time)
    
    def save_results(self, output_dir):
        """Save simulation results"""
        results_file = f"{output_dir}/results.json"
        with open(results_file, 'w') as f:
            json.dump(self.history, f, indent=2)
        
        config_file = f"{output_dir}/config.json"
        config = {
            'grid_size': self.grid_size,
            'domain_size': self.domain_size,
            'A': self.A,
            'B': self.B,
            'alpha': self.alpha,
            'beta': self.beta,
            'D_X': self.D_X,
            'D_Y': self.D_Y,
            'D_G': self.D_G,
            'dt': self.dt,
            'total_steps': self.step_count,
            'total_time': self.time,
            'timestamp': datetime.now().isoformat()
        }
        with open(config_file, 'w') as f:
            json.dump(config, f, indent=2)
        
        print(f"\nResults saved to {output_dir}/")

def main():
    parser = argparse.ArgumentParser(description='Model G Subquantum Kinetics Simulation')
    parser.add_argument('--grid-size', type=int, default=256, help='Grid size')
    parser.add_argument('--steps', type=int, default=10000, help='Number of steps')
    parser.add_argument('--A', type=float, default=2.0, help='Feed parameter A')
    parser.add_argument('--B', type=float, default=5.6, help='Autocatalytic parameter B')
    parser.add_argument('--alpha', type=float, default=0.5, help='G production rate')
    parser.add_argument('--beta', type=float, default=0.2, help='G decay rate')
    parser.add_argument('--D-X', type=float, default=0.01, help='X diffusion coefficient')
    parser.add_argument('--D-Y', type=float, default=0.10, help='Y diffusion coefficient')
    parser.add_argument('--D-G', type=float, default=0.001, help='G diffusion coefficient')
    parser.add_argument('--dt', type=float, default=0.001, help='Time step')
    parser.add_argument('--output', type=str, default='results', help='Output directory')
    parser.add_argument('--save-interval', type=int, default=500, help='Save state every N steps')
    
    args = parser.parse_args()
    
    sim = ModelGSimulation(
        grid_size=args.grid_size,
        A=args.A,
        B=args.B,
        alpha=args.alpha,
        beta=args.beta,
        D_X=args.D_X,
        D_Y=args.D_Y,
        D_G=args.D_G,
        dt=args.dt
    )
    
    sim.run(args.steps, save_interval=args.save_interval, output_dir=args.output)

if __name__ == '__main__':
    main()
