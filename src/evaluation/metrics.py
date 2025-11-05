"""
Model evaluation metrics for anomaly detection
"""

import numpy as np
from sklearn.metrics import (
    precision_score, recall_score, f1_score, 
    roc_auc_score, average_precision_score,
    confusion_matrix, classification_report
)
import time
from ..utils.logger import get_logger

logger = get_logger(__name__)


class ModelEvaluator:
    """Evaluate anomaly detection models"""
    
    def __init__(self):
        """Initialize evaluator"""
        self.results = {}
    
    def evaluate(self, y_true, y_pred, y_scores=None, model_name="Model"):
        """
        Comprehensive evaluation of model predictions
        
        Args:
            y_true: True labels
            y_pred: Predicted labels
            y_scores: Prediction scores/probabilities (optional)
            model_name: Name of model being evaluated
            
        Returns:
            Dictionary with evaluation metrics
        """
        logger.info(f"Evaluating {model_name}...")
        
        results = {
            'model_name': model_name,
            'n_samples': len(y_true),
            'n_anomalies_true': int(np.sum(y_true)),
            'n_anomalies_pred': int(np.sum(y_pred))
        }
        
        # Basic metrics
        results['precision'] = float(precision_score(y_true, y_pred, zero_division=0))
        results['recall'] = float(recall_score(y_true, y_pred, zero_division=0))
        results['f1_score'] = float(f1_score(y_true, y_pred, zero_division=0))
        
        # Confusion matrix
        tn, fp, fn, tp = confusion_matrix(y_true, y_pred).ravel()
        results['confusion_matrix'] = {
            'true_negatives': int(tn),
            'false_positives': int(fp),
            'false_negatives': int(fn),
            'true_positives': int(tp)
        }
        
        # Additional metrics
        results['accuracy'] = float((tp + tn) / (tp + tn + fp + fn))
        results['false_positive_rate'] = float(fp / (fp + tn)) if (fp + tn) > 0 else 0
        results['false_negative_rate'] = float(fn / (fn + tp)) if (fn + tp) > 0 else 0
        
        # Score-based metrics (if scores provided)
        if y_scores is not None:
            try:
                results['roc_auc'] = float(roc_auc_score(y_true, y_scores))
            except Exception as e:
                logger.warning(f"Could not calculate ROC-AUC: {e}")
                results['roc_auc'] = None
            
            try:
                results['average_precision'] = float(average_precision_score(y_true, y_scores))
            except Exception as e:
                logger.warning(f"Could not calculate Average Precision: {e}")
                results['average_precision'] = None
        
        # Log results
        logger.info(f"\n{model_name} Evaluation Results:")
        logger.info(f"  Precision: {results['precision']:.4f}")
        logger.info(f"  Recall: {results['recall']:.4f}")
        logger.info(f"  F1-Score: {results['f1_score']:.4f}")
        if 'roc_auc' in results and results['roc_auc'] is not None:
            logger.info(f"  ROC-AUC: {results['roc_auc']:.4f}")
        if 'average_precision' in results and results['average_precision'] is not None:
            logger.info(f"  Average Precision: {results['average_precision']:.4f}")
        logger.info(f"  Accuracy: {results['accuracy']:.4f}")
        
        self.results[model_name] = results
        return results
    
    def evaluate_with_timing(self, model, X_test, y_test, model_name="Model"):
        """
        Evaluate model with inference time measurement
        
        Args:
            model: Model object with predict and predict_proba methods
            X_test: Test features
            y_test: Test labels
            model_name: Name of model
            
        Returns:
            Dictionary with evaluation metrics including timing
        """
        # Measure inference time
        start_time = time.time()
        y_pred = model.predict(X_test)
        inference_time = time.time() - start_time
        
        # Get scores if available
        try:
            y_scores = model.predict_proba(X_test)
        except:
            y_scores = None
        
        # Evaluate
        results = self.evaluate(y_test, y_pred, y_scores, model_name)
        
        # Add timing information
        results['total_inference_time'] = float(inference_time)
        results['avg_inference_time_ms'] = float((inference_time / len(X_test)) * 1000)
        
        logger.info(f"  Inference Time: {results['total_inference_time']:.4f}s total, "
                   f"{results['avg_inference_time_ms']:.2f}ms per sample")
        
        return results
    
    def compare_models(self, results_list):
        """
        Compare multiple model results
        
        Args:
            results_list: List of result dictionaries from evaluate()
            
        Returns:
            Comparison summary
        """
        if not results_list:
            return {}
        
        comparison = {
            'models': [r['model_name'] for r in results_list],
            'metrics': {}
        }
        
        # Compare key metrics
        metrics_to_compare = ['precision', 'recall', 'f1_score', 'roc_auc', 'average_precision']
        
        for metric in metrics_to_compare:
            values = []
            for result in results_list:
                if metric in result and result[metric] is not None:
                    values.append(result[metric])
                else:
                    values.append(None)
            
            if any(v is not None for v in values):
                comparison['metrics'][metric] = {
                    'values': values,
                    'best_model': results_list[np.nanargmax(values)]['model_name'] if values else None
                }
        
        logger.info("\nModel Comparison:")
        for metric, data in comparison['metrics'].items():
            logger.info(f"  {metric}:")
            for model_name, value in zip(comparison['models'], data['values']):
                if value is not None:
                    logger.info(f"    {model_name}: {value:.4f}")
            if data['best_model']:
                logger.info(f"    → Best: {data['best_model']}")
        
        return comparison
    
    def check_target_metrics(self, results, targets=None):
        """
        Check if model meets target performance metrics
        
        Args:
            results: Results dictionary from evaluate()
            targets: Dictionary with target values (optional)
            
        Returns:
            Dictionary with pass/fail for each target
        """
        if targets is None:
            # Default targets from project requirements
            targets = {
                'f1_score': 0.85,
                'roc_auc': 0.90,
                'precision': 0.85,
                'recall': 0.80
            }
        
        checks = {}
        all_passed = True
        
        logger.info(f"\nTarget Metrics Check for {results['model_name']}:")
        
        for metric, target in targets.items():
            if metric in results and results[metric] is not None:
                actual = results[metric]
                passed = actual >= target
                checks[metric] = {
                    'target': target,
                    'actual': actual,
                    'passed': passed
                }
                
                status = "✓ PASS" if passed else "✗ FAIL"
                logger.info(f"  {metric}: {actual:.4f} (target: {target:.4f}) {status}")
                
                if not passed:
                    all_passed = False
            else:
                checks[metric] = {
                    'target': target,
                    'actual': None,
                    'passed': False
                }
                logger.info(f"  {metric}: N/A (target: {target:.4f}) ✗ FAIL")
                all_passed = False
        
        checks['all_passed'] = all_passed
        
        if all_passed:
            logger.info("  → All targets met! ✓")
        else:
            logger.info("  → Some targets not met ✗")
        
        return checks
    
    def generate_report(self, results):
        """
        Generate detailed evaluation report
        
        Args:
            results: Results dictionary from evaluate()
            
        Returns:
            Formatted report string
        """
        report = []
        report.append("="*60)
        report.append(f"Evaluation Report: {results['model_name']}")
        report.append("="*60)
        report.append("")
        
        # Dataset info
        report.append("Dataset Information:")
        report.append(f"  Total Samples: {results['n_samples']}")
        report.append(f"  True Anomalies: {results['n_anomalies_true']} "
                     f"({results['n_anomalies_true']/results['n_samples']*100:.2f}%)")
        report.append(f"  Predicted Anomalies: {results['n_anomalies_pred']} "
                     f"({results['n_anomalies_pred']/results['n_samples']*100:.2f}%)")
        report.append("")
        
        # Performance metrics
        report.append("Performance Metrics:")
        report.append(f"  Precision: {results['precision']:.4f}")
        report.append(f"  Recall: {results['recall']:.4f}")
        report.append(f"  F1-Score: {results['f1_score']:.4f}")
        report.append(f"  Accuracy: {results['accuracy']:.4f}")
        
        if 'roc_auc' in results and results['roc_auc'] is not None:
            report.append(f"  ROC-AUC: {results['roc_auc']:.4f}")
        if 'average_precision' in results and results['average_precision'] is not None:
            report.append(f"  Average Precision: {results['average_precision']:.4f}")
        
        report.append("")
        
        # Confusion matrix
        cm = results['confusion_matrix']
        report.append("Confusion Matrix:")
        report.append(f"  True Negatives:  {cm['true_negatives']:6d}")
        report.append(f"  False Positives: {cm['false_positives']:6d}")
        report.append(f"  False Negatives: {cm['false_negatives']:6d}")
        report.append(f"  True Positives:  {cm['true_positives']:6d}")
        report.append("")
        
        # Error rates
        report.append("Error Rates:")
        report.append(f"  False Positive Rate: {results['false_positive_rate']:.4f}")
        report.append(f"  False Negative Rate: {results['false_negative_rate']:.4f}")
        
        # Timing info
        if 'avg_inference_time_ms' in results:
            report.append("")
            report.append("Performance:")
            report.append(f"  Average Inference Time: {results['avg_inference_time_ms']:.2f} ms/sample")
        
        report.append("")
        report.append("="*60)
        
        return "\n".join(report)
