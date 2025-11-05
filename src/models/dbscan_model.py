"""
DBSCAN clustering model for anomaly detection
"""

import numpy as np
from sklearn.cluster import DBSCAN
import joblib
from pathlib import Path
from ..utils.config_loader import get_config
from ..utils.logger import get_logger

logger = get_logger(__name__)


class DBSCANModel:
    """DBSCAN clustering for identifying outliers"""
    
    def __init__(self, config=None):
        """
        Initialize DBSCAN model
        
        Args:
            config: Configuration object (optional)
        """
        self.config = config or get_config()
        self.model_config = self.config.get_model_config('dbscan')
        self.model = None
        self.is_fitted = False
        self.labels_ = None
        self.n_clusters_ = 0
        self.n_noise_ = 0
        
    def build_model(self):
        """Build DBSCAN model"""
        self.model = DBSCAN(
            eps=self.model_config.get('eps', 0.5),
            min_samples=self.model_config.get('min_samples', 5),
            metric=self.model_config.get('metric', 'euclidean'),
            n_jobs=self.model_config.get('n_jobs', -1)
        )
        logger.info("Built DBSCAN model")
        return self.model
    
    def train(self, X_train, y_train=None):
        """
        Train DBSCAN model (fit clustering)
        
        Args:
            X_train: Training features
            y_train: Training labels (optional, not used)
            
        Returns:
            Cluster labels
        """
        if self.model is None:
            self.build_model()
        
        logger.info(f"Fitting DBSCAN on {X_train.shape[0]} samples...")
        
        # DBSCAN is unsupervised - train on normal data if labels provided
        if y_train is not None:
            normal_mask = y_train == 0
            X_normal = X_train[normal_mask]
            logger.info(f"Clustering {X_normal.shape[0]} normal samples")
        else:
            X_normal = X_train
        
        # Fit DBSCAN
        self.labels_ = self.model.fit_predict(X_normal)
        
        # Count clusters and noise points
        self.n_clusters_ = len(set(self.labels_)) - (1 if -1 in self.labels_ else 0)
        self.n_noise_ = list(self.labels_).count(-1)
        
        logger.info(f"DBSCAN found {self.n_clusters_} clusters and {self.n_noise_} noise points")
        
        self.is_fitted = True
        return self.labels_
    
    def predict(self, X):
        """
        Predict anomalies (noise points are anomalies)
        
        Args:
            X: Feature array
            
        Returns:
            Binary predictions (1 for anomaly, 0 for normal)
        """
        if not self.is_fitted:
            raise ValueError("Model not trained. Call train() first.")
        
        # For new data, we need to find nearest neighbors in training data
        # Points far from any cluster are anomalies
        # This is a simplified approach - DBSCAN doesn't naturally predict on new data
        
        # Use fit_predict for simplicity (in production, would use KNN to existing clusters)
        labels = self.model.fit_predict(X)
        
        # Noise points (label=-1) are anomalies
        predictions = (labels == -1).astype(int)
        
        return predictions
    
    def predict_proba(self, X):
        """
        Predict anomaly scores
        
        Args:
            X: Feature array
            
        Returns:
            Anomaly scores (0 to 1, higher = more anomalous)
        """
        if not self.is_fitted:
            raise ValueError("Model not trained. Call train() first.")
        
        # Get cluster labels
        labels = self.model.fit_predict(X)
        
        # Calculate distance to nearest cluster center
        # This is a simplified scoring - noise points get score 1.0
        scores = np.zeros(len(X))
        
        for i, label in enumerate(labels):
            if label == -1:
                # Noise point - maximum anomaly score
                scores[i] = 1.0
            else:
                # In a cluster - low anomaly score
                scores[i] = 0.1
        
        return scores
    
    def get_cluster_info(self):
        """
        Get clustering information
        
        Returns:
            Dictionary with cluster statistics
        """
        if not self.is_fitted:
            return {"status": "not trained"}
        
        return {
            "n_clusters": self.n_clusters_,
            "n_noise_points": self.n_noise_,
            "noise_ratio": self.n_noise_ / len(self.labels_) if len(self.labels_) > 0 else 0
        }
    
    def save(self, output_path='models/dbscan.pkl'):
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
        
        # Save model and metadata
        model_data = {
            'model': self.model,
            'labels': self.labels_,
            'n_clusters': self.n_clusters_,
            'n_noise': self.n_noise_
        }
        
        joblib.dump(model_data, output_path)
        logger.info(f"Saved DBSCAN model to {output_path}")
    
    def load(self, input_path='models/dbscan.pkl'):
        """
        Load model from disk
        
        Args:
            input_path: Path to load model from
        """
        input_path = Path(input_path)
        
        if not input_path.exists():
            raise FileNotFoundError(f"Model file not found: {input_path}")
        
        model_data = joblib.load(input_path)
        
        self.model = model_data['model']
        self.labels_ = model_data['labels']
        self.n_clusters_ = model_data['n_clusters']
        self.n_noise_ = model_data['n_noise']
        self.is_fitted = True
        
        logger.info(f"Loaded DBSCAN model from {input_path}")
    
    def get_model_info(self):
        """Get model information"""
        if not self.is_fitted:
            return {"status": "not trained"}
        
        return {
            "model_type": "DBSCAN",
            "eps": self.model.eps,
            "min_samples": self.model.min_samples,
            "n_clusters": self.n_clusters_,
            "n_noise_points": self.n_noise_,
            "status": "trained"
        }
