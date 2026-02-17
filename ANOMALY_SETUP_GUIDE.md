# Anomaly Detection - Quick Setup Guide

## Installation Steps

### 1. Install New Dependencies
```bash
cd backend
pip install scikit-learn==1.3.2 joblib==1.3.2
```

### 2. Train the Anomaly Detection Model
```bash
cd backend/models/anomaly_detection
python train_anomaly.py
```

Expected output:
```
Generating training data...
Training data shape: (2000, 10)
Building and training autoencoder...
Training complete!
Final loss: 0.XXXX
Anomaly threshold: 0.XXXX
Model saved to anomaly_model.h5
```

This creates three files:
- `anomaly_model.h5` - Trained neural network
- `scaler.pkl` - Feature normalizer
- `threshold.npy` - Anomaly detection threshold

### 3. Verify Backend Setup
The backend should automatically load the anomaly detection routes. Restart if already running:
```bash
cd backend
python -m uvicorn app.main:app --reload
```

### 4. Access the Safety Dashboard
Open your browser and navigate to:
```
http://localhost:5173/anomaly
```

Or click the "Safety" tab in the navigation menu.

## API Endpoints

All endpoints are available at `http://localhost:8000`

- `GET /anomaly/{classroom_id}` - Check specific classroom
- `GET /anomaly/monitor/all` - Monitor all classrooms
- `GET /anomaly/alerts/history` - Get alert history
- `DELETE /anomaly/alerts/history` - Clear alerts
- `GET /anomaly/system/status` - System status

## Testing

Test the API with curl:

```bash
# Check a classroom
curl http://localhost:8000/anomaly/CS101

# Monitor all classrooms
curl http://localhost:8000/anomaly/monitor/all

# Get system status
curl http://localhost:8000/anomaly/system/status

# Get alert history
curl http://localhost:8000/anomaly/alerts/history?limit=10
```

## Features

✅ Real-time anomaly detection using AI (autoencoder neural network)  
✅ Multi-source data integration (crowd, emotions, entry/exit, movement)  
✅ Risk classification (Low, Medium, High, Critical)  
✅ Auto-refresh dashboard (every 5 seconds)  
✅ Alert history tracking  
✅ Campus-wide monitoring  
✅ Color-coded safety alerts  
✅ Rule-based fallback detection  

## Key Metrics Monitored

1. **Crowd Count** - Number of people
2. **Crowd Density** - Occupancy ratio
3. **Emotions** - Stress indicators (angry, fear, disgust)
4. **Entry/Exit** - Movement patterns
5. **Movement Speed** - Walk vs. run detection

## Risk Levels

| Level | Score | Description |
|-------|-------|-------------|
| Low | 0-19 | Normal activity |
| Medium | 20-49 | Minor concerns |
| High | 50-74 | Security alert |
| Critical | 75-100 | Immediate response |

## Customization

### Change Detection Sensitivity
Edit `backend/models/anomaly_detection/train_anomaly.py`:
```python
# Line ~85
self.threshold = np.percentile(reconstruction_errors, 95)
# Lower = more sensitive (e.g., 90)
# Higher = less sensitive (e.g., 98)
```

### Change Auto-Refresh Rate
Edit `frontend/src/pages/Anomaly.jsx`:
```javascript
// Line ~23
}, 5000) // Change to desired milliseconds
```

### Add Custom Alert Rules
Edit `backend/app/services/anomaly_service.py` in `_rule_based_detection()` function.

## Troubleshooting

**Issue**: Model not loading  
**Solution**: Run `python train_anomaly.py` to create model files

**Issue**: High false positives  
**Solution**: Retrain with real historical data or increase threshold percentile

**Issue**: Dashboard not updating  
**Solution**: Check that backend is running and auto-refresh is ON

## Next Steps

1. Replace synthetic training data with real historical campus data
2. Set up alert notifications (email/SMS)
3. Fine-tune detection thresholds based on your campus patterns
4. Monitor and collect feedback for model improvement

For detailed documentation, see: `ANOMALY_DETECTION_README.md`
