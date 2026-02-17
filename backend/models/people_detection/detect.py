from ultralytics import YOLO
import supervision as sv
import cv2
import numpy as np
import torch

# Enable GPU if available
device = 'cuda' if torch.cuda.is_available() else 'cpu'
model = YOLO("models/people_detection/yolov8n.pt")
if device == 'cuda':
    model.to('cuda')
    print(f"✓ YOLO People Detection running on GPU")
else:
    print(f"⚠ YOLO People Detection running on CPU (GPU not available)")

def create_tracker():
    return sv.ByteTrack()

box_annotator = sv.BoxAnnotator(thickness=2)

def process_frame(frame, tracker, draw=False):
    """Process a frame and return person count, annotated frame, and centroids"""
    # Use lower confidence for better speed-accuracy tradeoff
    results = model(frame, conf=0.25, verbose=False, half=True if device == 'cuda' else False)[0]
    detections = sv.Detections.from_ultralytics(results)
    detections = detections[detections.class_id == 0]
    detections = tracker.update_with_detections(detections)

    centroids = {}
    if detections.tracker_id is not None and len(detections) > 0:
        for box, tid in zip(detections.xyxy, detections.tracker_id):
            x1, y1, x2, y2 = box
            cx = int((x1 + x2) / 2)
            cy = int((y1 + y2) / 2)
            centroids[int(tid)] = (cx, cy)

        count = len(set(detections.tracker_id))
    else:
        count = 0

    if draw and len(detections) > 0:
        frame = box_annotator.annotate(frame, detections)
        cv2.putText(frame, f"Count: {count}", (30, 40),
                    cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)

    return count, frame, centroids
