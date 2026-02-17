# Anomaly Detection & Safety Alert System

## Overview
The Anomaly Detection & Safety Alert System is an AI-powered module that automatically detects abnormal or unsafe activities on campus and generates real-time safety alerts. It uses deep learning (autoencoder neural networks) combined with rule-based analysis to identify deviations from normal campus behavior patterns.

## Features
✅ **Real-time Anomaly Detection** - Continuously monitors campus activities for unusual patterns  
✅ **AI-Powered Analysis** - Uses autoencoder neural networks for unsupervised anomaly detection  
✅ **Multi-Source Data Integration** - Combines crowd, emotion, entry/exit, and movement data  
✅ **Risk Classification** - Categorizes threats into Low, Medium, High, and Critical levels  
✅ **Safety Alerts** - Generates actionable alert messages with context  
✅ **Campus-Wide Monitoring** - Monitors all classrooms simultaneously  
✅ **Alert History** - Maintains history of past anomalies for analysis  
✅ **Dashboard Visualization** - Real-time visual monitoring interface

## Architecture

### Backend Components

#### 1. Machine Learning Model (`backend/models/anomaly_detection/`)
- **autoencoder_model.py** - Deep learning autoencoder architecture
  - 10 input features from various campus sensors
  - Encoder: 64 → 32 → 16 → 8 neurons
  - Decoder: 16 → 32 → 64 → 10 neurons
  - Uses reconstruction error for anomaly scoring
  
- **train_anomaly.py** - Model training script
  - Trains on normal campus activity patterns
  - Generates synthetic training data (replace with real historical data)
  - Automatically calculates anomaly threshold (95th percentile)
  
- **detect_anomaly.py** - Real-time detection engine
  - Loads trained model
  - Classifies risk levels
  - Generates human-readable alerts

#### 2. Service Layer (`backend/app/services/anomaly_service.py`)
- Integrates data from multiple sources (crowd, emotion, entry/exit, people detection)
- Implements caching for performance (5-second cache timeout)
- Maintains alert history
- Provides fallback rule-based detection when AI model unavailable

#### 3. API Routes (`backend/app/routes/anomaly.py`)
- `GET /anomaly/{classroom_id}` - Check specific classroom for anomalies
- `GET /anomaly/alerts/history` - Retrieve alert history
- `DELETE /anomaly/alerts/history` - Clear alert history
- `GET /anomaly/system/status` - Get system operational status
- `GET /anomaly/monitor/all` - Monitor all classrooms simultaneously

#### 4. Data Schemas (`backend/app/schemas/anomaly.py`)
- Pydantic models for type-safe API responses
- Risk level enum (Low, Medium, High, Critical)
- Structured data snapshots
- Validation and documentation

### Frontend Components

#### 1. Safety Alerts Component (`frontend/src/components/SafetyAlerts.jsx`)
- **SafetyAlert** - Individual alert card with color-coded risk levels
- **SafetyAlertPanel** - Scrollable panel showing all active alerts
- **RiskBadge** - Visual risk level indicator

#### 2. Anomaly Page (`frontend/src/pages/Anomaly.jsx`)
- Real-time monitoring dashboard
- Auto-refresh every 5 seconds
- Current status display with detailed data breakdown
- Campus-wide overview with risk summary
- Alert history timeline
- System status indicators

## Feature Extraction

The system analyzes **10 key features** from campus data:

1. **Crowd Count** - Number of people in area
2. **Crowd Density** - Normalized occupancy ratio
3. **Angry Emotion** - Stress indicator
4. **Fear Emotion** - Panic indicator
5. **Disgust Emotion** - Additional stress indicator
6. **Entry Count** - People entering
7. **Exit Count** - People leaving
8. **Net Change** - Entry-exit difference
9. **Total People** - Overall occupancy
10. **Movement Speed** - Average movement velocity

## Detection Methods

### 1. AI-Based Detection (Primary)
Uses trained autoencoder to:
- Learn normal campus behavior patterns
- Calculate reconstruction error for new data
- Compare against learned threshold
- Classify anomalies by severity

### 2. Rule-Based Detection (Fallback)
Applies heuristic rules:
- **Overcrowding**: Count > 40 people
- **High Stress**: Combined negative emotions > 50%
- **Mass Movement**: Net change > 20 people
- **Rapid Movement**: Speed > 3.0 m/s (running/panic)

## Risk Classification

| Risk Level | Criteria | Action Required |
|------------|----------|-----------------|
| **Low** | Score < 20 | Monitor |
| **Medium** | Score 20-49 | Review |
| **High** | Score 50-74 | Alert security |
| **Critical** | Score ≥ 75 | Immediate response |

## Installation & Setup

### 1. Install Dependencies

```bash
# Backend dependencies
cd backend
pip install tensorflow scikit-learn joblib numpy pandas

# Frontend dependencies (already included)
cd frontend
npm install lucide-react
```

### 2. Train the Model

