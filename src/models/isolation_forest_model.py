"""
Isolation Forest model for anomaly detection
"""

import numpy as np
from sklearn.ensemble import IsolationForest
import joblib
from pathlib import Path
from ..utils.config_loader import get_config
from ..utils.logger import get_logger

logger = get_logger(__name__)


class IsolationForestModel:
    """Isolation Forest anomaly detection model"""
    
    def __init__(self, config=None):
        """
        Initialize Isolation Forest model
        
        Args:
            config: Configuration object (optional)
        """
        self.config = config or get_config()
        self.model_config = self.config.get_model_config('isolation_forest')
        self.model = None
        self.is_fitted = False
        
    def build_model(self):
        """Build Isolation Forest model"""
        self.model = IsolationForest(
            n_estimators=self.model_config.get('n_estimators', 100),
            max_samples=self.model_config.get('max_samples', 256),
            contamination=self.model_config.get('contamination', 0.1),
            random_state=self.model_config.get('random_state', 42),
            n_jobs=self.model_config.get('n_jobs', -1),
            verbose=0
        )
        logger.info("Built Isolation Forest model")
        return self.model
    
    def train(self, X_train, y_train=None):
        """
        Train Isolation Forest model
        
        Args:
            X_train: Training features
            y_train: Training labels (optional, not used for unsupervised training)
            
        Returns:
            Trained model
        """
        if self.model is None:
            self.build_model()
        
        logger.info(f"Training Isolation Forest on {X_train.shape[0]} samples...")
        
        # Isolation Forest is unsupervised, so we train on normal data only
        # If labels provided, filter to normal traffic (label=0)
        if y_train is not None:
            normal_mask = y_train == 0
            X_normal = X_train[normal_mask]
            logger.info(f"Training on {X_normal.shape[0]} normal samples (filtered from {X_train.shape[0]} total)")
        else:
            X_normal = X_train
        
        self.model.fit(X_normal)
        self.is_fitted = True
        
        logger.info("Isolation Forest training complete")
        return self.model
    
    def predict(self, X):
        """
        Predict anomalies
        
        Args:
            X: Feature array
            
        Returns:
            Binary predictions (1 for anomaly, 0 for normal)
        """
        if not self.is_fitted:
            raise ValueError("Model not trained. Call train() first.")
        
        # Isolation Forest returns -1 for anomalies, 1 for normal
        # Convert to 1 for anomaly, 0 for normal
        predictions = self.model.predict(X)
        predictions = np.where(predictions == -1, 1, 0)
        
        return predictions
    
    def predict_proba(self, X):
        """
        Predict anomaly scores (probabilities)
        
        Args:
            X: Feature array
            
        Returns:
            Anomaly scores (higher = more anomalous)
        """
        if not self.is_fitted:
            raise ValueError("Model not trained. Call train() first.")
        
        # Get anomaly scores (more negative = more anomalous)
        scores = self.model.score_samples(X)
        
        # Convert to probabilities (0 to 1, higher = more anomalous)
        # Normalize using sigmoid-like transformation
        scores = -scores  # Flip so higher is more anomalous
        scores = (scores - scores.min()) / (scores.max() - scores.min() + 1e-8)
        
        return scores
    
    def get_feature_importance(self, X, feature_names=None):
        """
        Get feature importance based on anomaly scores
        
        Args:
            X: Feature array
            feature_names: List of feature names (optional)
            
        Returns:
            Dictionary mapping feature names to importance scores
        """
        if not self.is_fitted:
            raise ValueError("Model not trained")
        
        # For Isolation Forest, we can approximate feature importance
        # by looking at which features contribute most to anomaly scores
        base_score = self.model.score_samples(X)
        
        importances = []
        for i in range(X.shape[1]):
            # Permute feature and measure score change
            X_permuted = X.copy()
            np.random.shuffle(X_permuted[:, i])
            permuted_score = self.model.score_samples(X_permuted)
            importance = np.abs(base_score - permuted_score).mean()
            importances.append(importance)
        
        importances = np.array(importances)
        importances = importances / (importances.sum() + 1e-8)
        
        if feature_names is None:
            feature_names = [f"feature_{i}" for i in range(X.shape[1])]
        
        return dict(zip(feature_names, importances))
    
    def save(self, output_path='models/isolation_forest.pkl'):
        """
        Save model to disk
        
        Args:
            output_path: Path to save model
        """
        if not self.is_fitted:
            logger.warning("Model not trained, nothing to save")
            return
        
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        joblib.dump(self.model, output_path)
        logger.info(f"Saved Isolation Forest model to {output_path}")
    
    def load(self, input_path='models/isolation_forest.pkl'):
        """
        Load model from disk
        
        Args:
            input_path: Path to load model from
        """
        input_path = Path(input_path)
        
        if not input_path.exists():
            raise FileNotFoundError(f"Model file not found: {input_path}")
        
        self.model = joblib.load(input_path)
        self.is_fitted = True
        logger.info(f"Loaded Isolation Forest model from {input_path}")
    
    def get_model_info(self):
        """Get model information"""
        if not self.is_fitted:
            return {"status": "not trained"}
        
        return {
            "model_type": "Isolation Forest",
            "n_estimators": self.model.n_estimators,
            "max_samples": self.model.max_samples,
            "contamination": self.model.contamination,
            "status": "trained"
        }
