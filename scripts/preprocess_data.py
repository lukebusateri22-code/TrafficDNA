"""
Preprocess UNSW-NB15 dataset and create train/val/test splits
"""

import sys
from pathlib import Path
import argparse

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.preprocessing.data_loader import DataLoader
from src.utils.config_loader import get_config
from src.utils.logger import get_logger

logger = get_logger(__name__)


def main():
    """Main preprocessing pipeline"""
    parser = argparse.ArgumentParser(description='Preprocess UNSW-NB15 dataset')
    parser.add_argument('--input-file', type=str, default=None,
                       help='Path to input CSV file (optional)')
    parser.add_argument('--output-dir', type=str, default='data/processed',
                       help='Directory to save processed data')
    
    args = parser.parse_args()
    
    logger.info("="*70)
    logger.info("UNSW-NB15 Data Preprocessing")
    logger.info("="*70)
    
    # Load configuration
    config = get_config()
    data_loader = DataLoader(config)
    
    # Step 1: Load raw data
    logger.info("\n[Step 1/3] Loading raw data...")
    try:
        if args.input_file:
            df = data_loader.load_raw_data(args.input_file)
        else:
            df = data_loader.load_raw_data()
        
        logger.info(f"✓ Loaded {len(df)} records with {len(df.columns)} columns")
    except FileNotFoundError as e:
        logger.error(f"Error: {e}")
        logger.info("\nPlease download the UNSW-NB15 dataset first:")
        logger.info("  Run: python scripts/download_data.py")
        return
    
    # Display basic info
    logger.info(f"\nDataset shape: {df.shape}")
    logger.info(f"Columns: {list(df.columns)[:10]}...")  # First 10 columns
    
    # Check for label column
    if 'label' in df.columns:
        logger.info("\nClass distribution:")
        data_loader.get_class_distribution(df)
    else:
        logger.warning("No 'label' column found in dataset")
    
    # Step 2: Split data
    logger.info("\n[Step 2/3] Splitting data into train/val/test sets...")
    
    train_df, val_df, test_df = data_loader.split_data(df)
    
    logger.info(f"✓ Split complete:")
    logger.info(f"  Train: {len(train_df)} samples ({len(train_df)/len(df)*100:.1f}%)")
    logger.info(f"  Val: {len(val_df)} samples ({len(val_df)/len(df)*100:.1f}%)")
    logger.info(f"  Test: {len(test_df)} samples ({len(test_df)/len(df)*100:.1f}%)")
    
    # Show class distribution in each split
    if 'label' in df.columns:
        logger.info("\nTrain set distribution:")
        data_loader.get_class_distribution(train_df)
        
        logger.info("\nValidation set distribution:")
        data_loader.get_class_distribution(val_df)
        
        logger.info("\nTest set distribution:")
        data_loader.get_class_distribution(test_df)
    
    # Step 3: Save splits
    logger.info(f"\n[Step 3/3] Saving splits to {args.output_dir}...")
    
    data_loader.save_splits(train_df, val_df, test_df, args.output_dir)
    
    logger.info("✓ Data preprocessing complete!")
    
    # Summary
    logger.info("\n" + "="*70)
    logger.info("Preprocessing Summary")
    logger.info("="*70)
    logger.info(f"Total samples: {len(df):,}")
    logger.info(f"Features: {len(df.columns)}")
    logger.info(f"Train samples: {len(train_df):,}")
    logger.info(f"Validation samples: {len(val_df):,}")
    logger.info(f"Test samples: {len(test_df):,}")
    logger.info(f"\nOutput directory: {args.output_dir}")
    logger.info("\nNext step: Train models")
    logger.info("  Run: python scripts/train_models.py")


if __name__ == '__main__':
    main()
