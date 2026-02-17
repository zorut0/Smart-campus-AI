"""
Train Anomaly Detection Model
Trains autoencoder on normal campus activity patterns
"""
import numpy as np
import pandas as pd
from autoencoder_model import AnomalyDetector
import os


def generate_synthetic_normal_data(n_samples=1000):
    """
    Generate synthetic normal campus activity data for training
    In production, replace with actual historical normal data
    
    Features: [crowd_count, density, angry, fear, disgust, entries, exits, net_change, total_people, movement_speed]
    """
    np.random.seed(42)
    
    normal_data = []
    
    for _ in range(n_samples):
        # Normal patterns (typical campus activity)
        crowd_count = np.random.normal(15, 5)  # Average 15 people
        density = crowd_count / 50  # Normalized density
        
        # Emotions (mostly neutral/happy in normal scenarios)
        angry = np.random.uniform(0, 0.1)
        fear = np.random.uniform(0, 0.08)
        disgust = np.random.uniform(0, 0.05)
        
        # Entry/Exit (balanced)
        entries = np.random.poisson(8)
        exits = np.random.poisson(8)
        net_change = entries - exits
        
        # People detection
        total_people = crowd_count + np.random.normal(0, 2)
        movement_speed = np.random.normal(1.5, 0.5)  # Normal walking speed
        
        features = [
            max(0, crowd_count),
            max(0, density),
            max(0, angry),
            max(0, fear),
            max(0, disgust),
            max(0, entries),
            max(0, exits),
            net_change,
            max(0, total_people),
            max(0, movement_speed)
        ]
        
        normal_data.append(features)
    
    return np.array(normal_data)


def main():
    """Train and save anomaly detection model"""
    print("Generating training data...")
    normal_data = generate_synthetic_normal_data(n_samples=2000)
    
    print(f"Training data shape: {normal_data.shape}")
    print(f"Training data sample:\n{normal_data[:5]}")
    
    # Create detector
    detector = AnomalyDetector(input_dim=10)
    
    print("\nBuilding and training autoencoder...")
    history = detector.train(
        normal_data,
        epochs=100,
        batch_size=32,
        validation_split=0.2
    )
    
    print(f"\nTraining complete!")
    print(f"Final loss: {history.history['loss'][-1]:.4f}")
    print(f"Anomaly threshold: {detector.threshold:.4f}")
    
    # Save model
    model_dir = os.path.dirname(os.path.abspath(__file__))
    model_path = os.path.join(model_dir, 'anomaly_model.h5')
    scaler_path = os.path.join(model_dir, 'scaler.pkl')
    threshold_path = os.path.join(model_dir, 'threshold.npy')
    
    detector.save_model(model_path, scaler_path, threshold_path)
    
    # Test with normal and anomalous data
    print("\n=== Testing Model ===")
    
    # Normal case
    normal_test = np.array([15, 0.3, 0.05, 0.03, 0.02, 8, 7, 1, 16, 1.5])
    result_normal = detector.detect_anomaly(normal_test)
    print(f"\nNormal data test: {result_normal}")
    
    # Anomalous cases
    # Case 1: High crowd + high negative emotions
    anomaly_test1 = np.array([45, 0.9, 0.6, 0.5, 0.4, 30, 5, 25, 50, 0.5])
    result_anomaly1 = detector.detect_anomaly(anomaly_test1)
    print(f"\nAnomaly test 1 (crowd panic): {result_anomaly1}")
    
    # Case 2: Unusual exit pattern
    anomaly_test2 = np.array([8, 0.16, 0.3, 0.4, 0.2, 2, 20, -18, 10, 3.0])
    result_anomaly2 = detector.detect_anomaly(anomaly_test2)
    print(f"\nAnomaly test 2 (mass exit): {result_anomaly2}")
    
    # Case 3: Very high speed movement
    anomaly_test3 = np.array([25, 0.5, 0.2, 0.3, 0.15, 15, 10, 5, 28, 5.5])
    result_anomaly3 = detector.detect_anomaly(anomaly_test3)
    print(f"\nAnomaly test 3 (running/panic): {result_anomaly3}")


if __name__ == "__main__":
    main()
