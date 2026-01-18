# matrixhack

## Setup

### Creating the Conda Environment

To set up the development environment, you'll need to have [Anaconda](https://www.anaconda.com/products/distribution) or [Miniconda](https://docs.conda.io/en/latest/miniconda.html) installed.

#### Option 1: Using environment.yml (Recommended)

```bash
conda env create -f environment.yml
conda activate open_manus
```

#### Option 2: Manual Creation

```bash
conda create -n open_manus python=3.12
conda activate open_manus
```

### Verifying the Installation

After activating the environment, you can verify the Python version:

```bash
python --version
```

This should display Python 3.12.x.