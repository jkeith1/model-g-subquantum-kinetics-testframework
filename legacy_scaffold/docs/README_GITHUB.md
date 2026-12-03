# Model G: Computational Implementation of Subquantum Kinetics

[![Python 3.9+](https://img.shields.io/badge/python-3.9+-blue.svg)](https://www.python.org/downloads/)
[![Docker](https://img.shields.io/badge/Docker-Ready-2496ED?logo=docker)](https://www.docker.com/)
[![Kubernetes](https://img.shields.io/badge/Kubernetes-Compatible-326CE5?logo=kubernetes)](https://kubernetes.io/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Tests](https://img.shields.io/badge/tests-passing-brightgreen)]()

A containerized, scalable simulation of Paul LaViolette's Model G reaction-diffusion equations for testing Subquantum Kinetics theory predictions.

## Overview

This project implements a three-variable reaction-diffusion system (Model G) that extends the classical Brusselator model to include a "criticality field" (G). According to Subquantum Kinetics theory, this mathematical framework should predict the emergence of particle-like structures and other observable physical phenomena.

**Model G Governing Equations:**

```
∂X/∂t = D_X∇²X + A - (B+1)X + X²Y
∂Y/∂t = D_Y∇²Y + BX - X²Y  
∂G/∂t = D_G∇²G + αX - βG
```

Where:
- **X** = Primary etheron (subquantum particle) density
- **Y** = Autocatalytic intermediate species
- **G** = System criticality field
- **A, B** = Brusselator feed/autocatalytic parameters
- **α, β** = G-field coupling coefficients
- **D_X, D_Y, D_G** = Diffusion coefficients

## Quick Start

### Local Run (< 1 minute)

```bash
git clone https://github.com/yourusername/model-g.git
cd model-g

# Install dependencies
pip install -r requirements.txt

# Run simulation
python -m model_g.sim --steps 5000 --output results/

# Analyze results
python -m model_g.analyze results/
```

### Docker Run

```bash
docker build -t model-g:latest .

docker run -v $(pwd)/results:/results model-g:latest \
  --steps 20000 \
  --A 2.0 --B 5.6 \
  --alpha 0.5 --beta 0.2
```

### Kubernetes Deployment

```bash
kubectl apply -f deploy/k8s-job.yaml
kubectl logs -n model-g job/model-g-single -f
kubectl cp model-g/model-g-single-xxxxx:/results ./results
```

## Testing LaViolette's Predictions

This project systematically tests four key predictions:

### 1. **Criticality-Dependent Behavior**
Predicts pattern formation at bifurcation point B = 1 + A²

```bash
python -m model_g.sweep --sweep criticality
# Tests: B values across subcritical → critical → supercritical regimes
```

**Expected Result**: Criticality metric jumps in supercritical regime

### 2. **"Matter Begets Matter"**
Predicts self-reinforcing particle formation through α coupling

```bash
python -m model_g.sweep --sweep coupling
# Tests: α ∈ [0.1, 0.5, 1.0, 1.2]
```

**Expected Result**: Higher α → stronger pattern formation

### 3. **Diffusion Hierarchy**
Predicts slow G-diffusion is critical for particle formation

```bash
python -m model_g.sweep --sweep diffusion
# Tests: D_G ∈ [0.0001, 0.001, 0.01, 0.1]
```

**Expected Result**: Moderate D_G (0.001) maximizes pattern stability

### 4. **Symmetry Breaking & Turing Patterns**
Predicts spontaneous emergence of localized structures

```bash
python -m model_g.sweep --sweep patterns
# Long simulations in supercritical regime
# Analyzes spatial patterns and soliton formation
```

**Expected Result**: Emergence of stable peaks in X and G fields

## Project Structure

```
model-g/
├── README.md                    # This file
├── QUICKSTART.md               # 5-minute getting started guide
├── CONTRIBUTING.md             # How to contribute
├── LICENSE                     # MIT License
├── setup.py                    # Python package setup
├── requirements.txt            # Dependencies
├── Dockerfile                  # Container configuration
│
├── model_g/                    # Main package
│   ├── __init__.py
│   ├── sim.py                 # Core simulation engine
│   ├── sweep.py               # Parameter sweep orchestration
│   ├── analyze.py             # Results analysis
│   └── utils.py               # Utility functions
│
├── deploy/                     # Deployment files
│   ├── k8s-job.yaml           # Kubernetes Job manifests
│   ├── k8s-deployment.yaml    # Kubernetes Deployment (long-running)
│   ├── docker-compose.yml     # Local multi-container setup
│   └── Dockerfile.multi        # Multi-stage Dockerfile
│
├── tests/                      # Test suite
│   ├── test_sim.py            # Simulation tests
│   ├── test_sweep.py          # Sweep tests
│   ├── test_analyze.py        # Analysis tests
│   └── fixtures/              # Test data
│
├── examples/                   # Example scripts and notebooks
│   ├── basic_simulation.py     # Simple example
│   ├── parameter_sweep.py      # Full sweep example
│   ├── analysis.ipynb          # Jupyter notebook
│   └── visualization.py        # Advanced plotting
│
├── docs/                       # Documentation
│   ├── theory.md              # Mathematical background
│   ├── parameters.md          # Parameter guide
│   ├── predictions.md         # Detailed prediction descriptions
│   ├── results.md             # How to interpret results
│   └── api.md                 # Python API documentation
│
└── .github/
    ├── workflows/
    │   ├── tests.yml          # CI/CD pipeline
    │   └── release.yml        # Release automation
    └── ISSUE_TEMPLATE/        # Issue templates
```

## Installation

### From PyPI (when published)

```bash
pip install model-g
```

### From Source

```bash
git clone https://github.com/yourusername/model-g.git
cd model-g
pip install -e .
```

### Development Setup

```bash
git clone https://github.com/yourusername/model-g.git
cd model-g
pip install -e ".[dev]"
pre-commit install
```

## Usage

### Python API

```python
from model_g import ModelGSimulation

# Create simulation
sim = ModelGSimulation(
    grid_size=256,
    A=2.0,
    B=5.6,
    alpha=0.5,
    beta=0.2,
    D_X=0.01,
    D_Y=0.10,
    D_G=0.001
)

# Run simulation
results = sim.run(num_steps=20000, output_dir='results/')

# Access results
print(f"Final criticality: {results['criticality'][-1]}")
```

### Command Line

```bash
# Single simulation
python -m model_g.sim \
  --steps 20000 \
  --A 2.0 --B 5.6 \
  --alpha 0.5 --beta 0.2 \
  --output results/

# Analyze results
python -m model_g.analyze results/ --plot

# Parameter sweep (all regimes)
python -m model_g.sweep \
  --sweep criticality \
  --output sweep_results/

# Custom parameter sweep
python -m model_g.sweep \
  --params A=2.0 B=4.0,5.0,6.0 alpha=0.5,1.0 \
  --steps 10000 \
  --output sweep_results/
```

## Key Metrics

The simulation tracks these key metrics to test LaViolette's predictions:

| Metric | Interpretation |
|--------|-----------------|
| **criticality** | Spatial variance of G field. High = pattern formation |
| **X_mean** | Average particle density. Indicator of matter concentration |
| **G_max** | Peak criticality value. Shows strength of self-organization |
| **soliton_count** | Number of localized peaks. Indicates particle-like structures |
| **pattern_wavelength** | Characteristic spatial scale. Tests Turing predictions |

### Criticality Thresholds

- **< 0.001**: Subcritical regime, uniform field (no pattern)
- **0.001-0.01**: Critical bifurcation, pattern emergence
- **> 0.01**: Supercritical regime, strong self-organization ✓

## Testing

Run the full test suite:

```bash
pytest tests/ -v

# Run specific test class
pytest tests/test_sim.py::TestModelGSimulation -v

# Run with coverage
pytest tests/ --cov=model_g --cov-report=html
```

Test categories:
- **unit tests**: Core simulation logic
- **integration tests**: Full simulation pipelines  
- **convergence tests**: Numerical stability
- **prediction tests**: Actual LaViolette predictions

## Docker

### Build

```bash
docker build -t model-g:latest .
docker tag model-g:latest yourusername/model-g:v1.0
docker push yourusername/model-g:v1.0
```

### Run

```bash
# Interactive
docker run -it -v $(pwd)/results:/results model-g:latest /bin/bash

# Single simulation
docker run -v $(pwd)/results:/results model-g:latest \
  --steps 20000 --output /results

# With custom parameters
docker run -e A=2.0 -e B=5.6 -e ALPHA=0.5 \
  -v $(pwd)/results:/results model-g:latest
```

## Kubernetes

### Deploy Single Job

```bash
kubectl apply -f deploy/k8s-job.yaml
kubectl get jobs -n model-g
kubectl logs -n model-g job/model-g-single -f
```

### Deploy Parameter Sweep

```bash
kubectl apply -f deploy/k8s-sweep-job.yaml
kubectl get pods -n model-g
# Monitor 9 parallel simulations
```

### Long-Running Service

```bash
kubectl apply -f deploy/k8s-deployment.yaml
# Runs continuously, accepting simulation requests
```

## Results & Visualization

Generated results include:

```
results/
├── results.json           # Time-series data (all metrics)
├── config.json           # Simulation parameters used
├── analysis.png          # Plots of results
├── state_step_001000.npz # Field snapshots (optional)
└── summary.txt          # Human-readable summary
```

### Analyze Results

```bash
# Generate plots
python -m model_g.analyze results/ --plot

# Compare multiple runs
python -m model_g.analyze results/run1 \
  --compare results/run2 results/run3

# Extract solitons (particle-like structures)
python -m model_g.analyze results/ --extract-solitons

# Spectral analysis
python -m model_g.analyze results/ --spectrum
```

## Documentation

- **[QUICKSTART.md](./QUICKSTART.md)** - Get running in 5 minutes
- **[docs/theory.md](./docs/theory.md)** - Mathematical background
- **[docs/parameters.md](./docs/parameters.md)** - Detailed parameter guide
- **[docs/predictions.md](./docs/predictions.md)** - LaViolette's predictions & how to test them
- **[docs/results.md](./docs/results.md)** - Interpreting output
- **[docs/api.md](./docs/api.md)** - Python API reference

## Examples

See the `examples/` directory for:

- `basic_simulation.py` - Hello World for Model G
- `parameter_sweep.py` - Comprehensive parameter study
- `analysis.ipynb` - Jupyter notebook with visualizations
- `visualization.py` - Advanced plotting and analysis

## Contributing

We welcome contributions! See [CONTRIBUTING.md](./CONTRIBUTING.md) for guidelines.

### To contribute:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## Citation

If you use this project in your research, please cite:

```bibtex
@software{model_g_2024,
  title={Model G: Computational Implementation of Subquantum Kinetics},
  author={You, Your Name},
  year={2024},
  url={https://github.com/yourusername/model-g},
  note={Based on LaViolette's Subquantum Kinetics theory}
}
```

## License

This project is licensed under the MIT License - see [LICENSE](./LICENSE) file for details.

## References

- LaViolette, P. A. (2010). *Subquantum Kinetics: A Systems Approach to Physics and Astronomy*. Starlane Publications.
- LaViolette, P. A. (2008). *Secrets of Antigravity Propulsion*. Bear & Company.
- Prigogine, I. & Lefever, R. (1968). "Symmetry Breaking Instabilities in Dissipative Systems." *Journal of Chemical Physics*, 48(4), 1665-1700.
- Turing, A. M. (1952). "The Chemical Basis of Morphogenesis." *Philosophical Transactions of the Royal Society*, 237(641), 37-72.

## Acknowledgments

- Paul LaViolette for developing Subquantum Kinetics theory
- The scientific community for reaction-diffusion pattern research
- Contributors and testers

## Disclaimer

This is a computational exploration of mathematical models derived from Subquantum Kinetics theory. Successful simulation of predicted behaviors does **not** constitute proof that the theory correctly describes physical reality. Use for educational and research purposes only.

## Support

- **Issues**: Report bugs or request features via [GitHub Issues](https://github.com/yourusername/model-g/issues)
- **Discussions**: Ask questions in [GitHub Discussions](https://github.com/yourusername/model-g/discussions)
- **Email**: your.email@example.com

## Roadmap

- [ ] GPU acceleration (CUDA/OpenCL)
- [ ] 3D simulations
- [ ] Machine learning for parameter optimization
- [ ] Interactive web UI
- [ ] Paper submission and preprint
- [ ] PyPI package publication

---

**Made with ❤️ for computational physics exploration**

