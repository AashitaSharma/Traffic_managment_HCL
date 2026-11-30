"""YOLO detection accepts a PIL image, including frames converted from future cameras."""

from collections import Counter
from functools import lru_cache

import cv2
import numpy as np
from PIL import Image
from ultralytics import YOLO

VEHICLES = {"bicycle", "car", "motorcycle", "bus", "truck"}


@lru_cache(maxsize=1)
def load_model():
    return YOLO("yolo11n.pt")


def detect(image: Image.Image, confidence=0.35, show_boxes=True, roi=None):
    frame = cv2.cvtColor(np.array(image.convert("RGB")), cv2.COLOR_RGB2BGR)
    height, width = frame.shape[:2]
    if roi:
        left, top, right, bottom = roi
        if not (0 <= left < right <= 1 and 0 <= top < bottom <= 1):
            raise ValueError("ROI must be a valid normalized rectangle")
        region = (int(left * width), int(top * height), int(right * width), int(bottom * height))
    else:
        region = (0, 0, width, height)
    x0, y0, x1, y1 = region
    results = load_model().predict(frame[y0:y1, x0:x1], conf=confidence,
                                   classes=[1, 2, 3, 5, 7], device="cpu", verbose=False)[0]
    counts = Counter()
    for box in results.boxes:
        label = results.names[int(box.cls[0])]
        if label not in VEHICLES:
            continue
        counts[label] += 1
        if show_boxes:
            x_min, y_min, x_max, y_max = (int(v) for v in box.xyxy[0].tolist())
            start, end = (x_min + x0, y_min + y0), (x_max + x0, y_max + y0)
            cv2.rectangle(frame, start, end, (0, 210, 100), 2)
            cv2.putText(frame, f"{label} {float(box.conf[0]):.2f}",
                        (start[0], max(18, start[1] - 6)), cv2.FONT_HERSHEY_SIMPLEX,
                        0.55, (0, 210, 100), 2)
    return counts, Image.fromarray(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
