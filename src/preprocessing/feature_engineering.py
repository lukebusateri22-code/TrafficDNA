"""
Feature engineering for network traffic data
"""

import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler, LabelEncoder, OneHotEncoder
from sklearn.decomposition import PCA
import joblib
from pathlib import Path
from ..utils.config_loader import get_config
from ..utils.logger import get_logger

logger = get_logger(__name__)


class FeatureEngineer:
    """Feature engineering and transformation for network traffic data"""
    
    def __init__(self, config=None):
        """
        Initialize FeatureEngineer
        
        Args:
            config: Configuration object (optional)
        """
        self.config = config or get_config()
        self.features_config = self.config.get_features_config()
        self.preprocessing_config = self.config.get_preprocessing_config()
        
        # Encoders and scalers
        self.label_encoders = {}
        self.scaler = None
        self.pca = None
        self.pca_viz = None  # Separate PCA for 2D visualization
        
        # Feature lists
        self.categorical_features = []
        self.numerical_features = []
        self.feature_names = []
        
    def identify_features(self, df):
        """
        Automatically identify categorical and numerical features
        
        Args:
            df: DataFrame
            
        Returns:
            Tuple of (categorical_features, numerical_features)
        """
        # Exclude target and ID columns
        exclude_cols = ['label', 'attack_cat', 'id', 'srcip', 'dstip', 'stime', 'ltime']
        feature_cols = [col for col in df.columns if col not in exclude_cols]
        
        categorical = []
        numerical = []
        
        for col in feature_cols:
            if df[col].dtype == 'object' or df[col].nunique() < 10:
                categorical.append(col)
            else:
                numerical.append(col)
        
        logger.info(f"Identified {len(categorical)} categorical and {len(numerical)} numerical features")
        
        self.categorical_features = categorical
        self.numerical_features = numerical
        
        return categorical, numerical
    
    def handle_missing_values(self, df, strategy='mean'):
        """
        Handle missing values in DataFrame
        
        Args:
            df: DataFrame
            strategy: Strategy for handling missing values ('mean', 'median', 'drop')
            
        Returns:
            DataFrame with missing values handled
        """
        df = df.copy()
        
        if strategy == 'drop':
            df = df.dropna()
            logger.info(f"Dropped rows with missing values, {len(df)} records remaining")
        else:
            for col in df.columns:
                if df[col].isnull().any():
                    if df[col].dtype in ['float64', 'int64']:
                        if strategy == 'mean':
                            fill_value = df[col].mean()
                        elif strategy == 'median':
                            fill_value = df[col].median()
                        else:
                            fill_value = 0
                        
                        df[col].fillna(fill_value, inplace=True)
                        logger.debug(f"Filled {col} missing values with {strategy}: {fill_value:.4f}")
                    else:
                        # For categorical, use mode or 'unknown'
                        if len(df[col].mode()) > 0:
                            fill_value = df[col].mode()[0]
                        else:
                            fill_value = 'unknown'
                        df[col].fillna(fill_value, inplace=True)
        
        return df
    
    def encode_categorical_features(self, df, fit=True):
        """
        Encode categorical features using Label Encoding
        
        Args:
            df: DataFrame
            fit: Whether to fit encoders (True for training data)
            
        Returns:
            DataFrame with encoded categorical features
        """
        df = df.copy()
        
        for col in self.categorical_features:
            if col not in df.columns:
                continue
                
            if fit:
                # Fit new encoder
                le = LabelEncoder()
                df[col] = le.fit_transform(df[col].astype(str))
                self.label_encoders[col] = le
                logger.debug(f"Fitted encoder for {col}: {len(le.classes_)} classes")
            else:
                # Use existing encoder
                if col in self.label_encoders:
                    le = self.label_encoders[col]
                    # Handle unseen categories
                    df[col] = df[col].astype(str).apply(
                        lambda x: le.transform([x])[0] if x in le.classes_ else -1
                    )
                else:
                    logger.warning(f"No encoder found for {col}, skipping")
        
        return df
    
    def normalize_features(self, df, fit=True):
        """
        Normalize numerical features using StandardScaler
        
        Args:
            df: DataFrame
            fit: Whether to fit scaler (True for training data)
            
        Returns:
            DataFrame with normalized features
        """
        df = df.copy()
        
        # Get numerical columns that exist in df
        num_cols = [col for col in self.numerical_features if col in df.columns]
        
        if not num_cols:
            logger.warning("No numerical features to normalize")
            return df
        
        if fit:
            self.scaler = StandardScaler()
            df[num_cols] = self.scaler.fit_transform(df[num_cols])
            logger.info(f"Fitted scaler on {len(num_cols)} numerical features")
        else:
            if self.scaler is None:
                raise ValueError("Scaler not fitted. Call with fit=True first.")
            df[num_cols] = self.scaler.transform(df[num_cols])
        
        return df
    
    def apply_pca(self, df, n_components=None, fit=True, for_visualization=False):
        """
        Apply PCA for dimensionality reduction
        
        Args:
            df: DataFrame
            n_components: Number of components (or variance threshold)
            fit: Whether to fit PCA (True for training data)
            for_visualization: If True, uses separate PCA for 2D visualization
            
        Returns:
            Transformed array
        """
        if n_components is None:
            if for_visualization:
                n_components = 2
            else:
                n_components = self.preprocessing_config.get('pca_variance_threshold', 0.95)
        
        if fit:
            pca = PCA(n_components=n_components)
            transformed = pca.fit_transform(df)
            
            if for_visualization:
                self.pca_viz = pca
                logger.info(f"Fitted PCA for visualization: 2 components")
            else:
                self.pca = pca
                explained_var = pca.explained_variance_ratio_.sum()
                logger.info(f"Fitted PCA: {pca.n_components_} components, "
                          f"{explained_var:.2%} variance explained")
        else:
            if for_visualization:
                if self.pca_viz is None:
                    raise ValueError("Visualization PCA not fitted")
                transformed = self.pca_viz.transform(df)
            else:
                if self.pca is None:
                    raise ValueError("PCA not fitted")
                transformed = self.pca.transform(df)
        
        return transformed
    
    def save_artifacts(self, output_dir='models'):
        """
        Save encoders, scalers, and PCA objects
        
        Args:
            output_dir: Directory to save artifacts
        """
        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)
        
        # Save label encoders
        if self.label_encoders:
            joblib.dump(self.label_encoders, output_dir / 'label_encoders.pkl')
            logger.info(f"Saved {len(self.label_encoders)} label encoders")
        
        # Save scaler
        if self.scaler:
            joblib.dump(self.scaler, output_dir / 'scaler.pkl')
            logger.info("Saved scaler")
        
        # Save PCA
        if self.pca:
            joblib.dump(self.pca, output_dir / 'pca.pkl')
            logger.info("Saved PCA")
        
        # Save visualization PCA
        if self.pca_viz:
            joblib.dump(self.pca_viz, output_dir / 'pca_viz.pkl')
            logger.info("Saved visualization PCA")
        
        # Save feature names
        feature_info = {
            'categorical_features': self.categorical_features,
            'numerical_features': self.numerical_features,
            'feature_names': self.feature_names
        }
        joblib.dump(feature_info, output_dir / 'feature_info.pkl')
        logger.info("Saved feature information")
    
    def load_artifacts(self, input_dir='models'):
        """
        Load encoders, scalers, and PCA objects
        
        Args:
            input_dir: Directory containing artifacts
        """
        input_dir = Path(input_dir)
        
        # Load label encoders
        encoders_path = input_dir / 'label_encoders.pkl'
        if encoders_path.exists():
            self.label_encoders = joblib.load(encoders_path)
            logger.info(f"Loaded {len(self.label_encoders)} label encoders")
        
        # Load scaler
        scaler_path = input_dir / 'scaler.pkl'
        if scaler_path.exists():
            self.scaler = joblib.load(scaler_path)
            logger.info("Loaded scaler")
        
        # Load PCA
        pca_path = input_dir / 'pca.pkl'
        if pca_path.exists():
            self.pca = joblib.load(pca_path)
            logger.info("Loaded PCA")
        
        # Load visualization PCA
        pca_viz_path = input_dir / 'pca_viz.pkl'
        if pca_viz_path.exists():
            self.pca_viz = joblib.load(pca_viz_path)
            logger.info("Loaded visualization PCA")
        
        # Load feature names
        feature_info_path = input_dir / 'feature_info.pkl'
        if feature_info_path.exists():
            feature_info = joblib.load(feature_info_path)
            self.categorical_features = feature_info['categorical_features']
            self.numerical_features = feature_info['numerical_features']
            self.feature_names = feature_info['feature_names']
            logger.info("Loaded feature information")
