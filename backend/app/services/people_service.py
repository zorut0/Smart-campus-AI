import cv2
from ultralytics import YOLO
import supervision as sv
from app.services.room_service import get_video_path
import numpy as np
import torch

# Enable GPU if available
device = 'cuda' if torch.cuda.is_available() else 'cpu'
model = YOLO("models/people_detection/yolov8n.pt")
if device == 'cuda':
    model.to('cuda')
# Improved tracker configuration for better stability
tracker = sv.ByteTrack(track_activation_threshold=0.25, lost_track_buffer=30, minimum_matching_threshold=0.8)

# Cache for people count
_cache = {}
_cache_timeout = 5  # seconds

def run_people_detection(classroom_id):
    video_path = get_video_path(classroom_id)
    cap = cv2.VideoCapture(video_path)

    if not cap.isOpened():
        print(f"[ERROR] Cannot open video for {classroom_id}")
        yield 0, None
        return

    frame_skip = 0
    while True:
        ret, frame = cap.read()
        if not ret:
            cap.release()
            yield 0, None
            return
        
        # Skip 2 out of 3 frames for 3x faster processing
        frame_skip += 1
        if frame_skip % 3 != 0:
            continue

        # Resize frame for faster processing (640x360 is good balance)
        h, w = frame.shape[:2]
        if w > 640:
            scale = 640 / w
            frame = cv2.resize(frame, (640, int(h * scale)), interpolation=cv2.INTER_LINEAR)

        # Improved detection with better confidence and NMS settings
        try:
            results = model(frame, conf=0.25, iou=0.45, verbose=False, half=False)[0]
            detections = sv.Detections.from_ultralytics(results)
        except Exception as e:
            print(f"[YOLO Error] {e} - Skipping frame")
            yield 0, None
            continue

        # Keep only person class (class_id == 0)
        detections = detections[detections.class_id == 0]
        
        # Apply additional filtering for better accuracy
        if len(detections) > 0:
            # Filter out very small detections (likely false positives)
            areas = (detections.xyxy[:, 2] - detections.xyxy[:, 0]) * (detections.xyxy[:, 3] - detections.xyxy[:, 1])
            min_area = 400  # minimum bounding box area
            valid_mask = areas > min_area
            detections = detections[valid_mask]
        
        detections = tracker.update_with_detections(detections)

        if detections.tracker_id is not None:
            count = len(set(detections.tracker_id))
        else:
            count = 0

        yield count, frame

def get_people_count(classroom_id: str):
    """Process video frames and return accurate count with caching"""
    import time
    
    # Check cache
    cache_key = f"people_{classroom_id}"
    if cache_key in _cache:
        cached_time, cached_value = _cache[cache_key]
        if time.time() - cached_time < _cache_timeout:
            return cached_value
    
    stream = run_people_detection(classroom_id)
    counts = []
    
    try:
        # Skip first 5 frames
        for i in range(5):
            next(stream)
        
        # Sample 30 frames for better accuracy
        for i in range(30):
            count, _ = next(stream)
            counts.append(count)
            # Skip 1 frame
            try:
                next(stream)
            except StopIteration:
                break
    except StopIteration:
        pass
    
    if not counts:
        return 0
    
    # Use median instead of percentile for more accurate count
    counts_array = np.array(counts)
    
    # Simple but effective: remove extreme outliers and use median
    if len(counts_array) >= 5:
        sorted_counts = np.sort(counts_array)
        # Remove bottom 20% and top 20%
        trimmed = sorted_counts[len(sorted_counts)//5:4*len(sorted_counts)//5]
        if len(trimmed) > 0:
            result = int(np.median(trimmed))
        else:
            result = int(np.median(counts_array))
    else:
        result = int(np.median(counts_array))
    
    # Cache the result
    _cache[cache_key] = (time.time(), result)
    return result if len(counts_array) > 0 else 0
    
    # Cache the result
    _cache[cache_key] = (time.time(), result)
    return result
