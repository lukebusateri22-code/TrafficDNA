"""
Main preprocessing pipeline for TrafficDNA
"""

import pandas as pd
import numpy as np
from .data_loader import DataLoader
from .feature_engineering import FeatureEngineer
from ..utils.config_loader import get_config
from ..utils.logger import get_logger

logger = get_logger(__name__)


class Preprocessor:
    """Complete preprocessing pipeline for network traffic data"""
    
    def __init__(self, config=None):
        """
        Initialize Preprocessor
        
        Args:
            config: Configuration object (optional)
        """
        self.config = config or get_config()
        self.data_loader = DataLoader(self.config)
        self.feature_engineer = FeatureEngineer(self.config)
        self.is_fitted = False
        
    def fit_transform(self, df, target_col='label'):
        """
        Fit preprocessing pipeline and transform data
        
        Args:
            df: DataFrame to preprocess
            target_col: Name of target column
            
        Returns:
            Tuple of (X, y) where X is preprocessed features and y is labels
        """
        logger.info("Fitting preprocessing pipeline...")
        
        # Make a copy
        df = df.copy()
        
        # Separate features and target
        if target_col in df.columns:
            y = df[target_col].values
            df = df.drop(columns=[target_col, 'attack_cat'], errors='ignore')
        else:
            y = None
            logger.warning(f"Target column '{target_col}' not found")
        
        # Remove non-feature columns
        non_feature_cols = ['srcip', 'dstip', 'stime', 'ltime', 'id']
        df = df.drop(columns=non_feature_cols, errors='ignore')
        
        # Identify feature types
        self.feature_engineer.identify_features(df)
        
        # Handle missing values
        strategy = self.config.get('preprocessing.handle_missing', 'mean')
        df = self.feature_engineer.handle_missing_values(df, strategy=strategy)
        
        # Encode categorical features
        df = self.feature_engineer.encode_categorical_features(df, fit=True)
        
        # Normalize numerical features
        if self.config.get('preprocessing.normalize', True):
            df = self.feature_engineer.normalize_features(df, fit=True)
        
        # Store feature names
        self.feature_engineer.feature_names = df.columns.tolist()
        
        # Convert to numpy array
        X = df.values
        
        self.is_fitted = True
        logger.info(f"Preprocessing complete: {X.shape[0]} samples, {X.shape[1]} features")
        
        return X, y
    
    def transform(self, df, target_col='label'):
        """
        Transform data using fitted pipeline
        
        Args:
            df: DataFrame to preprocess
            target_col: Name of target column
            
        Returns:
            Tuple of (X, y) where X is preprocessed features and y is labels
        """
        if not self.is_fitted:
            raise ValueError("Preprocessor not fitted. Call fit_transform first.")
        
        logger.info("Transforming data...")
        
        # Make a copy
        df = df.copy()
        
        # Separate features and target
        if target_col in df.columns:
            y = df[target_col].values
            df = df.drop(columns=[target_col, 'attack_cat'], errors='ignore')
        else:
            y = None
        
        # Remove non-feature columns
        non_feature_cols = ['srcip', 'dstip', 'stime', 'ltime', 'id']
        df = df.drop(columns=non_feature_cols, errors='ignore')
        
        # Handle missing values
        strategy = self.config.get('preprocessing.handle_missing', 'mean')
        df = self.feature_engineer.handle_missing_values(df, strategy=strategy)
        
        # Encode categorical features
        df = self.feature_engineer.encode_categorical_features(df, fit=False)
        
        # Normalize numerical features
        if self.config.get('preprocessing.normalize', True):
            df = self.feature_engineer.normalize_features(df, fit=False)
        
        # Ensure same features as training
        for col in self.feature_engineer.feature_names:
            if col not in df.columns:
                df[col] = 0
                logger.warning(f"Missing feature {col}, filled with 0")
        
        # Select and order features
        df = df[self.feature_engineer.feature_names]
        
        # Convert to numpy array
        X = df.values
        
        logger.info(f"Transformation complete: {X.shape[0]} samples, {X.shape[1]} features")
        
        return X, y
    
    def get_pca_visualization(self, X, fit=True):
        """
        Get 2D PCA projection for visualization
        
        Args:
            X: Feature array
            fit: Whether to fit PCA (True for training data)
            
        Returns:
            2D array of PCA coordinates
        """
        return self.feature_engineer.apply_pca(X, n_components=2, fit=fit, for_visualization=True)
    
    def save(self, output_dir='models'):
        """
        Save preprocessing artifacts
        
        Args:
            output_dir: Directory to save artifacts
        """
        if not self.is_fitted:
            logger.warning("Preprocessor not fitted, nothing to save")
            return
        
        self.feature_engineer.save_artifacts(output_dir)
        logger.info(f"Saved preprocessing artifacts to {output_dir}")
    
    def load(self, input_dir='models'):
        """
        Load preprocessing artifacts
        
        Args:
            input_dir: Directory containing artifacts
        """
        self.feature_engineer.load_artifacts(input_dir)
        self.is_fitted = True
        logger.info(f"Loaded preprocessing artifacts from {input_dir}")
    
    def get_feature_names(self):
        """Get list of feature names"""
        return self.feature_engineer.feature_names
    
    def preprocess_single_record(self, record_dict):
        """
        Preprocess a single network connection record
        
        Args:
            record_dict: Dictionary with feature values
            
        Returns:
            Preprocessed feature array (1D)
        """
        if not self.is_fitted:
            raise ValueError("Preprocessor not fitted")
        
        # Convert to DataFrame
        df = pd.DataFrame([record_dict])
        
        # Transform
        X, _ = self.transform(df, target_col=None)
        
        return X[0]
