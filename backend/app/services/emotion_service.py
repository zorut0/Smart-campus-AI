import cv2
import numpy as np
from ultralytics import YOLO
from tensorflow.keras.models import load_model
from app.services.room_service import get_video_path
import os
import torch

# Get absolute path to backend folder
BASE_DIR = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..", "..")
)

FACE_MODEL_PATH = os.path.join(
    BASE_DIR, "models", "emotion_detection", "yolov8n-face.pt"
)

EMOTION_MODEL_PATH = os.path.join(
    BASE_DIR, "models", "emotion_detection", "emotion_model.h5"
)

# Enable GPU for face detection
device = 'cuda' if torch.cuda.is_available() else 'cpu'
face_model = YOLO(FACE_MODEL_PATH)
if device == 'cuda':
    face_model.to('cuda')
emotion_model = load_model(EMOTION_MODEL_PATH)

labels = ["angry", "disgust", "fear", "happy", "sad", "surprise", "neutral"]

# Cache for emotion data
_emotion_cache = {}
_emotion_cache_timeout = 8  # seconds

def get_emotion_summary(classroom_id: str):
    """Analyze emotions from multiple frames with caching"""
    import time
    
    # Check cache
    cache_key = f"emotion_{classroom_id}"
    if cache_key in _emotion_cache:
        cached_time, cached_value = _emotion_cache[cache_key]
        if time.time() - cached_time < _emotion_cache_timeout:
            return cached_value
    
    video_path = get_video_path(classroom_id)
    cap = cv2.VideoCapture(video_path)

    if not cap.isOpened():
        return {"classroom_id": classroom_id, "emotions": {label: 0 for label in labels}, "total_faces": 0}

    emotion_counts = {label: 0 for label in labels}
    frames_to_analyze = 8  # Analyze more frames for better accuracy
    frame_interval = 8  # Balanced frame skipping
    frame_count = 0
    analyzed_frames = 0
    faces_detected = 0
    
    while frames_to_analyze > 0:
        ret, frame = cap.read()
        if not ret:
            break
        
        frame_count += 1
        if frame_count % frame_interval != 0:
            continue
        
        frames_to_analyze -= 1
        analyzed_frames += 1

        try:
            # Resize frame for faster face detection (1/2 scale - better accuracy than 1/3)
            h, w = frame.shape[:2]
            small_frame = cv2.resize(frame, (w//2, h//2), interpolation=cv2.INTER_LINEAR)
            
            # Face detection on smaller frame with lower confidence for more detections
            results = face_model(small_frame, conf=0.35, verbose=False, half=True if device == 'cuda' else False)

            for r in results:
                for box in r.boxes:
                    if box.conf[0] < 0.35:
                        continue
                    
                    # Scale coordinates back (2x because we reduced to 1/2)
                    x1, y1, x2, y2 = map(int, box.xyxy[0])
                    x1, y1, x2, y2 = x1*2, y1*2, x2*2, y2*2
                    
                    # Extract from original
                    h, w = frame.shape[:2]
                    pad = 10
                    x1, y1 = max(0, x1 - pad), max(0, y1 - pad)
                    x2, y2 = min(w, x2 + pad), min(h, y2 + pad)
                    
                    face = frame[y1:y2, x1:x2]

                    if face.size == 0 or face.shape[0] < 20 or face.shape[1] < 20:
                        continue

                    # Convert to grayscale and resize
                    face_gray = cv2.cvtColor(face, cv2.COLOR_BGR2GRAY)
                    
                    # Apply histogram equalization to improve contrast (better emotion detection)
                    face_gray = cv2.equalizeHist(face_gray)
                    
                    face_gray = cv2.resize(face_gray, (48, 48), interpolation=cv2.INTER_AREA)
                    
                    # CRITICAL FIX: Use correct normalization matching training (0-1 range)
                    face_gray = face_gray.astype(np.float32) / 255.0
                    face_gray = np.reshape(face_gray, (1, 48, 48, 1))

                    # Get prediction
                    pred = emotion_model.predict(face_gray, verbose=0)
                    max_prob = float(np.max(pred))
                    
                    # Require a slightly higher confidence to reduce noisy labels
                    if max_prob > 0.35:
                        emotion = labels[np.argmax(pred)]
                        # Surprise is often over-predicted; map low-confidence surprise to neutral
                        if emotion == "surprise" and max_prob < 0.55:
                            emotion = "neutral"
                        emotion_counts[emotion] += 1
                        faces_detected += 1
        except Exception as e:
            continue

    cap.release()
    
    # Calculate percentages and find dominant emotion
    total = sum(emotion_counts.values())
    if total > 0:
        emotion_percentages = {label: round((count / total) * 100, 1) for label, count in emotion_counts.items()}
        # Find dominant emotion
        dominant_emotion = max(emotion_counts.items(), key=lambda x: x[1])[0]
    else:
        emotion_percentages = {label: 0 for label in labels}
        dominant_emotion = "neutral"
    
    faces_per_frame = int(round(faces_detected / analyzed_frames)) if analyzed_frames > 0 else 0

    result = {
        "classroom_id": classroom_id,
        "emotions": emotion_counts,
        "scores": emotion_percentages,
        "emotion": dominant_emotion.capitalize(),
        "total_faces": faces_detected,
        "faces_per_frame": faces_per_frame,
        "analyzed_frames": analyzed_frames
    }
    
    # Cache the result
    _emotion_cache[cache_key] = (time.time(), result)
    
    return result
