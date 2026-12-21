import cv2
import json
import numpy as np

VIDEO_PATH = "car-parking-sample-video.mov"
OUTPUT_PATH = "parking_spaces.json"

cap = cv2.VideoCapture(VIDEO_PATH)
success, frame = cap.read()
cap.release()

if not success:
    raise RuntimeError("Could not read video")

spaces = []
current_points = []

def redraw():
    image = frame.copy()

    for space in spaces:
        pts = np.array(space["polygon"], dtype=np.int32)
        cv2.polylines(
            image,
            [pts],
            True,
            (0, 255, 0),
            2
        )
        x, y = pts[0]
        cv2.putText(
            image,
            space["id"],
            (x, y - 8),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.6,
            (0, 255, 0),
            2
        )

    if current_points:
        for point in current_points:
            cv2.circle(image, point, 5, (0, 0, 255), -1)

        if len(current_points) > 1:
            cv2.polylines(
                image,
                [np.array(current_points, dtype=np.int32)],
                False,
                (0, 0, 255),
                2
            )

    cv2.imshow("Parking Space Labeler", image)

def mouse_callback(event, x, y, flags, param):
    if event == cv2.EVENT_LBUTTONDOWN and len(current_points) < 4:
        current_points.append([x, y])
        redraw()

cv2.namedWindow("Parking Space Labeler")
cv2.setMouseCallback("Parking Space Labeler", mouse_callback)

redraw()

while True:
    key = cv2.waitKey(1) & 0xFF

    if key == ord("n") and len(current_points) == 4:
        space_id = f"A-{len(spaces) + 1:02d}"
        spaces.append({
            "id": space_id,
            "polygon": current_points.copy()
        })
        current_points.clear()
        redraw()

    elif key == ord("u"):
        if current_points:
            current_points.pop()
            redraw()

    elif key == ord("z"):
        if spaces:
            removed = spaces.pop()
            print(f"Removed {removed['id']}")
            redraw()

    elif key == ord("s"):
        with open(OUTPUT_PATH, "w") as file:
            json.dump(spaces, file, indent=2)
        print(f"Saved {len(spaces)} spaces to {OUTPUT_PATH}")

    elif key == ord("q"):
        break

cv2.destroyAllWindows()
