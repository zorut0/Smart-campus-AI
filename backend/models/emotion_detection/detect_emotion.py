import cv2
import numpy as np
import os
from ultralytics import YOLO
from tensorflow.keras.models import load_model

# -------------------------------
# Load face detection model
# -------------------------------
FACE_MODEL_PATH = os.path.join(
    os.path.dirname(__file__),
    "yolov8n-face.pt"
)
face_model = YOLO(FACE_MODEL_PATH)

# -------------------------------
# Load emotion classification model
# -------------------------------
EMOTION_MODEL_PATH = os.path.join(
    os.path.dirname(__file__),
    "emotion_model.h5"
)
emotion_model = load_model(EMOTION_MODEL_PATH)

labels = ["angry", "disgust", "fear", "happy", "sad", "surprise", "neutral"]


# -------------------------------
# Main function for backend use
# -------------------------------
def detect_emotions(frame):
    """
    Takes a frame and returns:
    - emotion_counts (dict)
    - annotated frame
    """

    emotion_counts = {label: 0 for label in labels}

    results = face_model(frame, conf=0.35, verbose=False)

    for r in results:
        for box in r.boxes:
            # Skip low confidence detections
            if box.conf[0] < 0.35:
                continue
                
            x1, y1, x2, y2 = map(int, box.xyxy[0])
            face = frame[y1:y2, x1:x2]

            if face.size == 0 or face.shape[0] < 20 or face.shape[1] < 20:
                continue

            face_gray = cv2.cvtColor(face, cv2.COLOR_BGR2GRAY)
            
            # Apply histogram equalization for better contrast
            face_gray = cv2.equalizeHist(face_gray)
            
            face_gray = cv2.resize(face_gray, (48, 48), interpolation=cv2.INTER_AREA)
            face_gray = face_gray.astype(np.float32) / 255.0
            face_gray = np.reshape(face_gray, (1, 48, 48, 1))

            pred = emotion_model.predict(face_gray, verbose=0)
            max_prob = np.max(pred)
            
            # Only show predictions with reasonable confidence
            if max_prob < 0.3:
                continue
                
            emotion = labels[np.argmax(pred)]

            emotion_counts[emotion] += 1

            cv2.rectangle(frame, (x1, y1), (x2, y2), (0,255,0), 2)
            cv2.putText(frame, emotion, (x1, y1-10),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7,
                        (0,255,0), 2)

    return emotion_counts, frame
