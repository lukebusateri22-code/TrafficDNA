"""
Complete training pipeline for TrafficDNA models
"""

import sys
from pathlib import Path
import argparse

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.preprocessing.data_loader import DataLoader
from src.preprocessing.preprocessor import Preprocessor
from src.models.ensemble_model import EnsembleModel
from src.evaluation.metrics import ModelEvaluator
from src.utils.config_loader import get_config
from src.utils.logger import get_logger

logger = get_logger(__name__)


def main():
    """Main training pipeline"""
    parser = argparse.ArgumentParser(description='Train TrafficDNA models')
    parser.add_argument('--data-dir', type=str, default='data/processed',
                       help='Directory containing preprocessed data')
    parser.add_argument('--models-dir', type=str, default='models',
                       help='Directory to save trained models')
    parser.add_argument('--skip-preprocessing', action='store_true',
                       help='Skip preprocessing if already done')
    
    args = parser.parse_args()
    
    logger.info("="*70)
    logger.info("TrafficDNA Model Training Pipeline")
    logger.info("="*70)
    
    # Load configuration
    config = get_config()
    
    # Initialize components
    data_loader = DataLoader(config)
    preprocessor = Preprocessor(config)
    ensemble = EnsembleModel(config)
    evaluator = ModelEvaluator()
    
    # Step 1: Load data
    logger.info("\n[Step 1/5] Loading data...")
    try:
        train_df, val_df, test_df = data_loader.load_splits(args.data_dir)
        logger.info(f"✓ Loaded train: {len(train_df)}, val: {len(val_df)}, test: {len(test_df)}")
    except FileNotFoundError:
        logger.error("Data splits not found. Please run preprocessing first.")
        logger.info("Run: python scripts/preprocess_data.py")
        return
    
    # Check class distribution
    logger.info("\nClass distribution:")
    data_loader.get_class_distribution(train_df)
    
    # Step 2: Preprocess data
    logger.info("\n[Step 2/5] Preprocessing data...")
    
    X_train, y_train = preprocessor.fit_transform(train_df, target_col='label')
    X_val, y_val = preprocessor.transform(val_df, target_col='label')
    X_test, y_test = preprocessor.transform(test_df, target_col='label')
    
    logger.info(f"✓ Preprocessed data shapes:")
    logger.info(f"  Train: {X_train.shape}")
    logger.info(f"  Val: {X_val.shape}")
    logger.info(f"  Test: {X_test.shape}")
    
    # Save preprocessor
    preprocessor.save(args.models_dir)
    logger.info(f"✓ Saved preprocessor to {args.models_dir}")
    
    # Step 3: Train ensemble model
    logger.info("\n[Step 3/5] Training ensemble model...")
    
    training_results = ensemble.train(X_train, y_train, X_val, y_val)
    
    logger.info("\nTraining results:")
    for model_name, result in training_results.items():
        logger.info(f"  {model_name}: {result}")
    
    # Save ensemble
    ensemble.save(args.models_dir)
    logger.info(f"✓ Saved ensemble models to {args.models_dir}")
    
    # Step 4: Evaluate on validation set
    logger.info("\n[Step 4/5] Evaluating on validation set...")
    
    val_results = evaluator.evaluate_with_timing(
        ensemble, X_val, y_val, model_name="Ensemble (Validation)"
    )
    
    # Check if targets are met
    evaluator.check_target_metrics(val_results)
    
    # Step 5: Final evaluation on test set
    logger.info("\n[Step 5/5] Final evaluation on test set...")
    
    test_results = evaluator.evaluate_with_timing(
        ensemble, X_test, y_test, model_name="Ensemble (Test)"
    )
    
    # Check if targets are met
    target_check = evaluator.check_target_metrics(test_results)
    
    # Generate detailed report
    logger.info("\n" + evaluator.generate_report(test_results))
    
    # Save results
    import json
    results_path = Path(args.models_dir) / 'evaluation_results.json'
    with open(results_path, 'w') as f:
        json.dump({
            'validation': val_results,
            'test': test_results,
            'target_check': target_check
        }, f, indent=2)
    
    logger.info(f"\n✓ Saved evaluation results to {results_path}")
    
    # Final summary
    logger.info("\n" + "="*70)
    logger.info("Training Complete!")
    logger.info("="*70)
    logger.info(f"\nTest Set Performance:")
    logger.info(f"  F1-Score: {test_results['f1_score']:.4f} (target: 0.85)")
    logger.info(f"  ROC-AUC: {test_results.get('roc_auc', 0):.4f} (target: 0.90)")
    logger.info(f"  Precision: {test_results['precision']:.4f} (target: 0.85)")
    logger.info(f"  Recall: {test_results['recall']:.4f} (target: 0.80)")
    logger.info(f"  Inference Time: {test_results['avg_inference_time_ms']:.2f} ms/sample")
    
    if target_check['all_passed']:
        logger.info("\n🎉 All performance targets met!")
    else:
        logger.info("\n⚠️  Some performance targets not met. Consider:")
        logger.info("  - Adjusting ensemble weights")
        logger.info("  - Tuning model hyperparameters")
        logger.info("  - Adding more training data")
        logger.info("  - Feature engineering")
    
    logger.info(f"\nModels saved to: {args.models_dir}")
    logger.info("Ready to deploy! Run: python src/api/app.py")


if __name__ == '__main__':
    main()
