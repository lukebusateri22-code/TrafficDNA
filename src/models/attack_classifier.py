"""
Attack Type Classifier
Classifies detected anomalies into specific attack categories
"""

import numpy as np
from sklearn.ensemble import RandomForestClassifier
import joblib
from pathlib import Path
from ..utils.logger import get_logger

logger = get_logger(__name__)


class AttackClassifier:
    """
    Classifies anomalies into attack types:
    - DoS (Denial of Service)
    - Exploits
    - Reconnaissance
    - Fuzzers
    - Generic
    - Backdoor
    - Analysis
    """
    
    def __init__(self):
        self.classifier = None
        self.attack_types = [
            'Normal',
            'DoS',
            'Exploits', 
            'Reconnaissance',
            'Fuzzers',
            'Generic',
            'Backdoor',
            'Analysis',
            'Worms',
            'Shellcode'
        ]
        
        # Attack characteristics (heuristic-based)
        self.attack_patterns = {
            'DoS': {
                'high_rate': True,
                'high_packets': True,
                'low_duration': False,
                'description': 'High volume traffic attempting to overwhelm resources'
            },
            'Exploits': {
                'unusual_ports': True,
                'high_bytes': True,
                'description': 'Attempts to exploit system vulnerabilities'
            },
            'Reconnaissance': {
                'low_bytes': True,
                'many_connections': True,
                'description': 'Scanning and probing for vulnerabilities'
            },
            'Fuzzers': {
                'random_patterns': True,
                'high_variance': True,
                'description': 'Random input testing to find vulnerabilities'
            },
            'Generic': {
                'mixed_patterns': True,
                'description': 'General suspicious activity'
            },
            'Backdoor': {
                'persistent': True,
                'unusual_service': True,
                'description': 'Unauthorized remote access attempts'
            },
            'Analysis': {
                'low_rate': True,
                'targeted': True,
                'description': 'Detailed system analysis and information gathering'
            }
        }
    
    def classify_heuristic(self, features, anomaly_score):
        """
        Heuristic-based classification using feature patterns
        
        Args:
            features: Feature vector (49 features)
            anomaly_score: Anomaly confidence score
            
        Returns:
            dict with attack_type, confidence, description
        """
        if anomaly_score < 0.5:
            return {
                'attack_type': 'Normal',
                'confidence': 1.0 - anomaly_score,
                'description': 'Normal network traffic',
                'severity': 'low'
            }
        
        # Extract key features (assuming standard positions)
        # These are heuristics based on UNSW-NB15 feature patterns
        
        # Simple heuristic rules
        scores = {}
        
        # Check for DoS patterns (high rate, high packets)
        if len(features) > 10:
            rate_indicator = features[9] if len(features) > 9 else 0
            if rate_indicator > 0.7:
                scores['DoS'] = 0.8
        
        # Check for Reconnaissance (many small connections)
        if len(features) > 15:
            connection_indicator = features[5] if len(features) > 5 else 0
            if 0.3 < connection_indicator < 0.6:
                scores['Reconnaissance'] = 0.7
        
        # Check for Exploits (unusual patterns)
        if anomaly_score > 0.8:
            scores['Exploits'] = 0.75
        
        # Check for Fuzzers (high variance)
        variance = np.std(features[:10]) if len(features) > 10 else 0
        if variance > 0.5:
            scores['Fuzzers'] = 0.65
        
        # Default to Generic if no strong pattern
        if not scores:
            scores['Generic'] = 0.6
        
        # Get highest scoring attack type
        attack_type = max(scores, key=scores.get)
        confidence = scores[attack_type]
        
        # Determine severity
        severity = 'high' if anomaly_score > 0.8 else 'medium' if anomaly_score > 0.6 else 'low'
        
        return {
            'attack_type': attack_type,
            'confidence': confidence,
            'description': self.attack_patterns.get(attack_type, {}).get('description', 'Suspicious activity detected'),
            'severity': severity,
            'anomaly_score': float(anomaly_score)
        }
    
    def classify_batch(self, features_array, anomaly_scores):
        """
        Classify multiple samples
        
        Args:
            features_array: Array of feature vectors
            anomaly_scores: Array of anomaly scores
            
        Returns:
            List of classification results
        """
        results = []
        for features, score in zip(features_array, anomaly_scores):
            result = self.classify_heuristic(features, score)
            results.append(result)
        
        return results
    
    def get_attack_statistics(self, classifications):
        """
        Get statistics about detected attacks
        
        Args:
            classifications: List of classification results
            
        Returns:
            Dictionary with attack type counts and percentages
        """
        attack_counts = {}
        total = len(classifications)
        
        for cls in classifications:
            attack_type = cls['attack_type']
            attack_counts[attack_type] = attack_counts.get(attack_type, 0) + 1
        
        statistics = {
            'total_samples': total,
            'attack_breakdown': {},
            'severity_breakdown': {'low': 0, 'medium': 0, 'high': 0}
        }
        
        for attack_type, count in attack_counts.items():
            statistics['attack_breakdown'][attack_type] = {
                'count': count,
                'percentage': (count / total * 100) if total > 0 else 0
            }
        
        # Count severity levels
        for cls in classifications:
            severity = cls.get('severity', 'low')
            statistics['severity_breakdown'][severity] += 1
        
        return statistics
    
    def get_attack_info(self, attack_type):
        """
        Get detailed information about an attack type
        
        Args:
            attack_type: Name of attack type
            
        Returns:
            Dictionary with attack information
        """
        return self.attack_patterns.get(attack_type, {
            'description': 'Unknown attack type'
        })
