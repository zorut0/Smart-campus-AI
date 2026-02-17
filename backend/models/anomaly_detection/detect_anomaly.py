"""
Real-time Anomaly Detection
Uses trained autoencoder to detect anomalous campus activities
"""
import numpy as np
from autoencoder_model import AnomalyDetector, extract_features
import os


class RealTimeAnomalyDetector:
    """Real-time anomaly detection for campus safety"""
    
    def __init__(self):
        self.detector = AnomalyDetector(input_dim=10)
        self.is_loaded = False
        
    def load_model(self):
        """Load trained model"""
        try:
            model_dir = os.path.dirname(os.path.abspath(__file__))
            model_path = os.path.join(model_dir, 'anomaly_model.h5')
            scaler_path = os.path.join(model_dir, 'scaler.pkl')
            threshold_path = os.path.join(model_dir, 'threshold.npy')
            
            if not os.path.exists(model_path):
                print("Model not found. Please train the model first.")
                return False
                
            self.detector.load_model(model_path, scaler_path, threshold_path)
            self.is_loaded = True
            return True
        except Exception as e:
            print(f"Error loading model: {e}")
            return False
    
    def analyze_activity(self, crowd_data, emotion_data, entry_exit_data, people_data):
        """
        Analyze campus activity for anomalies
        
        Args:
            crowd_data: dict with crowd information
            emotion_data: dict with emotion data
            entry_exit_data: dict with entry/exit counts
            people_data: dict with people detection data
            
        Returns:
            dict with anomaly detection results and safety alert
        """
        if not self.is_loaded:
            if not self.load_model():
                return {
                    'status': 'error',
                    'message': 'Model not loaded'
                }
        
        # Extract features
        features = extract_features(crowd_data, emotion_data, entry_exit_data, people_data)
        
        # Detect anomaly
        result = self.detector.detect_anomaly(features)
        
        # Generate safety alert message
        alert_message = self._generate_alert_message(
            result,
            crowd_data,
            emotion_data,
            entry_exit_data,
            people_data
        )
        
        return {
            'status': 'success',
            'is_anomaly': result['is_anomaly'],
            'risk_level': result['risk_level'],
            'risk_score': result['risk_score'],
            'reconstruction_error': result['reconstruction_error'],
            'threshold': result['threshold'],
            'alert_message': alert_message,
            'timestamp': pd.Timestamp.now().isoformat(),
            'features': features.tolist()
        }
    
    def _generate_alert_message(self, result, crowd_data, emotion_data, entry_exit_data, people_data):
        """Generate human-readable alert message based on anomaly type"""
        if not result['is_anomaly']:
            return "Normal campus activity detected. No safety concerns."
        
        messages = []
        risk_level = result['risk_level']
        
        # Analyze crowd patterns
        crowd_count = crowd_data.get('count', 0)
        if crowd_count > 30:
            messages.append(f"Unusual crowd density detected ({crowd_count} people)")
        
        # Analyze emotions
        emotions = emotion_data.get('emotions', {})
        high_stress = (
            emotions.get('angry', 0) > 0.3 or
            emotions.get('fear', 0) > 0.3 or
            emotions.get('disgust', 0) > 0.2
        )
        if high_stress:
            messages.append("Elevated stress levels detected in crowd")
        
        # Analyze entry/exit patterns
        net_change = entry_exit_data.get('net_change', 0)
        if abs(net_change) > 15:
            if net_change < 0:
                messages.append(f"Mass exit event detected ({abs(net_change)} people leaving)")
            else:
                messages.append(f"Sudden influx detected ({net_change} people entering)")
        
        # Analyze movement
        movement_speed = people_data.get('movement_speed', 0)
        if movement_speed > 3.0:
            messages.append("Unusual rapid movement detected (possible running/panic)")
        
        # Construct alert
        if messages:
            alert = f"⚠️ {risk_level.upper()} RISK ALERT: " + "; ".join(messages)
        else:
            alert = f"⚠️ {risk_level.upper()} RISK: Abnormal activity pattern detected"
        
        return alert
    
    def get_risk_classification(self, risk_score):
        """Classify risk based on score"""
        if risk_score < 25:
            return "Low"
        elif risk_score < 50:
            return "Medium"
        elif risk_score < 75:
            return "High"
        else:
            return "Critical"


# Import pandas for timestamp
import pandas as pd
