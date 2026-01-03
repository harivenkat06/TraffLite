import cv2
import random

from ultralytics import YOLO

model = YOLO("yolov8n.pt")

VEHICLE_CLASSES = {
    2: "car",
    3: "bike",
    5: "bus",
    7: "truck"
}

def detect_vehicles(image_path):
    image = cv2.imread(image_path)

    results = model(image, conf=0.4, iou=0.5)[0]

    counts = {
        "car": 0,
        "bike": 0,
        "bus": 0,
        "truck": 0
    }

    for box in results.boxes:
        cls_id = int(box.cls[0])
        if cls_id in VEHICLE_CLASSES:
            label = VEHICLE_CLASSES[cls_id]
            counts[label] += 1

            x1, y1, x2, y2 = map(int, box.xyxy[0])

            # Draw GREEN bounding box
            cv2.rectangle(
                image,
                (x1, y1),
                (x2, y2),
                (0, 255, 0),
                2
            )

            # Label
            cv2.putText(
                image,
                label,
                (x1, y1 - 5),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6,
                (0, 255, 0),
                2
            )

    # Congestion weight score
    score = (
        counts["car"] * 1 +
        counts["bike"] * 0.5 +
        counts["bus"] * 3 +
        counts["truck"] * 3
    )

    return image, counts, score





def simulate_gps_density(route_distance_km, time_window_min=5):
    """
    Simulates GPS-based traffic density with transparent metrics.
    """

    vehicles = random.randint(30, 150)          # GPS-enabled vehicles
    avg_speed = random.uniform(15, 55)           # km/h
    distance_covered = (avg_speed * time_window_min) / 60

    vehicles_per_km = vehicles / max(route_distance_km, 0.5)

    normalized_density = min(vehicles_per_km / 50, 1.0)

    return {
        "vehicles": vehicles,
        "avg_speed": round(avg_speed, 1),
        "time_window": time_window_min,
        "vehicles_per_km": round(vehicles_per_km, 2),
        "density": round(normalized_density, 2)
    }
