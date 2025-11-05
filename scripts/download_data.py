"""
Script to download UNSW-NB15 dataset

Note: This script provides instructions for downloading the dataset.
The actual dataset needs to be downloaded manually from the official source.
"""

import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.utils.logger import get_logger

logger = get_logger(__name__)


def main():
    """Provide instructions for downloading UNSW-NB15 dataset"""
    
    print("="*70)
    print("UNSW-NB15 Dataset Download Instructions")
    print("="*70)
    print()
    print("The UNSW-NB15 dataset is available from the Australian Centre for")
    print("Cyber Security Research.")
    print()
    print("Download Links:")
    print("  1. Official Source:")
    print("     https://research.unsw.edu.au/projects/unsw-nb15-dataset")
    print()
    print("  2. Kaggle (Alternative):")
    print("     https://www.kaggle.com/datasets/mrwellsdavid/unsw-nb15")
    print()
    print("Files to Download:")
    print("  - UNSW-NB15_1.csv")
    print("  - UNSW-NB15_2.csv")
    print("  - UNSW-NB15_3.csv")
    print("  - UNSW-NB15_4.csv")
    print("  Or the combined file: UNSW_NB15_training-set.csv and UNSW_NB15_testing-set.csv")
    print()
    print("Installation Steps:")
    print("  1. Download the CSV files from one of the sources above")
    print("  2. Place them in the 'data/raw/' directory")
    print("  3. Run 'python scripts/preprocess_data.py' to prepare the data")
    print()
    print("="*70)
    print()
    
    # Create data directories
    data_dir = Path(__file__).parent.parent / 'data'
    raw_dir = data_dir / 'raw'
    processed_dir = data_dir / 'processed'
    
    raw_dir.mkdir(parents=True, exist_ok=True)
    processed_dir.mkdir(parents=True, exist_ok=True)
    
    logger.info(f"Created data directories:")
    logger.info(f"  - {raw_dir}")
    logger.info(f"  - {processed_dir}")
    
    # Create README in data directory
    readme_path = data_dir / 'README.md'
    with open(readme_path, 'w') as f:
        f.write("""# TrafficDNA Dataset Directory

## UNSW-NB15 Dataset

This directory contains the UNSW-NB15 network intrusion detection dataset.

### Download Instructions

1. **Official Source**: https://research.unsw.edu.au/projects/unsw-nb15-dataset
2. **Kaggle**: https://www.kaggle.com/datasets/mrwellsdavid/unsw-nb15

### Directory Structure

```
data/
├── raw/              # Place downloaded CSV files here
│   ├── UNSW-NB15_1.csv
│   ├── UNSW-NB15_2.csv
│   ├── UNSW-NB15_3.csv
│   └── UNSW-NB15_4.csv
└── processed/        # Preprocessed and split data (generated)
    ├── train.csv
    ├── val.csv
    └── test.csv
```

### Dataset Features

The UNSW-NB15 dataset contains 49 features including:
- Network flow features (duration, protocol, service, state)
- Basic features (source/destination bytes, packets, TTL)
- Content features (source/destination load, loss, jitter)
- Time features (start time, last time, inter-packet times)
- Additional generated features
- Labels (0 = normal, 1 = attack)
- Attack categories (exploits, fuzzers, DoS, reconnaissance, etc.)

### Dataset Statistics

- Total records: ~2.5 million
- Features: 49
- Classes: Binary (normal/attack) + 9 attack categories
- Normal traffic: ~87%
- Attack traffic: ~13%

### Citation

If you use this dataset, please cite:

```
Moustafa, N., & Slay, J. (2015). UNSW-NB15: a comprehensive data set for 
network intrusion detection systems (UNSW-NB15 network data set). 
Military Communications and Information Systems Conference (MilCIS), 2015, 1-6.
```
""")
    
    logger.info(f"Created README at {readme_path}")
    print(f"\n✓ Data directories created successfully!")
    print(f"  Next step: Download the dataset and place CSV files in {raw_dir}")


if __name__ == '__main__':
    main()
