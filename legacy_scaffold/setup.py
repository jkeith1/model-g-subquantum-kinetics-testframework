#!/usr/bin/env python
"""Setup configuration for Model G package"""

from setuptools import setup, find_packages

with open("README_GITHUB.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

with open("requirements.txt", "r", encoding="utf-8") as fh:
    install_requires = [line.strip() for line in fh if line.strip() and not line.startswith("#")]

setup(
    name="model-g",
    version="0.1.0",
    author="Model G Contributors",
    author_email="your-email@example.com",
    description="Computational implementation of Model G (Subquantum Kinetics)",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/yourusername/model-g",
    project_urls={
        "Bug Tracker": "https://github.com/yourusername/model-g/issues",
        "Documentation": "https://github.com/yourusername/model-g/docs",
        "Source Code": "https://github.com/yourusername/model-g",
    },
    packages=find_packages(),
    python_requires=">=3.9",
    install_requires=install_requires,
    extras_require={
        "dev": [
            "pytest>=7.0",
            "pytest-cov>=3.0",
            "black>=22.0",
            "flake8>=4.0",
            "mypy>=0.950",
            "pre-commit>=2.0",
            "sphinx>=4.0",
            "jupyter>=1.0",
            "ipython>=7.0",
        ],
        "viz": [
            "matplotlib>=3.5",
            "plotly>=5.0",
            "seaborn>=0.11",
        ],
        "ml": [
            "scikit-learn>=1.0",
            "tensorflow>=2.8",
            "torch>=1.10",
        ],
    },
    classifiers=[
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Intended Audience :: Science/Research",
        "Intended Audience :: Developers",
        "Topic :: Scientific/Engineering",
        "Topic :: Scientific/Engineering :: Physics",
    ],
    entry_points={
        "console_scripts": [
            "model-g=model_g.cli:main",
        ],
    },
    include_package_data=True,
    zip_safe=False,
)
