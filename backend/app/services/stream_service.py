import cv2
import base64
from models.people_detection.detect import process_frame, create_tracker
from app.services.room_service import get_video_path
from app.services.entry_exit_service import update_entry_exit, get_counts

trackers = {}

def get_tracker(classroom_id):
    if classroom_id not in trackers:
        trackers[classroom_id] = create_tracker()
    return trackers[classroom_id]

def stream_classroom(classroom_id):
    print("Starting stream for:", classroom_id)

    try:
        video_path = get_video_path(classroom_id)
    except ValueError:
        print("Invalid classroom")
        return None

    cap = cv2.VideoCapture(video_path)
    print("Video opened:", cap.isOpened())

    tracker = get_tracker(classroom_id)

    while cap.isOpened():
        ret, frame = cap.read()
        print("Frame read:", ret)

        if not ret:
            break

        count, annotated, centroids = process_frame(frame, tracker, draw=True)
        print("People count:", count)

        yield {
            "classroom_id": classroom_id,
            "people_count": count
        }

    cap.release()
    print("Stream ended")
