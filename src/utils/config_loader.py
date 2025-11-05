"""
Configuration loader utility for TrafficDNA
"""

import yaml
import os
from pathlib import Path


class Config:
    """Configuration manager for TrafficDNA"""
    
    def __init__(self, config_path=None):
        """
        Load configuration from YAML file
        
        Args:
            config_path: Path to config.yaml file. If None, looks in project root.
        """
        if config_path is None:
            # Look for config.yaml in project root
            current_dir = Path(__file__).resolve().parent
            project_root = current_dir.parent.parent
            config_path = project_root / "config.yaml"
        
        self.config_path = Path(config_path)
        self.config = self._load_config()
    
    def _load_config(self):
        """Load YAML configuration file"""
        if not self.config_path.exists():
            raise FileNotFoundError(f"Configuration file not found: {self.config_path}")
        
        with open(self.config_path, 'r') as f:
            config = yaml.safe_load(f)
        
        return config
    
    def get(self, key_path, default=None):
        """
        Get configuration value using dot notation
        
        Args:
            key_path: Dot-separated path to config value (e.g., 'models.autoencoder.epochs')
            default: Default value if key not found
            
        Returns:
            Configuration value or default
        """
        keys = key_path.split('.')
        value = self.config
        
        try:
            for key in keys:
                value = value[key]
            return value
        except (KeyError, TypeError):
            return default
    
    def get_data_config(self):
        """Get data configuration"""
        return self.config.get('data', {})
    
    def get_preprocessing_config(self):
        """Get preprocessing configuration"""
        return self.config.get('preprocessing', {})
    
    def get_model_config(self, model_name):
        """
        Get specific model configuration
        
        Args:
            model_name: Name of model (e.g., 'isolation_forest', 'autoencoder')
        """
        return self.config.get('models', {}).get(model_name, {})
    
    def get_ensemble_config(self):
        """Get ensemble configuration"""
        return self.config.get('models', {}).get('ensemble', {})
    
    def get_api_config(self):
        """Get API configuration"""
        return self.config.get('api', {})
    
    def get_evaluation_config(self):
        """Get evaluation configuration"""
        return self.config.get('evaluation', {})
    
    def get_features_config(self):
        """Get features configuration"""
        return self.config.get('features', {})
    
    def __getitem__(self, key):
        """Allow dictionary-style access"""
        return self.config[key]
    
    def __repr__(self):
        return f"Config(path={self.config_path})"


# Global config instance
_config = None


def get_config(config_path=None):
    """
    Get global configuration instance (singleton pattern)
    
    Args:
        config_path: Path to config file (only used on first call)
        
    Returns:
        Config instance
    """
    global _config
    if _config is None:
        _config = Config(config_path)
    return _config


def reload_config(config_path=None):
    """
    Force reload of configuration
    
    Args:
        config_path: Path to config file
        
    Returns:
        New Config instance
    """
    global _config
    _config = Config(config_path)
    return _config
