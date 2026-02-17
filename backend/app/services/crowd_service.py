import numpy as np
import pandas as pd
from tensorflow.keras.models import load_model
from sklearn.preprocessing import MinMaxScaler
import os
from app.services.people_service import get_people_count

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
MODEL_PATH = os.path.join(BASE_DIR, "models", "crowd_prediction", "lstm_model.h5")
DATA_PATH = os.path.join(BASE_DIR, "data", "crowd", "people_count.csv")

# Load model once
try:
    lstm_model = load_model(MODEL_PATH, compile=False)
except:
    lstm_model = None

# Cache for crowd predictions
_crowd_cache = {}
_crowd_cache_timeout = 10  # seconds

def predict_crowd(classroom_id):
    import time
    
    # Check cache
    cache_key = f"crowd_{classroom_id}"
    if cache_key in _crowd_cache:
        cached_time, cached_value = _crowd_cache[cache_key]
        if time.time() - cached_time < _crowd_cache_timeout:
            return cached_value
    
    current = get_people_count(classroom_id)
    
    # Use LSTM model for prediction if available
    if lstm_model is not None and os.path.exists(DATA_PATH):
        try:
            data = pd.read_csv(DATA_PATH)
            counts = data["count"].values.reshape(-1, 1)
            
            if len(counts) >= 10:
                scaler = MinMaxScaler()
                counts_scaled = scaler.fit_transform(counts)
                last_10 = counts_scaled[-10:].reshape(1, 10, 1)
                
                future_scaled = lstm_model.predict(last_10, verbose=0)
                predicted = int(scaler.inverse_transform(future_scaled)[0][0])
            else:
                predicted = int(current * 1.15)  # fallback
        except:
            predicted = int(current * 1.15)  # fallback
    else:
        # Improved statistical prediction based on current trend
        predicted = int(current * 1.15)  # 15% increase more realistic

    # More nuanced status categories
    if predicted > 35:
        status = "Overcrowded"
        level = "overcrowded"
    elif predicted > 25:
        status = "High occupancy"
        level = "high"
    elif predicted > 15:
        status = "Normal"
        level = "normal"
    else:
        status = "Low occupancy"
        level = "low"

    result = {
        "classroom_id": classroom_id,
        "current": current,
        "predicted": predicted,
        "status": status,
        "level": level,  # For frontend compatibility
        "crowd_status": status  # Alternative field name
    }
    
    # Cache the result
    _crowd_cache[cache_key] = (time.time(), result)
    return result
