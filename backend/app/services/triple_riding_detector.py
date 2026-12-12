"""
Motorcycle triple-riding / overloading detection.
Counts person detections overlapping motorcycle track boxes.
Pakistan MVO typically allows max 2 persons on a motorcycle.
"""

from __future__ import annotations

from typing import List, Optional, Set

import numpy as np

from app.services.vehicle import Vehicle


def _iou(a, b) -> float:
    ax1, ay1, ax2, ay2 = a
    bx1, by1, bx2, by2 = b
    ix1, iy1 = max(ax1, bx1), max(ay1, by1)
    ix2, iy2 = min(ax2, bx2), min(ay2, by2)
    iw, ih = max(0, ix2 - ix1), max(0, iy2 - iy1)
    inter = iw * ih
    if inter <= 0:
        return 0.0
    area_a = max(1, (ax2 - ax1) * (ay2 - ay1))
    area_b = max(1, (bx2 - bx1) * (by2 - by1))
    return inter / float(area_a + area_b - inter)


class TripleRidingDetector:
    MOTORCYCLE_CLASSES = {"motorcycle", "motorbike", "bicycle"}
    MAX_RIDERS = 2

    def __init__(self, violation_manager, video_name: str = ""):
        self.violation_manager = violation_manager
        self.video_name = video_name
        self.flagged: Set[int] = set()
        self.rider_counts: dict = {}

    def update(
        self,
        vehicles: List[Vehicle],
        yolo_results=None,
    ) -> List[dict]:
        persons = self._extract_persons(yolo_results)
        violations = []

        for vehicle in vehicles:
            if vehicle.class_name.lower() not in self.MOTORCYCLE_CLASSES:
                continue

            # Expand bike box slightly upward to cover rider torsos
            x1, y1, x2, y2 = vehicle.bbox
            h = y2 - y1
            rider_roi = (x1, max(0, y1 - int(h * 0.55)), x2, y2)

            count = 1  # assume at least the rider exists if bike detected
            for person_box in persons:
                if _iou(rider_roi, person_box) > 0.12:
                    count += 1

            # Cap unrealistic spikes
            count = min(count, 5)
            self.rider_counts[vehicle.track_id] = count
            vehicle.metadata["rider_count"] = count
            vehicle.metadata["triple_riding"] = count > self.MAX_RIDERS

            if count > self.MAX_RIDERS and vehicle.track_id not in self.flagged:
                self.flagged.add(vehicle.track_id)
                v = self.violation_manager.add_violation(
                    violation_type="triple_riding",
                    track_id=vehicle.track_id,
                    vehicle_type=vehicle.class_name,
                    confidence=float(vehicle.confidence),
                    frame_number=vehicle.frame_number,
                    plate_text=vehicle.plate_text or "",
                    metadata={
                        "rider_count": count,
                        "max_allowed": self.MAX_RIDERS,
                    },
                )
                if v:
                    violations.append(v)

        return violations

    def _extract_persons(self, yolo_results) -> List[tuple]:
        persons = []
        if not yolo_results or len(yolo_results) == 0:
            return persons
        result = yolo_results[0]
        if result.boxes is None:
            return persons
        names = result.names if hasattr(result, "names") else {}
        for box in result.boxes:
            cls_id = int(box.cls[0])
            name = str(names.get(cls_id, "")).lower()
            if name != "person":
                # COCO person class id is 0
                if cls_id != 0:
                    continue
            x1, y1, x2, y2 = map(int, box.xyxy[0])
            persons.append((x1, y1, x2, y2))
        return persons

    def reset(self) -> None:
        self.flagged.clear()
        self.rider_counts.clear()
