"""
Anomaly Detection Service
Real-time campus safety monitoring and alert generation
"""
import sys
import os
import time
import numpy as np

# Add models directory to path
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
MODELS_DIR = os.path.join(BASE_DIR, "models", "anomaly_detection")
sys.path.insert(0, MODELS_DIR)

try:
    from detect_anomaly import RealTimeAnomalyDetector
    anomaly_detector = RealTimeAnomalyDetector()
    anomaly_detector.load_model()
except Exception as e:
    print(f"Warning: Anomaly detection model not loaded: {e}")
    anomaly_detector = None

# Import other services to get data
from app.services.people_service import get_people_count
from app.services.emotion_service import get_emotion_summary
from app.services.entry_exit_service import get_counts

# Cache for anomaly detection
_anomaly_cache = {}
_anomaly_cache_timeout = 5  # seconds (check every 5 seconds for real-time monitoring)

# Alert history
_alert_history = []
_max_history = 100


def detect_campus_anomaly(classroom_id, frame=None):
    """
    Detect anomalous activity for a specific classroom/location
    
    Args:
        classroom_id: ID of the classroom to monitor
        frame: optional video frame for additional analysis
        
    Returns:
        dict with anomaly detection results and safety alerts
    """
    # Check cache for performance
    cache_key = f"anomaly_{classroom_id}"
    if cache_key in _anomaly_cache:
        cached_time, cached_value = _anomaly_cache[cache_key]
        if time.time() - cached_time < _anomaly_cache_timeout:
            return cached_value
    
    # Gather data from various sources
    try:
        # Get crowd data
        people_count = get_people_count(classroom_id)
        crowd_data = {
            'count': people_count,
            'density': people_count / 50.0  # Normalized by typical room capacity
        }
        
        # Get emotion data
        emotion_result = get_emotion_summary(classroom_id)
        emotion_counts = emotion_result.get('emotions', {})
        total_emotions = sum(emotion_counts.values())
        
        # Convert emotion counts to percentages (0-1 scale for model)
        if total_emotions > 0:
            emotion_data = {
                'emotions': {
                    'angry': emotion_counts.get('angry', 0) / total_emotions,
                    'fear': emotion_counts.get('fear', 0) / total_emotions,
                    'disgust': emotion_counts.get('disgust', 0) / total_emotions,
                    'happy': emotion_counts.get('happy', 0) / total_emotions,
                    'neutral': emotion_counts.get('neutral', 0) / total_emotions,
                    'sad': emotion_counts.get('sad', 0) / total_emotions,
                    'surprise': emotion_counts.get('surprise', 0) / total_emotions
                }
            }
        else:
            # Default values when no faces detected
            emotion_data = {
                'emotions': {
                    'angry': 0.0,
                    'fear': 0.0,
                    'disgust': 0.0,
                    'happy': 0.3,
                    'neutral': 0.6,
                    'sad': 0.05,
                    'surprise': 0.05
                }
            }
        
        # Get entry/exit data
        entry_exit = get_counts(classroom_id)
        entry_exit_data = {
            'entries': entry_exit.get('in', 0),
            'exits': entry_exit.get('out', 0),
            'net_change': entry_exit.get('in', 0) - entry_exit.get('out', 0)
        }
        
        # Additional people detection features
        people_data = {
            'total_people': people_count,
            'movement_speed': _estimate_movement_speed(entry_exit_data)
        }
        
        # Rule-based detection (fallback if model not loaded)
        if anomaly_detector is None or not anomaly_detector.is_loaded:
            result = _rule_based_detection(crowd_data, emotion_data, entry_exit_data, people_data)
        else:
            # AI-based detection using autoencoder
            result = anomaly_detector.analyze_activity(
                crowd_data,
                emotion_data,
                entry_exit_data,
                people_data
            )
        
        # Add classroom context
        result['classroom_id'] = classroom_id
        result['data_snapshot'] = {
            'crowd': crowd_data,
            'emotions': emotion_data['emotions'],
            'entry_exit': entry_exit_data,
            'people': people_data
        }
        
        # Store in history if anomaly detected
        if result.get('is_anomaly', False):
            _add_to_history(result)
        
        # Cache result
        _anomaly_cache[cache_key] = (time.time(), result)
        
        return result
        
    except Exception as e:
        return {
            'status': 'error',
            'message': f'Error detecting anomaly: {str(e)}',
            'is_anomaly': False,
            'risk_level': 'Unknown'
        }


