import json
import os
from datetime import datetime, timezone

import cv2
import numpy as np
from ultralytics import YOLO


VIDEO_PATH = "car-parking-sample-video.mov"
SPACES_PATH = "parking_spaces.json"
STATUS_PATH = "parking_status.json"
MODEL_PATH = "yolo11n.pt"

# COCO classes: car, motorcycle, bus, truck
VEHICLE_CLASSES = {2, 3, 5, 7}


with open(SPACES_PATH, "r") as file:
    spaces = json.load(file)

model = YOLO(MODEL_PATH)
video = cv2.VideoCapture(VIDEO_PATH)

if not video.isOpened():
    raise RuntimeError(f"Could not open video: {VIDEO_PATH}")


def bottom_center(box):
    x1, y1, x2, y2 = box
    return int((x1 + x2) / 2), int(y2)


def write_status(spot_statuses, open_count):
    """Publish the latest detector result for a future app/API to read."""
    payload = {
        "updated_at": datetime.now(timezone.utc).isoformat(),
        "source": VIDEO_PATH,
        "total_spaces": len(spot_statuses),
        "open_spaces": open_count,
        "spots": spot_statuses,
    }

    temporary_path = f"{STATUS_PATH}.tmp"
    with open(temporary_path, "w") as file:
        json.dump(payload, file, indent=2)
    os.replace(temporary_path, STATUS_PATH)


while True:
    success, frame = video.read()
    if not success:
        break

    result = model.predict(
        frame,
        classes=list(VEHICLE_CLASSES),
        conf=0.25,
        verbose=False,
    )[0]

    vehicles = []
    if result.boxes is not None:
        for box, confidence in zip(result.boxes.xyxy.cpu().numpy(), result.boxes.conf.cpu().numpy()):
            x1, y1, x2, y2 = map(int, box)
            vehicles.append((x1, y1, x2, y2, float(confidence)))
            cv2.rectangle(frame, (x1, y1), (x2, y2), (255, 180, 0), 2)

    open_count = 0
    spot_statuses = []

    for space in spaces:
        polygon = np.array(space["polygon"], dtype=np.int32)
        occupied = False

        for x1, y1, x2, y2, confidence in vehicles:
            point = bottom_center((x1, y1, x2, y2))
            inside = cv2.pointPolygonTest(polygon, point, False)
            if inside >= 0:
                occupied = True
                break

        color = (0, 0, 255) if occupied else (0, 255, 0)
        status = "OCCUPIED" if occupied else "OPEN"

        if not occupied:
            open_count += 1

        spot_statuses.append({
            "id": space["id"],
            "polygon": space["polygon"],
            "status": status.lower(),
        })

        cv2.polylines(frame, [polygon], True, color, 3)
        x, y = polygon[0]
        cv2.putText(
            frame,
            f"{space['id']} {status}",
            (int(x), max(25, int(y) - 8)),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.55,
            color,
            2,
        )

    write_status(spot_statuses, open_count)

    cv2.putText(
        frame,
        f"Open spaces: {open_count}/{len(spaces)} | Press q to quit",
        (20, 35),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.8,
        (255, 255, 255),
        2,
    )

    cv2.imshow("Parking Occupancy Detector", frame)

    if cv2.waitKey(1) & 0xFF == ord("q"):
        break


video.release()
cv2.destroyAllWindows()
