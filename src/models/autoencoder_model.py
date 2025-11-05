"""
Autoencoder model for anomaly detection
"""

import numpy as np
import tensorflow as tf
from tensorflow import keras
from tensorflow.keras import layers, models, callbacks
from pathlib import Path
from ..utils.config_loader import get_config
from ..utils.logger import get_logger

logger = get_logger(__name__)


class AutoencoderModel:
    """Autoencoder for learning normal network traffic patterns"""
    
    def __init__(self, config=None):
        """
        Initialize Autoencoder model
        
        Args:
            config: Configuration object (optional)
        """
        self.config = config or get_config()
        self.model_config = self.config.get_model_config('autoencoder')
        self.model = None
        self.encoder = None
        self.decoder = None
        self.history = None
        self.is_fitted = False
        self.threshold = None
        
    def build_model(self, input_dim):
        """
        Build autoencoder architecture
        
        Args:
            input_dim: Number of input features
            
        Returns:
            Compiled autoencoder model
        """
        encoding_dim = self.model_config.get('encoding_dim', 32)
        hidden_layers = self.model_config.get('hidden_layers', [64, 32, 16])
        activation = self.model_config.get('activation', 'relu')
        output_activation = self.model_config.get('output_activation', 'sigmoid')
        
        # Input layer
        input_layer = layers.Input(shape=(input_dim,))
        
        # Encoder
        encoded = input_layer
        for units in hidden_layers:
            encoded = layers.Dense(units, activation=activation)(encoded)
            encoded = layers.BatchNormalization()(encoded)
            encoded = layers.Dropout(0.2)(encoded)
        
        # Bottleneck (latent representation - the "DNA")
        encoded = layers.Dense(encoding_dim, activation=activation, name='bottleneck')(encoded)
        
        # Decoder (mirror of encoder)
        decoded = encoded
        for units in reversed(hidden_layers):
            decoded = layers.Dense(units, activation=activation)(decoded)
            decoded = layers.BatchNormalization()(decoded)
            decoded = layers.Dropout(0.2)(decoded)
        
        # Output layer
        decoded = layers.Dense(input_dim, activation=output_activation)(decoded)
        
        # Full autoencoder
        self.model = models.Model(inputs=input_layer, outputs=decoded, name='autoencoder')
        
        # Encoder model (for getting latent representations)
        self.encoder = models.Model(inputs=input_layer, outputs=encoded, name='encoder')
        
        # Compile
        optimizer = self.model_config.get('optimizer', 'adam')
        loss = self.model_config.get('loss', 'mse')
        
        self.model.compile(
            optimizer=optimizer,
            loss=loss,
            metrics=['mae']
        )
        
        logger.info(f"Built autoencoder: {input_dim} -> {hidden_layers} -> {encoding_dim} -> {hidden_layers[::-1]} -> {input_dim}")
        logger.info(f"Total parameters: {self.model.count_params():,}")
        
        return self.model
    
    def train(self, X_train, y_train=None, X_val=None, y_val=None):
        """
        Train autoencoder on normal traffic
        
        Args:
            X_train: Training features
            y_train: Training labels (optional, used to filter normal traffic)
            X_val: Validation features (optional)
            y_val: Validation labels (optional)
            
        Returns:
            Training history
        """
        if self.model is None:
            self.build_model(input_dim=X_train.shape[1])
        
        # Filter to normal traffic only (label=0)
        if y_train is not None:
            normal_mask = y_train == 0
            X_train_normal = X_train[normal_mask]
            logger.info(f"Training on {X_train_normal.shape[0]} normal samples (filtered from {X_train.shape[0]} total)")
        else:
            X_train_normal = X_train
        
        if X_val is not None and y_val is not None:
            normal_mask_val = y_val == 0
            X_val_normal = X_val[normal_mask_val]
            validation_data = (X_val_normal, X_val_normal)
            logger.info(f"Validation on {X_val_normal.shape[0]} normal samples")
        elif X_val is not None:
            validation_data = (X_val, X_val)
        else:
            validation_data = None
        
        # Training parameters
        epochs = self.model_config.get('epochs', 50)
        batch_size = self.model_config.get('batch_size', 256)
        patience = self.model_config.get('early_stopping_patience', 5)
        
        # Callbacks
        callback_list = [
            callbacks.EarlyStopping(
                monitor='val_loss' if validation_data else 'loss',
                patience=patience,
                restore_best_weights=True,
                verbose=1
            ),
            callbacks.ReduceLROnPlateau(
                monitor='val_loss' if validation_data else 'loss',
                factor=0.5,
                patience=3,
                min_lr=1e-6,
                verbose=1
            )
        ]
        
        logger.info(f"Training autoencoder for up to {epochs} epochs...")
        
        # Train (autoencoder learns to reconstruct input)
        self.history = self.model.fit(
            X_train_normal, X_train_normal,
            epochs=epochs,
            batch_size=batch_size,
            validation_data=validation_data,
            callbacks=callback_list,
            verbose=1
        )
        
        # Calculate reconstruction error threshold on training data
        train_reconstructions = self.model.predict(X_train_normal, verbose=0)
        train_mse = np.mean(np.square(X_train_normal - train_reconstructions), axis=1)
        
        # Set threshold at 95th percentile of normal traffic reconstruction error
        self.threshold = np.percentile(train_mse, 95)
        logger.info(f"Set anomaly threshold at 95th percentile: {self.threshold:.6f}")
        
        self.is_fitted = True
        logger.info("Autoencoder training complete")
        
        return self.history
    
    def predict(self, X):
        """
        Predict anomalies based on reconstruction error
        
        Args:
            X: Feature array
            
        Returns:
            Binary predictions (1 for anomaly, 0 for normal)
        """
        if not self.is_fitted:
            raise ValueError("Model not trained. Call train() first.")
        
        # Get reconstruction error
        reconstruction_errors = self.get_reconstruction_error(X)
        
        # Classify based on threshold
        predictions = (reconstruction_errors > self.threshold).astype(int)
        
        return predictions
    
    def predict_proba(self, X):
        """
        Predict anomaly scores based on reconstruction error
        
        Args:
            X: Feature array
            
        Returns:
            Anomaly scores (0 to 1, higher = more anomalous)
        """
        if not self.is_fitted:
            raise ValueError("Model not trained. Call train() first.")
        
        # Get reconstruction error
        reconstruction_errors = self.get_reconstruction_error(X)
        
        # Normalize to 0-1 range
        scores = reconstruction_errors / (self.threshold * 2)  # Scale relative to threshold
        scores = np.clip(scores, 0, 1)  # Clip to [0, 1]
        
        return scores
    
    def get_reconstruction_error(self, X):
        """
        Calculate reconstruction error (MSE) for each sample
        
        Args:
            X: Feature array
            
        Returns:
            Array of reconstruction errors
        """
        if not self.is_fitted:
            raise ValueError("Model not trained")
        
        # Reconstruct input
        reconstructions = self.model.predict(X, verbose=0)
        
        # Calculate MSE per sample
        mse = np.mean(np.square(X - reconstructions), axis=1)
        
        return mse
    
    def get_feature_reconstruction_error(self, X):
        """
        Calculate per-feature reconstruction error
        
        Args:
            X: Feature array
            
        Returns:
            Array of shape (n_samples, n_features) with per-feature errors
        """
        if not self.is_fitted:
            raise ValueError("Model not trained")
        
        # Reconstruct input
        reconstructions = self.model.predict(X, verbose=0)
        
        # Calculate squared error per feature
        feature_errors = np.square(X - reconstructions)
        
        return feature_errors
    
    def encode(self, X):
        """
        Get latent representation (the "DNA profile")
        
        Args:
            X: Feature array
            
        Returns:
            Encoded representation
        """
        if not self.is_fitted:
            raise ValueError("Model not trained")
        
        return self.encoder.predict(X, verbose=0)
    
    def get_feature_importance(self, X, feature_names=None):
        """
        Get feature importance based on reconstruction error
        
        Args:
            X: Feature array (typically anomalous samples)
            feature_names: List of feature names (optional)
            
        Returns:
            Dictionary mapping feature names to importance scores
        """
        if not self.is_fitted:
            raise ValueError("Model not trained")
        
        # Get per-feature reconstruction errors
        feature_errors = self.get_feature_reconstruction_error(X)
        
        # Average across samples
        avg_errors = np.mean(feature_errors, axis=0)
        
        # Normalize to sum to 1
        importances = avg_errors / (avg_errors.sum() + 1e-8)
        
        if feature_names is None:
            feature_names = [f"feature_{i}" for i in range(X.shape[1])]
        
        return dict(zip(feature_names, importances))
    
    def save(self, output_path='models/autoencoder.h5'):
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
        
        # Save full model
        self.model.save(output_path)
        
        # Save threshold
        import json
        threshold_path = output_path.parent / 'autoencoder_threshold.json'
        with open(threshold_path, 'w') as f:
            json.dump({'threshold': float(self.threshold)}, f)
        
        logger.info(f"Saved autoencoder model to {output_path}")
    
    def load(self, input_path='models/autoencoder.h5'):
        """
        Load model from disk
        
        Args:
            input_path: Path to load model from
        """
        input_path = Path(input_path)
        
        if not input_path.exists():
            raise FileNotFoundError(f"Model file not found: {input_path}")
        
        # Load full model with custom objects
        from keras import losses, metrics
        custom_objects = {
            'mse': losses.MeanSquaredError(),
            'mae': metrics.MeanAbsoluteError()
        }
        self.model = keras.models.load_model(input_path, custom_objects=custom_objects, compile=False)
        
        # Recompile the model
        self.model.compile(
            optimizer='adam',
            loss='mse',
            metrics=['mae']
        )
        
        # Recreate encoder
        self.encoder = models.Model(
            inputs=self.model.input,
            outputs=self.model.get_layer('bottleneck').output
        )
        
        # Load threshold
        import json
        threshold_path = input_path.parent / 'autoencoder_threshold.json'
        if threshold_path.exists():
            with open(threshold_path, 'r') as f:
                data = json.load(f)
                self.threshold = data['threshold']
        else:
            logger.warning("Threshold file not found, using default")
            self.threshold = 0.1
        
        self.is_fitted = True
        logger.info(f"Loaded autoencoder model from {input_path}")
    
    def get_model_info(self):
        """Get model information"""
        if not self.is_fitted:
            return {"status": "not trained"}
        
        return {
            "model_type": "Autoencoder",
            "input_dim": self.model.input_shape[1],
            "encoding_dim": self.model_config.get('encoding_dim', 32),
            "total_parameters": int(self.model.count_params()),
            "threshold": float(self.threshold) if self.threshold else None,
            "status": "trained"
        }