```bash
cd backend/models/anomaly_detection
python train_anomaly.py
```

This generates:
- `anomaly_model.h5` - Trained autoencoder
- `scaler.pkl` - Feature normalizer
- `threshold.npy` - Anomaly threshold

### 3. Start the System

```bash
# Backend
cd backend
python -m uvicorn app.main:app --reload

# Frontend
cd frontend
npm run dev
```

### 4. Access the Dashboard

Navigate to: `http://localhost:5173/anomaly`

## API Usage Examples

### Check Single Classroom
```bash
curl http://localhost:8000/anomaly/CS101
```

Response:
```json
{
  "status": "success",
  "is_anomaly": true,
  "risk_level": "High",
  "risk_score": 67,
  "alert_message": "⚠️ HIGH RISK ALERT: Unusual crowd density detected (45 people); Elevated stress levels",
  "classroom_id": "CS101",
  "data_snapshot": {
    "crowd": {"count": 45, "density": 0.9},
    "emotions": {"angry": 0.35, "fear": 0.28, ...},
    "entry_exit": {"entries": 30, "exits": 5, "net_change": 25},
    "people": {"total_people": 45, "movement_speed": 2.8}
  }
}
```

### Monitor All Classrooms
```bash
curl http://localhost:8000/anomaly/monitor/all
```

### Get Alert History
```bash
curl http://localhost:8000/anomaly/alerts/history?limit=20
```

## Customization

### Adjusting Sensitivity
Edit `backend/models/anomaly_detection/train_anomaly.py`:

```python
# Change percentile for more/less sensitive detection
self.threshold = np.percentile(reconstruction_errors, 95)  # Default
self.threshold = np.percentile(reconstruction_errors, 90)  # More sensitive
self.threshold = np.percentile(reconstruction_errors, 98)  # Less sensitive
```

### Adding Custom Rules
Edit `backend/app/services/anomaly_service.py`:

```python
def _rule_based_detection(crowd_data, emotion_data, entry_exit_data, people_data):
    # Add your custom detection rules here
    if crowd_data['count'] > YOUR_THRESHOLD:
        is_anomaly = True
        reasons.append("Your custom reason")
```

### Changing Refresh Rate
Edit `frontend/src/pages/Anomaly.jsx`:

```javascript
const interval = setInterval(() => {
  fetchAnomalyData()
  fetchAlertHistory()
}, 5000) // Change 5000 to desired milliseconds
```

## Production Deployment

### 1. Use Real Training Data
Replace synthetic data generation with actual historical campus data:

```python
# In train_anomaly.py
normal_data = load_actual_historical_data()  # Your data loading function
```

### 2. Regular Model Retraining
Set up periodic retraining to adapt to changing patterns:

```bash
# Add to cron or task scheduler
0 2 * * * cd /path/to/backend/models/anomaly_detection && python train_anomaly.py
```

### 3. Alert Notifications
Integrate with notification systems (email, SMS, push):

```python
# In anomaly_service.py
if result['risk_level'] in ['High', 'Critical']:
    send_notification(result['alert_message'])
```

## Techniques Used

- **Machine Learning**: Unsupervised learning with autoencoders
- **Deep Learning**: Neural network architecture with TensorFlow/Keras
- **Anomaly Detection**: Reconstruction error-based anomaly scoring
- **Computer Vision**: Integration with YOLO-based people detection
- **Real-time Processing**: Efficient caching and async processing
- **API Design**: RESTful endpoints with FastAPI
- **Frontend**: React with Tailwind CSS for responsive UI

## Performance Considerations

- **Caching**: 5-second cache reduces unnecessary computations
- **Async Processing**: ThreadPoolExecutor for non-blocking operations
- **Model Loading**: One-time model loading on service startup
- **Feature Extraction**: Lightweight computation from existing data sources
- **Alert History**: Limited to 100 most recent alerts

## Troubleshooting

### Model Not Loading
```bash
# Check if model files exist
ls backend/models/anomaly_detection/
# Should see: anomaly_model.h5, scaler.pkl, threshold.npy

# If missing, retrain:
cd backend/models/anomaly_detection
python train_anomaly.py
```

### High False Positive Rate
- Retrain model with more representative data
- Adjust threshold percentile (increase for fewer false positives)
- Review and tune rule-based thresholds

### Performance Issues
- Increase cache timeout
- Reduce auto-refresh frequency
- Limit alert history size
- Optimize feature extraction

## Future Enhancements

- [ ] Integration with security camera systems
- [ ] SMS/Email alert notifications
- [ ] Historical trend analysis and visualization
- [ ] Machine learning model ensemble (combine multiple algorithms)
- [ ] Spatial heatmap of campus threats
- [ ] Predictive alerts (forecast potential issues)
- [ ] Mobile app for security personnel
- [ ] Integration with emergency response systems

## License

Part of the Smart Campus AI system.

## Support

For issues or questions, please refer to the main project documentation.
