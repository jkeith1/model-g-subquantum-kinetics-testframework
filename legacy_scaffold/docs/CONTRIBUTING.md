# Contributing to Model G

Thank you for your interest in contributing! This document provides guidelines and instructions for contributing to the Model G project.

## Code of Conduct

Be respectful, inclusive, and constructive. We're all here to explore interesting physics and mathematics.

## How to Contribute

### Reporting Bugs

1. **Check existing issues** - Search to see if the bug is already reported
2. **Create detailed report** including:
   - Python version and OS
   - Exact command/code that reproduces the issue
   - Expected vs actual behavior
   - Full error traceback
   - Simulation parameters

Example:
```
Title: Model G crashes with grid_size > 512

Description:
Running model_g.sim with grid_size=1024 causes out-of-memory error

Reproduction:
python -m model_g.sim --grid-size 1024 --steps 1000

Environment:
- Python 3.10
- model-g 0.1.0
- 16GB RAM

Error:
MemoryError: Unable to allocate 4.00 GiB for array...
```

### Suggesting Enhancements

1. **Check existing discussions** in GitHub Issues
2. **Describe the use case** - What problem does this solve?
3. **Provide examples** - Show how it would be used
4. **List alternatives** - Are there workarounds?

Example enhancement request:
```
Title: Add GPU acceleration for large grids

Problem:
Simulations with grid_size > 1024 take hours on CPU

Proposed Solution:
- Add optional CUDA support using CuPy
- Auto-fallback to NumPy if CUDA unavailable
- Benchmark improvements (10x+ speedup expected)

Usage:
sim = ModelGSimulation(..., use_gpu=True)
```

### Submitting Code

#### Setup Development Environment

```bash
# Clone your fork
git clone https://github.com/your-username/model-g.git
cd model-g

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install in editable mode with dev dependencies
pip install -e ".[dev]"

# Install pre-commit hooks
pre-commit install
```

#### Making Changes

1. **Create a branch** for your feature:
   ```bash
   git checkout -b feature/descriptive-name
   # or for bug fixes:
   git checkout -b fix/issue-number
   ```

2. **Write your code** following these guidelines:
   - Follow PEP 8 style (enforced by Black)
   - Add docstrings to functions and classes
   - Type hints for function signatures
   - Keep functions small and focused

3. **Add tests** for your changes:
   ```bash
   # Tests go in tests/ directory
   pytest tests/test_your_feature.py -v
   ```

4. **Update documentation** if needed:
   - Update README.md for new features
   - Add docstrings for public APIs
   - Update CHANGELOG.md

5. **Commit with clear messages**:
   ```bash
   git commit -m "Add feature: description of what changed"
   # Good commit messages:
   # - Start with verb (Add, Fix, Update, Refactor, etc.)
   # - Reference issue if applicable (#123)
   # - Explain why, not just what
   ```

#### Code Quality

We use these tools to maintain code quality:

```bash
# Format code
black model_g/ tests/

# Lint code
flake8 model_g/ tests/

# Type checking
mypy model_g/

# Run tests
pytest tests/ -v

# Test coverage
pytest tests/ --cov=model_g --cov-report=html
```

Pre-commit hooks run these automatically before commit.

#### Example: Adding a New Analysis Function

```python
# model_g/analyze.py

def extract_solitons(X_field: np.ndarray, 
                    threshold_percentile: float = 75) -> List[Dict]:
    """
    Extract particle-like soliton structures from X field.
    
    Args:
        X_field: 2D array of X concentration values
        threshold_percentile: Percentile threshold for peak detection
    
    Returns:
        List of dictionaries containing soliton properties:
        - position: (x, y) coordinates of center
        - magnitude: Peak value
        - size: Number of grid points in structure
        - eccentricity: Shape elongation (0-1)
    
    Example:
        >>> X = sim.X
        >>> solitons = extract_solitons(X, threshold_percentile=80)
        >>> print(f"Found {len(solitons)} solitons")
    """
    # Implementation here
    pass


# tests/test_analyze.py

import numpy as np
from model_g.analyze import extract_solitons

def test_extract_solitons_single_peak():
    """Test soliton extraction with single peak."""
    X = np.zeros((100, 100))
    X[50, 50] = 1.0  # Single peak
    
    solitons = extract_solitons(X, threshold_percentile=50)
    
    assert len(solitons) == 1
    assert solitons[0]['magnitude'] == 1.0
    assert solitons[0]['position'] == (50, 50)

def test_extract_solitons_multiple_peaks():
    """Test soliton extraction with multiple peaks."""
    X = np.zeros((100, 100))
    X[25, 25] = 1.0
    X[75, 75] = 0.8
    
    solitons = extract_solitons(X, threshold_percentile=50)
    
    assert len(solitons) == 2
    assert solitons[0]['magnitude'] == 1.0
```

### Pull Request Process

