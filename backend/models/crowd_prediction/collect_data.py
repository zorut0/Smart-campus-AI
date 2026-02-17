from ultralytics import YOLO
import cv2
import csv
import time

model = YOLO("yolov8n.pt")
cap = cv2.VideoCapture("data/videos/classroom.mp4")

with open("data/crowd/people_count.csv", "w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(["frame","count"])

    frame_id = 0
    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            break

        results = model(frame)
        count = 0
        for r in results:
            for box in r.boxes:
                if int(box.cls[0]) == 0:
                    count += 1

        writer.writerow([frame_id, count])
        print("Frame:", frame_id, "People:", count)

        frame_id += 1
        cv2.waitKey(30)

cap.release()
