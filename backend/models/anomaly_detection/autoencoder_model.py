"""
Autoencoder Model for Anomaly Detection
Detects abnormal campus activities by learning normal behavior patterns
"""
import numpy as np
import tensorflow as tf
from tensorflow import keras
from tensorflow.keras import layers
from sklearn.preprocessing import StandardScaler
import joblib
import os


class AnomalyDetector:
    """Autoencoder-based anomaly detector for campus safety"""
    
    def __init__(self, input_dim=10):
        self.input_dim = input_dim
        self.model = None
        self.scaler = StandardScaler()
        self.threshold = None
        
    def build_autoencoder(self):
        """Build autoencoder architecture"""
        # Encoder
        input_layer = layers.Input(shape=(self.input_dim,))
        encoded = layers.Dense(64, activation='relu')(input_layer)
        encoded = layers.Dropout(0.2)(encoded)
        encoded = layers.Dense(32, activation='relu')(encoded)
        encoded = layers.Dropout(0.2)(encoded)
        encoded = layers.Dense(16, activation='relu')(encoded)
        
        # Bottleneck
        bottleneck = layers.Dense(8, activation='relu')(encoded)
        
        # Decoder
        decoded = layers.Dense(16, activation='relu')(bottleneck)
        decoded = layers.Dropout(0.2)(decoded)
        decoded = layers.Dense(32, activation='relu')(decoded)
        decoded = layers.Dropout(0.2)(decoded)
        decoded = layers.Dense(64, activation='relu')(decoded)
        output_layer = layers.Dense(self.input_dim, activation='linear')(decoded)
        
        # Build model
        self.model = keras.Model(inputs=input_layer, outputs=output_layer)
        self.model.compile(
            optimizer=keras.optimizers.Adam(learning_rate=0.001),
            loss='mse',
            metrics=['mae']
        )
        
        return self.model
    
    def train(self, normal_data, epochs=100, batch_size=32, validation_split=0.2):
        """
        Train autoencoder on normal behavior data
        
        Args:
            normal_data: numpy array of normal campus activity features
            epochs: number of training epochs
            batch_size: training batch size
            validation_split: validation data split ratio
        """
        # Normalize data
        normal_data_scaled = self.scaler.fit_transform(normal_data)
        
        # Build model if not already built
        if self.model is None:
            self.build_autoencoder()
        
        # Train
        early_stop = keras.callbacks.EarlyStopping(
            monitor='val_loss',
            patience=10,
            restore_best_weights=True
        )
        
        history = self.model.fit(
            normal_data_scaled, normal_data_scaled,
            epochs=epochs,
            batch_size=batch_size,
            validation_split=validation_split,
            callbacks=[early_stop],
            verbose=1
        )
        
        # Calculate threshold for anomaly detection
        reconstructions = self.model.predict(normal_data_scaled)
        reconstruction_errors = np.mean(np.square(normal_data_scaled - reconstructions), axis=1)
        
        # Set threshold at 95th percentile
        self.threshold = np.percentile(reconstruction_errors, 95)
        
        return history
    
    def detect_anomaly(self, data):
        """
        Detect if given data is anomalous
        
        Args:
            data: numpy array of features to check
            
        Returns:
            dict with anomaly status, reconstruction error, and risk level
        """
        # Normalize
        data_scaled = self.scaler.transform(data.reshape(1, -1))
        
        # Reconstruct
        reconstruction = self.model.predict(data_scaled, verbose=0)
        
        # Calculate error
        reconstruction_error = np.mean(np.square(data_scaled - reconstruction))
        
        # Determine if anomaly
        is_anomaly = reconstruction_error > self.threshold
        
        # Calculate risk level
        if not is_anomaly:
            risk_level = "Low"
            risk_score = 0
        else:
            # Calculate how much above threshold
            excess = (reconstruction_error - self.threshold) / self.threshold
            risk_score = min(100, int(excess * 100))
            
            if excess < 0.5:
                risk_level = "Medium"
            elif excess < 1.0:
                risk_level = "High"
            else:
                risk_level = "Critical"
        
        return {
            'is_anomaly': bool(is_anomaly),
            'reconstruction_error': float(reconstruction_error),
            'threshold': float(self.threshold),
            'risk_level': risk_level,
            'risk_score': risk_score
        }
    
    def save_model(self, model_path='anomaly_model.h5', scaler_path='scaler.pkl', threshold_path='threshold.npy'):
        """Save model, scaler, and threshold"""
        model_dir = os.path.dirname(model_path)
        if model_dir and not os.path.exists(model_dir):
            os.makedirs(model_dir)
            
        self.model.save(model_path)
        joblib.dump(self.scaler, scaler_path)
        np.save(threshold_path, self.threshold)
        print(f"Model saved to {model_path}")
        
    def load_model(self, model_path='anomaly_model.h5', scaler_path='scaler.pkl', threshold_path='threshold.npy'):
        """Load model, scaler, and threshold"""
        self.model = keras.models.load_model(model_path)
        self.scaler = joblib.load(scaler_path)
        self.threshold = np.load(threshold_path)
        print(f"Model loaded from {model_path}")


def extract_features(crowd_data, emotion_data, entry_exit_data, people_data):
    """
    Extract features from various campus data sources
    
    Args:
        crowd_data: crowd density information
        emotion_data: emotional state data
        entry_exit_data: entry/exit counts
        people_data: people detection data
        
    Returns:
        numpy array of extracted features
    """
    features = []
    
    # Crowd features
    features.append(crowd_data.get('count', 0))
    features.append(crowd_data.get('density', 0))
    
    # Emotion features (stress indicators)
    emotions = emotion_data.get('emotions', {})
    features.append(emotions.get('angry', 0))
    features.append(emotions.get('fear', 0))
    features.append(emotions.get('disgust', 0))
    
    # Entry/Exit features
    features.append(entry_exit_data.get('entries', 0))
    features.append(entry_exit_data.get('exits', 0))
    features.append(entry_exit_data.get('net_change', 0))
    
    # People detection features
    features.append(people_data.get('total_people', 0))
    features.append(people_data.get('movement_speed', 0))
    
    return np.array(features, dtype=np.float32)