1. **Push your branch** to your fork
2. **Open a PR** with:
   - Clear title describing the change
   - Description of what changed and why
   - Reference related issues (#123)
   - Check that CI tests pass

3. **Respond to review feedback**
   - Be open to suggestions
   - Ask questions if unclear
   - Make requested changes

4. **Once approved**, maintainers will merge

#### PR Template

```markdown
## Description
Brief description of changes

## Type
- [ ] Bug fix
- [ ] New feature
- [ ] Performance improvement
- [ ] Documentation update
- [ ] Refactor

## Related Issues
Closes #123

## Testing
- [ ] Added tests for new functionality
- [ ] All tests pass locally
- [ ] No new warnings

## Checklist
- [ ] Code follows PEP 8 style
- [ ] Docstrings added for public APIs
- [ ] Type hints added
- [ ] CHANGELOG.md updated
- [ ] README.md updated (if needed)
```

## Contribution Areas

### High Priority

- **GPU acceleration** - CUDA/OpenCL implementations
- **3D simulations** - Extend to 3D spatial grids
- **Performance** - Optimize bottlenecks
- **Documentation** - Improve existing docs
- **Tests** - Increase code coverage

### Medium Priority

- **Visualization** - Better plotting and animation
- **Machine learning** - Parameter optimization
- **Numerical methods** - Alternative integration schemes
- **Validation** - Against experimental data (if available)

### Lower Priority

- **Examples** - New example notebooks
- **Tutorials** - More educational content
- **Web UI** - Interactive interface
- **Packaging** - Distribution improvements

## Coding Standards

### Style Guide

```python
# PEP 8 / Black formatting
from typing import List, Dict, Optional, Tuple
import numpy as np

class MySimulation:
    """Description of simulation class."""
    
    def __init__(self, param1: float, param2: int) -> None:
        """Initialize the simulation."""
        self.param1 = param1
        self.param2 = param2
    
    def run_step(self, dt: float) -> np.ndarray:
        """
        Execute one simulation step.
        
        Args:
            dt: Time step size
            
        Returns:
            Updated field array
        """
        # Implementation
        return self.field

def compute_metric(data: np.ndarray) -> float:
    """
    Compute metric from data.
    
    Args:
        data: Input array
        
    Returns:
        Computed metric value
    """
    return float(np.mean(data))
```

### Documentation

All public functions/classes need docstrings:

```python
def analyze_criticality(criticality: np.ndarray,
                       time: np.ndarray) -> Dict[str, float]:
    """
    Analyze criticality time series.
    
    This function computes statistics on the criticality metric
    to assess pattern formation in the system.
    
    Args:
        criticality: 1D array of criticality values over time
        time: 1D array of time values
    
    Returns:
        Dictionary with keys:
        - mean: Average criticality
        - max: Maximum criticality
        - growth_rate: Criticality growth rate
        - stabilization_time: When criticality stabilizes
    
    Raises:
        ValueError: If input arrays have different lengths
        
    Example:
        >>> crit = np.array([0.001, 0.005, 0.01, 0.012])
        >>> t = np.linspace(0, 10, len(crit))
        >>> metrics = analyze_criticality(crit, t)
        >>> print(f"Peak criticality: {metrics['max']:.4f}")
    """
    if len(criticality) != len(time):
        raise ValueError("criticality and time must have same length")
    
    return {
        'mean': float(np.mean(criticality)),
        'max': float(np.max(criticality)),
        'growth_rate': float(np.polyfit(time, criticality, 1)[0]),
        'stabilization_time': compute_stabilization_time(criticality, time),
    }
```

### Testing

Write tests alongside your code:

```python
# tests/test_criticality.py

import pytest
import numpy as np
from model_g.analyze import analyze_criticality

class TestAnalyzeCriticality:
    """Tests for criticality analysis."""
    
    def test_basic_analysis(self):
        """Test basic criticality analysis."""
        crit = np.array([0.001, 0.005, 0.01, 0.015])
        time = np.linspace(0, 1, len(crit))
        
        result = analyze_criticality(crit, time)
        
        assert 'mean' in result
        assert 'max' in result
        assert result['max'] == 0.015
    
    @pytest.mark.parametrize("length", [10, 100, 1000])
    def test_large_arrays(self, length):
        """Test with various array sizes."""
        crit = np.random.rand(length)
        time = np.linspace(0, 1, length)
        
        result = analyze_criticality(crit, time)
        assert isinstance(result, dict)
    
    def test_mismatched_lengths(self):
        """Test error handling for mismatched array lengths."""
        crit = np.array([0.001, 0.005])
        time = np.linspace(0, 1, 3)
        
        with pytest.raises(ValueError):
            analyze_criticality(crit, time)
```

## Development Tips

### Useful Commands

```bash
# Run tests with detailed output
pytest tests/ -vv -s

# Run specific test
pytest tests/test_sim.py::test_stability -v

# Run tests matching pattern
pytest tests/ -k "criticality" -v

# Generate coverage report
pytest tests/ --cov=model_g --cov-report=html
open htmlcov/index.html

# Format code
black model_g/ tests/

# Check for issues
flake8 model_g/
mypy model_g/

# Build package
python setup.py sdist bdist_wheel

# Install in development mode
pip install -e ".[dev]"
```

### Performance Profiling

```bash
import cProfile
import pstats

# Profile your code
profiler = cProfile.Profile()
profiler.enable()

# Your code here
sim.run(10000)

profiler.disable()
stats = pstats.Stats(profiler)
stats.sort_stats('cumulative').print_stats(20)
```

## Release Process

1. Update version in `setup.py` and `__init__.py`
2. Update `CHANGELOG.md` with new features
3. Create release branch: `git checkout -b release/v0.2.0`
4. Commit: `git commit -m "Release v0.2.0"`
5. Tag: `git tag -a v0.2.0 -m "Version 0.2.0"`
6. Push: `git push origin release/v0.2.0 && git push origin v0.2.0`
7. Create GitHub Release with changelog
8. Publish to PyPI (maintainers only)

## Questions?

- **Documentation**: Check [docs/](./docs/)
- **Issues**: Search [GitHub Issues](https://github.com/yourusername/model-g/issues)
- **Discussions**: Post in [GitHub Discussions](https://github.com/yourusername/model-g/discussions)

---

Thank you for contributing! 🎉
