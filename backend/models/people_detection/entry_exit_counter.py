from ultralytics import YOLO
import supervision as sv
import cv2

# Load YOLO person detector
model = YOLO("yolov8n.pt")

# Tracker for stable IDs
tracker = sv.ByteTrack()

# Open classroom CCTV video
cap = cv2.VideoCapture("data/videos/classroom.mp4")

# =========================
# DEFINE ENTRY & EXIT LINES
# =========================
# ⚠️ YOU MUST ADJUST THESE COORDINATES FOR YOUR VIDEO

ENTRY_LINE_START = sv.Point(100, 250)
ENTRY_LINE_END   = sv.Point(500, 250)

EXIT_LINE_START  = sv.Point(100, 350)
EXIT_LINE_END    = sv.Point(500, 350)

entry_zone = sv.LineZone(start=ENTRY_LINE_START, end=ENTRY_LINE_END)
exit_zone  = sv.LineZone(start=EXIT_LINE_START,  end=EXIT_LINE_END)

entry_annotator = sv.LineZoneAnnotator(color=sv.Color.GREEN)
exit_annotator  = sv.LineZoneAnnotator(color=sv.Color.RED)

# Counters
in_count = 0
out_count = 0

while cap.isOpened():
    ret, frame = cap.read()
    if not ret:
        break

    # YOLO detection
    results = model(frame)[0]
    detections = sv.Detections.from_ultralytics(results)

    # Track people
    detections = tracker.update_with_detections(detections)

    # Trigger entry & exit logic
    entry_zone.trigger(detections)
    exit_zone.trigger(detections)

    # Update counts
    in_count  += entry_zone.in_count
    out_count += exit_zone.in_count

    total_inside = in_count - out_count
    if total_inside < 0:
        total_inside = 0

    # Draw lines
    frame = entry_annotator.annotate(frame, entry_zone)
    frame = exit_annotator.annotate(frame, exit_zone)

    # Display counters
    cv2.putText(frame, f"IN: {in_count}", (30, 40),
                cv2.FONT_HERSHEY_SIMPLEX, 1, (0,255,0), 2)

    cv2.putText(frame, f"OUT: {out_count}", (30, 80),
                cv2.FONT_HERSHEY_SIMPLEX, 1, (0,0,255), 2)

    cv2.putText(frame, f"TOTAL INSIDE: {total_inside}", (30, 120),
                cv2.FONT_HERSHEY_SIMPLEX, 1, (255,255,0), 2)

    cv2.imshow("Smart Classroom Entry-Exit Counter", frame)

    if cv2.waitKey(30) == 27:
        break

cap.release()
cv2.destroyAllWindows()
