"""
Quick demo of TrafficDNA predictions
Shows how to use the trained models programmatically
"""

import sys
from pathlib import Path
import pandas as pd
import numpy as np

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.preprocessing.preprocessor import Preprocessor
from src.models.ensemble_model import EnsembleModel
from src.utils.config_loader import get_config
from src.utils.logger import get_logger

logger = get_logger(__name__)


def main():
    print("="*60)
    print("🧬 TrafficDNA Demo - Anomaly Detection")
    print("="*60)
    print()
    
    # Load config
    config = get_config('config/config.yaml')
    
    # Initialize components
    print("📦 Loading models...")
    preprocessor = Preprocessor(config)
    ensemble = EnsembleModel(config)
    
    # Load trained models
    preprocessor.load('models')
    ensemble.load('models')
    print("✓ Models loaded successfully")
    print()
    
    # Load test data
    print("📊 Loading test data...")
    test_data_path = Path('data/processed/test.csv')
    
    if not test_data_path.exists():
        print("❌ Test data not found. Please run preprocessing first.")
        return
    
    # Load first 20 samples
    df = pd.read_csv(test_data_path, nrows=20)
    actual_labels = df['label'].values if 'label' in df.columns else None
    
    print(f"✓ Loaded {len(df)} samples")
    print()
    
    # Preprocess
    print("🔧 Preprocessing data...")
    X, y = preprocessor.transform(df, target_col='label')
    feature_names = preprocessor.get_feature_names()
    print(f"✓ Preprocessed to {X.shape[1]} features")
    print()
    
    # Make predictions
    print("🔮 Making predictions...")
    predictions = ensemble.predict(X)
    scores = ensemble.predict_proba(X)
    
    # Get individual model predictions
    individual_preds = ensemble.get_individual_predictions(X)
    
    # Get explanations for anomalies
    explanations = ensemble.explain_prediction(X, feature_names)
    
    print("✓ Predictions complete")
    print()
    
    # Display results
    print("="*60)
    print("📊 RESULTS SUMMARY")
    print("="*60)
    print(f"Total Samples: {len(predictions)}")
    print(f"Anomalies Detected: {np.sum(predictions)} ({np.mean(predictions)*100:.1f}%)")
    print(f"Normal Traffic: {len(predictions) - np.sum(predictions)} ({(1-np.mean(predictions))*100:.1f}%)")
    
    if actual_labels is not None:
        accuracy = np.mean(predictions == actual_labels)
        print(f"Accuracy: {accuracy*100:.1f}%")
    
    print()
    
    # Show detailed results for first 5 samples
    print("="*60)
    print("🔍 DETAILED ANALYSIS (First 5 Samples)")
    print("="*60)
    
    for i in range(min(5, len(predictions))):
        print(f"\n📌 Sample {i+1}:")
        print(f"  Prediction: {'🚨 ANOMALY' if predictions[i] else '✅ NORMAL'}")
        print(f"  Anomaly Score: {scores[i]:.3f}")
        
        if actual_labels is not None:
            actual = '🚨 ANOMALY' if actual_labels[i] else '✅ NORMAL'
            match = '✓' if predictions[i] == actual_labels[i] else '✗'
            print(f"  Actual Label: {actual} {match}")
        
        print(f"  Model Votes:")
        print(f"    • Autoencoder: {individual_preds['autoencoder']['predictions'][i]} (score: {individual_preds['autoencoder']['scores'][i]:.3f})")
        print(f"    • Isolation Forest: {individual_preds['isolation_forest']['predictions'][i]} (score: {individual_preds['isolation_forest']['scores'][i]:.3f})")
        print(f"    • DBSCAN: {individual_preds['dbscan']['predictions'][i]} (score: {individual_preds['dbscan']['scores'][i]:.3f})")
        
        if predictions[i]:  # If anomaly, show explanation
            print(f"  Top Contributing Features:")
            for feat in explanations[i]['top_suspicious_features'][:3]:
                print(f"    • {feat['feature']}: {feat['importance']:.3f}")
    
    print()
    print("="*60)
    print("✨ Demo Complete!")
    print("="*60)
    print()
    print("💡 Next Steps:")
    print("  1. Start the API: python scripts/start_api.py")
    print("  2. Start the frontend: cd frontend && npm start")
    print("  3. Open http://localhost:3000")
    print("  4. Upload CSV and analyze!")
    print()


if __name__ == '__main__':
    main()
