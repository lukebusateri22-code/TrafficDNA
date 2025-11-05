"""
Data loading utilities for UNSW-NB15 dataset
"""

import pandas as pd
import numpy as np
from pathlib import Path
from sklearn.model_selection import train_test_split
from ..utils.config_loader import get_config
from ..utils.logger import get_logger

logger = get_logger(__name__)


class DataLoader:
    """Load and split UNSW-NB15 dataset"""
    
    def __init__(self, config=None):
        """
        Initialize DataLoader
        
        Args:
            config: Configuration object (optional)
        """
        self.config = config or get_config()
        self.data_config = self.config.get_data_config()
        
    def load_raw_data(self, file_path=None):
        """
        Load raw UNSW-NB15 dataset
        
        Args:
            file_path: Path to CSV file (optional, uses config if not provided)
            
        Returns:
            DataFrame with raw data
        """
        if file_path is None:
            raw_path = Path(self.data_config.get('raw_path', 'data/raw'))
            # Look for UNSW-NB15 CSV files
            csv_files = list(raw_path.glob('*.csv'))
            if not csv_files:
                raise FileNotFoundError(
                    f"No CSV files found in {raw_path}. "
                    "Please download UNSW-NB15 dataset first."
                )
            file_path = csv_files[0]
            logger.info(f"Loading data from {file_path}")
        
        try:
            df = pd.read_csv(file_path, low_memory=False)
            logger.info(f"Loaded {len(df)} records with {len(df.columns)} features")
            return df
        except Exception as e:
            logger.error(f"Error loading data: {e}")
            raise
    
    def get_feature_names(self):
        """
        Get UNSW-NB15 feature names
        
        Returns:
            List of feature names
        """
        # Standard UNSW-NB15 features (49 total)
        features = [
            'srcip', 'sport', 'dstip', 'dsport', 'proto', 'state', 'dur', 'sbytes',
            'dbytes', 'sttl', 'dttl', 'sloss', 'dloss', 'service', 'sload', 'dload',
            'spkts', 'dpkts', 'swin', 'dwin', 'stcpb', 'dtcpb', 'smeansz', 'dmeansz',
            'trans_depth', 'res_bdy_len', 'sjit', 'djit', 'stime', 'ltime', 'sintpkt',
            'dintpkt', 'tcprtt', 'synack', 'ackdat', 'is_sm_ips_ports', 'ct_state_ttl',
            'ct_flw_http_mthd', 'is_ftp_login', 'ct_ftp_cmd', 'ct_srv_src', 'ct_srv_dst',
            'ct_dst_ltm', 'ct_src_ltm', 'ct_src_dport_ltm', 'ct_dst_sport_ltm',
            'ct_dst_src_ltm', 'attack_cat', 'label'
        ]
        return features
    
    def split_data(self, df, stratify_col='label'):
        """
        Split data into train/val/test sets
        
        Args:
            df: DataFrame to split
            stratify_col: Column to use for stratification
            
        Returns:
            Tuple of (train_df, val_df, test_df)
        """
        train_split = self.data_config.get('train_split', 0.6)
        val_split = self.data_config.get('val_split', 0.2)
        test_split = self.data_config.get('test_split', 0.2)
        random_seed = self.data_config.get('random_seed', 42)
        
        # Verify splits sum to 1.0
        assert abs(train_split + val_split + test_split - 1.0) < 1e-6, \
            "Train/val/test splits must sum to 1.0"
        
        # First split: train vs (val + test)
        if stratify_col in df.columns:
            stratify = df[stratify_col]
        else:
            stratify = None
            logger.warning(f"Stratify column '{stratify_col}' not found, using random split")
        
        train_df, temp_df = train_test_split(
            df,
            test_size=(val_split + test_split),
            random_state=random_seed,
            stratify=stratify
        )
        
        # Second split: val vs test
        val_ratio = val_split / (val_split + test_split)
        if stratify is not None:
            stratify_temp = temp_df[stratify_col]
        else:
            stratify_temp = None
            
        val_df, test_df = train_test_split(
            temp_df,
            test_size=(1 - val_ratio),
            random_state=random_seed,
            stratify=stratify_temp
        )
        
        logger.info(f"Split data: train={len(train_df)}, val={len(val_df)}, test={len(test_df)}")
        
        return train_df, val_df, test_df
    
    def save_splits(self, train_df, val_df, test_df, output_dir=None):
        """
        Save train/val/test splits to disk
        
        Args:
            train_df: Training DataFrame
            val_df: Validation DataFrame
            test_df: Test DataFrame
            output_dir: Output directory (optional, uses config if not provided)
        """
        if output_dir is None:
            output_dir = Path(self.data_config.get('processed_path', 'data/processed'))
        else:
            output_dir = Path(output_dir)
        
        output_dir.mkdir(parents=True, exist_ok=True)
        
        train_path = output_dir / 'train.csv'
        val_path = output_dir / 'val.csv'
        test_path = output_dir / 'test.csv'
        
        train_df.to_csv(train_path, index=False)
        val_df.to_csv(val_path, index=False)
        test_df.to_csv(test_path, index=False)
        
        logger.info(f"Saved splits to {output_dir}")
        logger.info(f"  - train.csv: {len(train_df)} records")
        logger.info(f"  - val.csv: {len(val_df)} records")
        logger.info(f"  - test.csv: {len(test_df)} records")
    
    def load_splits(self, input_dir=None):
        """
        Load pre-split train/val/test data
        
        Args:
            input_dir: Input directory (optional, uses config if not provided)
            
        Returns:
            Tuple of (train_df, val_df, test_df)
        """
        if input_dir is None:
            input_dir = Path(self.data_config.get('processed_path', 'data/processed'))
        else:
            input_dir = Path(input_dir)
        
        train_path = input_dir / 'train.csv'
        val_path = input_dir / 'val.csv'
        test_path = input_dir / 'test.csv'
        
        if not all([train_path.exists(), val_path.exists(), test_path.exists()]):
            raise FileNotFoundError(
                f"Split files not found in {input_dir}. "
                "Please run data splitting first."
            )
        
        train_df = pd.read_csv(train_path)
        val_df = pd.read_csv(val_path)
        test_df = pd.read_csv(test_path)
        
        logger.info(f"Loaded splits from {input_dir}")
        logger.info(f"  - train: {len(train_df)} records")
        logger.info(f"  - val: {len(val_df)} records")
        logger.info(f"  - test: {len(test_df)} records")
        
        return train_df, val_df, test_df
    
    def get_class_distribution(self, df, label_col='label'):
        """
        Get class distribution statistics
        
        Args:
            df: DataFrame
            label_col: Label column name
            
        Returns:
            Dictionary with class counts and percentages
        """
        if label_col not in df.columns:
            logger.warning(f"Label column '{label_col}' not found")
            return {}
        
        counts = df[label_col].value_counts()
        percentages = df[label_col].value_counts(normalize=True) * 100
        
        distribution = {
            'counts': counts.to_dict(),
            'percentages': percentages.to_dict(),
            'total': len(df)
        }
        
        logger.info(f"Class distribution:")
        for label, count in counts.items():
            pct = percentages[label]
            logger.info(f"  - Class {label}: {count} ({pct:.2f}%)")
        
        return distribution
