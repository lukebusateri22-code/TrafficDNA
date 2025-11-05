"""
Ensemble model combining Autoencoder, Isolation Forest, and DBSCAN
"""

import numpy as np
from pathlib import Path
from .autoencoder_model import AutoencoderModel
from .isolation_forest_model import IsolationForestModel
from .dbscan_model import DBSCANModel
from ..utils.config_loader import get_config
from ..utils.logger import get_logger

logger = get_logger(__name__)


class EnsembleModel:
    """Ensemble anomaly detection combining multiple models"""
    
    def __init__(self, config=None):
        """
        Initialize Ensemble model
        
        Args:
            config: Configuration object (optional)
        """
        self.config = config or get_config()
        self.ensemble_config = self.config.get_ensemble_config()
        
        # Initialize individual models
        self.autoencoder = AutoencoderModel(self.config)
        self.isolation_forest = IsolationForestModel(self.config)
        self.dbscan = DBSCANModel(self.config)
        
        # Ensemble weights
        self.weights = {
            'autoencoder': self.ensemble_config.get('autoencoder_weight', 0.4),
            'isolation_forest': self.ensemble_config.get('isolation_forest_weight', 0.35),
            'dbscan': self.ensemble_config.get('dbscan_weight', 0.25)
        }
        
        # Normalize weights to sum to 1
        total_weight = sum(self.weights.values())
        self.weights = {k: v/total_weight for k, v in self.weights.items()}
        
        self.threshold = self.ensemble_config.get('threshold', 0.5)
        self.is_fitted = False
        
        logger.info(f"Initialized ensemble with weights: {self.weights}")
    
    def train(self, X_train, y_train, X_val=None, y_val=None):
        """
        Train all models in the ensemble
        
        Args:
            X_train: Training features
            y_train: Training labels
            X_val: Validation features (optional)
            y_val: Validation labels (optional)
            
        Returns:
            Dictionary with training results
        """
        logger.info("="*60)
        logger.info("Training Ensemble Model")
        logger.info("="*60)
        
        results = {}
        
        # Train Autoencoder
        logger.info("\n[1/3] Training Autoencoder...")
        try:
            self.autoencoder.train(X_train, y_train, X_val, y_val)
            results['autoencoder'] = 'success'
            logger.info("✓ Autoencoder training complete")
        except Exception as e:
            logger.error(f"✗ Autoencoder training failed: {e}")
            results['autoencoder'] = f'failed: {e}'
        
        # Train Isolation Forest
        logger.info("\n[2/3] Training Isolation Forest...")
        try:
            self.isolation_forest.train(X_train, y_train)
            results['isolation_forest'] = 'success'
            logger.info("✓ Isolation Forest training complete")
        except Exception as e:
            logger.error(f"✗ Isolation Forest training failed: {e}")
            results['isolation_forest'] = f'failed: {e}'
        
        # Train DBSCAN
        logger.info("\n[3/3] Training DBSCAN...")
        try:
            self.dbscan.train(X_train, y_train)
            results['dbscan'] = 'success'
            logger.info("✓ DBSCAN training complete")
        except Exception as e:
            logger.error(f"✗ DBSCAN training failed: {e}")
            results['dbscan'] = f'failed: {e}'
        
        self.is_fitted = True
        
        logger.info("\n" + "="*60)
        logger.info("Ensemble Training Complete")
        logger.info("="*60)
        
        return results
    
    def predict(self, X):
        """
        Predict anomalies using ensemble voting
        
        Args:
            X: Feature array
            
        Returns:
            Binary predictions (1 for anomaly, 0 for normal)
        """
        if not self.is_fitted:
            raise ValueError("Ensemble not trained. Call train() first.")
        
        # Get anomaly scores from each model
        scores = self.predict_proba(X)
        
        # Apply threshold
        predictions = (scores > self.threshold).astype(int)
        
        return predictions
    
    def predict_proba(self, X):
        """
        Predict anomaly scores using weighted ensemble
        
        Args:
            X: Feature array
            
        Returns:
            Anomaly scores (0 to 1, higher = more anomalous)
        """
        if not self.is_fitted:
            raise ValueError("Ensemble not trained. Call train() first.")
        
        # Get scores from each model
        ae_scores = self.autoencoder.predict_proba(X)
        if_scores = self.isolation_forest.predict_proba(X)
        db_scores = self.dbscan.predict_proba(X)
        
        # Weighted combination
        ensemble_scores = (
            self.weights['autoencoder'] * ae_scores +
            self.weights['isolation_forest'] * if_scores +
            self.weights['dbscan'] * db_scores
        )
        
        return ensemble_scores
    
    def get_individual_predictions(self, X):
        """
        Get predictions from each individual model
        
        Args:
            X: Feature array
            
        Returns:
            Dictionary with predictions from each model
        """
        if not self.is_fitted:
            raise ValueError("Ensemble not trained")
        
        return {
            'autoencoder': {
                'predictions': self.autoencoder.predict(X),
                'scores': self.autoencoder.predict_proba(X)
            },
            'isolation_forest': {
                'predictions': self.isolation_forest.predict(X),
                'scores': self.isolation_forest.predict_proba(X)
            },
            'dbscan': {
                'predictions': self.dbscan.predict(X),
                'scores': self.dbscan.predict_proba(X)
            }
        }
    
    def explain_prediction(self, X, feature_names=None):
        """
        Explain why samples were flagged as anomalous
        
        Args:
            X: Feature array (typically anomalous samples)
            feature_names: List of feature names (optional)
            
        Returns:
            Dictionary with explanations
        """
        if not self.is_fitted:
            raise ValueError("Ensemble not trained")
        
        # Get ensemble scores
        ensemble_scores = self.predict_proba(X)
        
        # Get individual model scores
        individual = self.get_individual_predictions(X)
        
        # Get feature importance from autoencoder (most interpretable)
        feature_importance = self.autoencoder.get_feature_importance(X, feature_names)
        
        # Sort features by importance
        sorted_features = sorted(feature_importance.items(), key=lambda x: x[1], reverse=True)
        top_features = sorted_features[:10]  # Top 10 most important features
        
        explanations = []
        for i in range(len(X)):
            explanation = {
                'sample_index': i,
                'ensemble_score': float(ensemble_scores[i]),
                'is_anomaly': bool(ensemble_scores[i] > self.threshold),
                'model_scores': {
                    'autoencoder': float(individual['autoencoder']['scores'][i]),
                    'isolation_forest': float(individual['isolation_forest']['scores'][i]),
                    'dbscan': float(individual['dbscan']['scores'][i])
                },
                'model_votes': {
                    'autoencoder': bool(individual['autoencoder']['predictions'][i]),
                    'isolation_forest': bool(individual['isolation_forest']['predictions'][i]),
                    'dbscan': bool(individual['dbscan']['predictions'][i])
                },
                'top_suspicious_features': [
                    {'feature': feat, 'importance': float(imp)} 
                    for feat, imp in top_features
                ]
            }
            explanations.append(explanation)
        
        return explanations
    
    def get_feature_importance(self, X, feature_names=None):
        """
        Get aggregated feature importance across models
        
        Args:
            X: Feature array
            feature_names: List of feature names (optional)
            
        Returns:
            Dictionary mapping feature names to importance scores
        """
        if not self.is_fitted:
            raise ValueError("Ensemble not trained")
        
        # Get feature importance from autoencoder (primary source)
        ae_importance = self.autoencoder.get_feature_importance(X, feature_names)
        
        # Could also get from Isolation Forest, but it's computationally expensive
        # For now, use autoencoder as it provides the most interpretable results
        
        return ae_importance
    
    def save(self, output_dir='models'):
        """
        Save all ensemble models
        
        Args:
            output_dir: Directory to save models
        """
        if not self.is_fitted:
            logger.warning("Ensemble not trained, nothing to save")
            return
        
        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)
        
        # Save individual models
        self.autoencoder.save(output_dir / 'autoencoder.h5')
        self.isolation_forest.save(output_dir / 'isolation_forest.pkl')
        self.dbscan.save(output_dir / 'dbscan.pkl')
        
        # Save ensemble configuration
        import json
        config_path = output_dir / 'ensemble_config.json'
        with open(config_path, 'w') as f:
            json.dump({
                'weights': self.weights,
                'threshold': self.threshold
            }, f, indent=2)
        
        logger.info(f"Saved ensemble models to {output_dir}")
    
    def load(self, input_dir='models'):
        """
        Load all ensemble models
        
        Args:
            input_dir: Directory containing models
        """
        input_dir = Path(input_dir)
        
        # Load individual models
        self.autoencoder.load(input_dir / 'autoencoder.h5')
        self.isolation_forest.load(input_dir / 'isolation_forest.pkl')
        self.dbscan.load(input_dir / 'dbscan.pkl')
        
        # Load ensemble configuration
        import json
        config_path = input_dir / 'ensemble_config.json'
        if config_path.exists():
            with open(config_path, 'r') as f:
                config = json.load(f)
                self.weights = config['weights']
                self.threshold = config['threshold']
        
        self.is_fitted = True
        logger.info(f"Loaded ensemble models from {input_dir}")
    
    def get_model_info(self):
        """Get information about all models in ensemble"""
        return {
            'ensemble': {
                'weights': self.weights,
                'threshold': self.threshold,
                'status': 'trained' if self.is_fitted else 'not trained'
            },
            'autoencoder': self.autoencoder.get_model_info(),
            'isolation_forest': self.isolation_forest.get_model_info(),
            'dbscan': self.dbscan.get_model_info()
        }
