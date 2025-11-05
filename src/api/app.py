"""
Flask API application for TrafficDNA
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
import numpy as np
import pandas as pd
from pathlib import Path
import sys

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

from src.models.ensemble_model import EnsembleModel
from src.models.attack_classifier import AttackClassifier
from src.preprocessing.preprocessor import Preprocessor
from src.utils.config_loader import get_config
from src.utils.logger import get_logger

logger = get_logger(__name__)


def create_app(config_path=None):
    """
    Create and configure Flask application
    
    Args:
        config_path: Path to config file (optional)
        
    Returns:
        Flask app instance
    """
    app = Flask(__name__)
    CORS(app)
    
    # Load configuration
    config = get_config(config_path)
    api_config = config.get_api_config()
    
    # Initialize models and preprocessor (will be loaded from disk)
    app.ensemble_model = None
    app.preprocessor = None
    app.feature_names = None
    app.attack_classifier = AttackClassifier()
    
    @app.route('/health', methods=['GET'])
    def health_check():
        """Health check endpoint"""
        return jsonify({
            'status': 'healthy',
            'service': 'TrafficDNA API',
            'models_loaded': app.ensemble_model is not None
        })
    
    @app.route('/load_models', methods=['POST'])
    def load_models():
        """Load trained models and preprocessor"""
        try:
            data = request.get_json() or {}
            models_dir = data.get('models_dir', 'models')
            
            logger.info(f"Loading models from {models_dir}...")
            
            # Load preprocessor
            app.preprocessor = Preprocessor(config)
            app.preprocessor.load(models_dir)
            app.feature_names = app.preprocessor.get_feature_names()
            
            # Load ensemble model
            app.ensemble_model = EnsembleModel(config)
            app.ensemble_model.load(models_dir)
            
            logger.info("Models loaded successfully")
            
            return jsonify({
                'status': 'success',
                'message': 'Models loaded successfully',
                'model_info': app.ensemble_model.get_model_info(),
                'n_features': len(app.feature_names)
            })
        
        except Exception as e:
            logger.error(f"Error loading models: {e}")
            return jsonify({
                'status': 'error',
                'message': str(e)
            }), 500
    
    @app.route('/predict', methods=['POST'])
    def predict():
        """
        Predict anomalies in network traffic
        
        Expected JSON format:
        {
            "data": [
                {"feature1": value1, "feature2": value2, ...},
                ...
            ]
        }
        
        Returns:
        {
            "predictions": [0, 1, 0, ...],
            "scores": [0.1, 0.9, 0.2, ...],
            "n_samples": 100,
            "n_anomalies": 15
        }
        """
        if app.ensemble_model is None or app.preprocessor is None:
            return jsonify({
                'status': 'error',
                'message': 'Models not loaded. Call /load_models first.'
            }), 400
        
        try:
            data = request.get_json()
            
            if 'data' not in data:
                return jsonify({
                    'status': 'error',
                    'message': 'Missing "data" field in request'
                }), 400
            
            # Convert to DataFrame
            df = pd.DataFrame(data['data'])
            
            # Preprocess
            X, _ = app.preprocessor.transform(df, target_col=None)
            
            # Predict
            predictions = app.ensemble_model.predict(X)
            scores = app.ensemble_model.predict_proba(X)
            
            # Get PCA visualization coordinates
            pca_coords = app.preprocessor.get_pca_visualization(X, fit=False)
            pca_clean = [[float(x) if not np.isnan(x) else 0.0 for x in row] for row in pca_coords]
            
            # Replace NaN with None for JSON serialization
            scores_clean = [float(s) if not np.isnan(s) else 0.0 for s in scores]
            
            response = {
                'status': 'success',
                'predictions': predictions.tolist(),
                'scores': scores_clean,
                'pca_coordinates': pca_clean,
                'n_samples': len(predictions),
                'n_anomalies': int(np.sum(predictions))
            }
            
            return jsonify(response)
        
        except Exception as e:
            logger.error(f"Error in prediction: {e}")
            return jsonify({
                'status': 'error',
                'message': str(e)
            }), 500
    
    @app.route('/analyze', methods=['POST'])
    def analyze():
        """
        Detailed analysis with explanations
        
        Expected JSON format:
        {
            "data": [
                {"feature1": value1, "feature2": value2, ...},
                ...
            ],
            "top_n_features": 10  # optional, default 10
        }
        
        Returns detailed explanations for each sample
        """
        if app.ensemble_model is None or app.preprocessor is None:
            return jsonify({
                'status': 'error',
                'message': 'Models not loaded. Call /load_models first.'
            }), 400
        
        try:
            data = request.get_json()
            
            if 'data' not in data:
                return jsonify({
                    'status': 'error',
                    'message': 'Missing "data" field in request'
                }), 400
            
            top_n = data.get('top_n_features', 10)
            
            # Convert to DataFrame
            df = pd.DataFrame(data['data'])
            
            # Preprocess
            X, _ = app.preprocessor.transform(df, target_col=None)
            
            # Get predictions and explanations
            predictions = app.ensemble_model.predict(X)
            scores = app.ensemble_model.predict_proba(X)
            
            # Get individual model predictions
            individual_preds = app.ensemble_model.get_individual_predictions(X)
            
            # Get explanations
            explanations = app.ensemble_model.explain_prediction(X, app.feature_names)
            
            # Get PCA coordinates
            pca_coords = app.preprocessor.get_pca_visualization(X, fit=False)
            
            # Build detailed response
            results = []
            for i in range(len(X)):
                result = {
                    'sample_index': i,
                    'is_anomaly': bool(predictions[i]),
                    'anomaly_score': float(scores[i]) if not np.isnan(scores[i]) else 0.0,
                    'pca_coordinates': [float(x) if not np.isnan(x) else 0.0 for x in pca_coords[i]] if isinstance(pca_coords[i], (list, np.ndarray)) else [0.0, 0.0],
                    'model_scores': {
                        'autoencoder': float(individual_preds['autoencoder']['scores'][i]),
                        'isolation_forest': float(individual_preds['isolation_forest']['scores'][i]),
                        'dbscan': float(individual_preds['dbscan']['scores'][i])
                    },
                    'model_votes': {
                        'autoencoder': bool(individual_preds['autoencoder']['predictions'][i]),
                        'isolation_forest': bool(individual_preds['isolation_forest']['predictions'][i]),
                        'dbscan': bool(individual_preds['dbscan']['predictions'][i])
                    },
                    'explanation': explanations[i]
                }
                results.append(result)
            
            # Classify attack types for anomalies
            attack_classifications = app.attack_classifier.classify_batch(X, scores)
            attack_stats = app.attack_classifier.get_attack_statistics(attack_classifications)
            
            # Add attack classification to each result
            for i, result in enumerate(results):
                result['attack_classification'] = attack_classifications[i]
            
            response = {
                'status': 'success',
                'results': results,
                'n_samples': len(predictions),
                'n_anomalies': int(np.sum(predictions)),
                'ensemble_weights': app.ensemble_model.weights,
                'attack_statistics': attack_stats
            }
            
            return jsonify(response)
        
        except Exception as e:
            logger.error(f"Error in analysis: {e}")
            return jsonify({
                'status': 'error',
                'message': str(e)
            }), 500
    
    @app.route('/model_info', methods=['GET'])
    def model_info():
        """Get information about loaded models"""
        if app.ensemble_model is None:
            return jsonify({
                'status': 'error',
                'message': 'Models not loaded'
            }), 400
        
        try:
            info = app.ensemble_model.get_model_info()
            info['n_features'] = len(app.feature_names) if app.feature_names else 0
            info['feature_names'] = app.feature_names[:20] if app.feature_names else []  # First 20
            
            return jsonify({
                'status': 'success',
                'model_info': info
            })
        
        except Exception as e:
            logger.error(f"Error getting model info: {e}")
            return jsonify({
                'status': 'error',
                'message': str(e)
            }), 500
    
    @app.route('/batch_predict', methods=['POST'])
    def batch_predict():
        """
        Batch prediction for large datasets
        
        Expected JSON format:
        {
            "file_path": "path/to/data.csv"
        }
        
        Or:
        {
            "data": [...],
            "batch_size": 1000
        }
        """
        if app.ensemble_model is None or app.preprocessor is None:
            return jsonify({
                'status': 'error',
                'message': 'Models not loaded. Call /load_models first.'
            }), 400
        
        try:
            data = request.get_json()
            batch_size = data.get('batch_size', 1000)
            max_batch_size = api_config.get('max_batch_size', 1000)
            
            if batch_size > max_batch_size:
                return jsonify({
                    'status': 'error',
                    'message': f'Batch size exceeds maximum of {max_batch_size}'
                }), 400
            
            # Load data
            if 'file_path' in data:
                df = pd.read_csv(data['file_path'])
            elif 'data' in data:
                df = pd.DataFrame(data['data'])
            else:
                return jsonify({
                    'status': 'error',
                    'message': 'Must provide either "file_path" or "data"'
                }), 400
            
            # Process in batches
            all_predictions = []
            all_scores = []
            
            for i in range(0, len(df), batch_size):
                batch_df = df.iloc[i:i+batch_size]
                X_batch, _ = app.preprocessor.transform(batch_df, target_col=None)
                
                preds = app.ensemble_model.predict(X_batch)
                scores = app.ensemble_model.predict_proba(X_batch)
                
                all_predictions.extend(preds.tolist())
                all_scores.extend(scores.tolist())
            
            response = {
                'status': 'success',
                'predictions': all_predictions,
                'scores': all_scores,
                'n_samples': len(all_predictions),
                'n_anomalies': int(np.sum(all_predictions)),
                'anomaly_rate': float(np.mean(all_predictions))
            }
            
            return jsonify(response)
        
        except Exception as e:
            logger.error(f"Error in batch prediction: {e}")
            return jsonify({
                'status': 'error',
                'message': str(e)
            }), 500
    
    return app


def main():
    """Run Flask application"""
    config = get_config()
    api_config = config.get_api_config()
    
    app = create_app()
    
    host = api_config.get('host', '0.0.0.0')
    port = api_config.get('port', 5000)
    debug = api_config.get('debug', True)
    
    logger.info(f"Starting TrafficDNA API on {host}:{port}")
    logger.info("API Endpoints:")
    logger.info("  GET  /health - Health check")
    logger.info("  POST /load_models - Load trained models")
    logger.info("  POST /predict - Predict anomalies")
    logger.info("  POST /analyze - Detailed analysis with explanations")
    logger.info("  GET  /model_info - Get model information")
    logger.info("  POST /batch_predict - Batch prediction")
    
    app.run(host=host, port=port, debug=debug)


if __name__ == '__main__':
    main()