def _estimate_movement_speed(entry_exit_data):
    """Estimate average movement speed based on entry/exit patterns"""
    entries = entry_exit_data.get('entries', 0)
    exits = entry_exit_data.get('exits', 0)
    total_movement = entries + exits
    
    # Heuristic: higher movement = higher speed
    # Normal: 1.5 m/s, High activity: 3+ m/s
    if total_movement < 5:
        return 1.2  # Slow
    elif total_movement < 15:
        return 1.5  # Normal walking
    elif total_movement < 25:
        return 2.5  # Brisk walking
    else:
        return 3.5  # Running/panic


def _rule_based_detection(crowd_data, emotion_data, entry_exit_data, people_data):
    """
    Rule-based anomaly detection (fallback method)
    Uses simple thresholds and heuristics
    """
    is_anomaly = False
    risk_score = 0
    reasons = []
    
    # Check crowd density
    if crowd_data['count'] > 40:
        is_anomaly = True
        risk_score += 30
        reasons.append("Overcrowding detected")
    elif crowd_data['count'] > 30:
        risk_score += 15
        reasons.append("High occupancy")
    
    # Check emotions
    emotions = emotion_data['emotions']
    stress_level = emotions.get('angry', 0) + emotions.get('fear', 0) + emotions.get('disgust', 0)
    if stress_level > 0.5:
        is_anomaly = True
        risk_score += 40
        reasons.append("High stress levels detected")
    elif stress_level > 0.3:
        risk_score += 20
        reasons.append("Elevated stress levels")
    
    # Check entry/exit patterns
    net_change = entry_exit_data['net_change']
    if abs(net_change) > 20:
        is_anomaly = True
        risk_score += 30
        if net_change < 0:
            reasons.append(f"Mass exit event ({abs(net_change)} people)")
        else:
            reasons.append(f"Sudden influx ({net_change} people)")
    elif abs(net_change) > 10:
        risk_score += 15
        reasons.append("Unusual entry/exit pattern")
    
    # Check movement speed
    if people_data['movement_speed'] > 3.0:
        is_anomaly = True
        risk_score += 25
        reasons.append("Rapid movement detected (possible panic)")
    elif people_data['movement_speed'] > 2.5:
        risk_score += 10
        reasons.append("Elevated movement speed")
    
    # Determine risk level
    if risk_score < 20:
        risk_level = "Low"
    elif risk_score < 50:
        risk_level = "Medium"
    elif risk_score < 75:
        risk_level = "High"
    else:
        risk_level = "Critical"
    
    # Generate alert message
    if is_anomaly:
        alert_message = f"⚠️ {risk_level.upper()} RISK ALERT: " + "; ".join(reasons)
    else:
        alert_message = "Normal campus activity detected. No safety concerns."
    
    return {
        'status': 'success',
        'is_anomaly': is_anomaly,
        'risk_level': risk_level,
        'risk_score': min(100, risk_score),
        'alert_message': alert_message,
        'detection_method': 'rule-based',
        'reasons': reasons
    }


def get_alert_history(limit=20):
    """Get recent anomaly alerts"""
    return _alert_history[-limit:]


def clear_alert_history():
    """Clear alert history"""
    global _alert_history
    _alert_history = []
    return {'status': 'success', 'message': 'Alert history cleared'}


def _add_to_history(result):
    """Add anomaly result to history"""
    global _alert_history
    
    import datetime
    
    alert_record = {
        'timestamp': datetime.datetime.now().isoformat(),
        'classroom_id': result.get('classroom_id', 'unknown'),
        'risk_level': result.get('risk_level', 'Unknown'),
        'risk_score': result.get('risk_score', 0),
        'alert_message': result.get('alert_message', ''),
        'data_snapshot': result.get('data_snapshot', {})
    }
    
    _alert_history.append(alert_record)
    
    # Limit history size
    if len(_alert_history) > _max_history:
        _alert_history.pop(0)


def get_system_status():
    """Get anomaly detection system status"""
    return {
        'model_loaded': anomaly_detector is not None and anomaly_detector.is_loaded,
        'detection_method': 'AI-based' if (anomaly_detector and anomaly_detector.is_loaded) else 'rule-based',
        'cache_size': len(_anomaly_cache),
        'alert_history_count': len(_alert_history),
        'status': 'operational'
    }
