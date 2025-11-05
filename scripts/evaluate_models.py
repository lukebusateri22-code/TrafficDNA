"""
Evaluate trained models on validation and test sets
"""

import argparse
import sys
from pathlib import Path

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
    parser = argparse.ArgumentParser(description='Evaluate TrafficDNA models')
    parser.add_argument('--data-dir', type=str, default='data/processed',
                        help='Directory containing data splits')
    parser.add_argument('--models-dir', type=str, default='models',
                        help='Directory containing trained models')
    parser.add_argument('--config', type=str, default='config/config.yaml',
                        help='Path to config file')
    
    args = parser.parse_args()
    
    # Load config
    config = get_config(args.config)
    
    # Initialize components
    data_loader = DataLoader(config)
    preprocessor = Preprocessor(config)
    ensemble = EnsembleModel(config)
    evaluator = ModelEvaluator()
    
    # Load data
    logger.info("Loading data...")
    try:
        train_df, val_df, test_df = data_loader.load_splits(args.data_dir)
        logger.info(f"✓ Loaded train: {len(train_df)}, val: {len(val_df)}, test: {len(test_df)}")
    except FileNotFoundError:
        logger.error("Data splits not found. Please run preprocessing first.")
        return
    
    # Load preprocessor and models
    logger.info(f"\nLoading models from {args.models_dir}...")
    preprocessor.load(args.models_dir)
    ensemble.load(args.models_dir)
    logger.info("✓ Models loaded successfully")
    
    # Preprocess data
    logger.info("\nPreprocessing data...")
    X_val, y_val = preprocessor.transform(val_df, target_col='label')
    X_test, y_test = preprocessor.transform(test_df, target_col='label')
    
    logger.info(f"✓ Preprocessed data shapes:")
    logger.info(f"  Val: {X_val.shape}, labels: {y_val.shape}")
    logger.info(f"  Test: {X_test.shape}, labels: {y_test.shape}")
    
    # Evaluate on validation set
    logger.info("\n" + "="*60)
    logger.info("VALIDATION SET EVALUATION")
    logger.info("="*60)
    
    val_results = evaluator.evaluate_with_timing(
        ensemble, X_val, y_val, model_name="Ensemble (Validation)"
    )
    
    # Check if targets are met
    evaluator.check_target_metrics(val_results)
    
    # Evaluate on test set
    logger.info("\n" + "="*60)
    logger.info("TEST SET EVALUATION")
    logger.info("="*60)
    
    test_results = evaluator.evaluate_with_timing(
        ensemble, X_test, y_test, model_name="Ensemble (Test)"
    )
    
    # Check if targets are met
    evaluator.check_target_metrics(test_results)
    
    # Compare results
    logger.info("\n" + "="*60)
    logger.info("COMPARISON: Validation vs Test")
    logger.info("="*60)
    logger.info(f"{'Metric':<20} {'Validation':<15} {'Test':<15}")
    logger.info("-" * 50)
    
    for metric in ['f1_score', 'precision', 'recall', 'roc_auc', 'inference_time_ms']:
        val_val = val_results.get(metric, 0)
        test_val = test_results.get(metric, 0)
        logger.info(f"{metric:<20} {val_val:<15.4f} {test_val:<15.4f}")
    
    logger.info("\n✓ Evaluation complete!")


if __name__ == '__main__':
    main()
