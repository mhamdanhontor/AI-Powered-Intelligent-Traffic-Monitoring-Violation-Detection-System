from typing import Dict, Optional, Tuple
import cv2
from pathlib import Path
from app.services.vehicle import Vehicle
from app.config import CROPS_FOLDER


class PlateDetector:
    """
    Detects and associates license plates with tracked vehicles.
    Saves plate crops to disk and maintains persistent plate cache per track ID.
    """

    def __init__(self):
        self.supported_classes = {
            "car",
            "truck",
            "bus",
            "motorcycle",
            "motorbike",
        }
        # Cache: track_id -> {"bbox": ..., "crop": ..., "text": ..., "conf": ...}
        self.plate_cache: Dict[int, dict] = {}

    def update(
        self,
        frame,
        vehicles,
        plate_results,
    ):
        if plate_results is None or len(plate_results) == 0:
            return

        boxes = plate_results[0].boxes

        for vehicle in vehicles:
            if vehicle.class_name.lower() not in self.supported_classes:
                continue

            # Restore cached plate text if available
            cached = self.plate_cache.get(vehicle.track_id)
            if cached and cached.get("text"):
                vehicle.plate_text = cached["text"]
                vehicle.plate_detected = True
                if cached.get("crop_url"):
                    vehicle.metadata["crop_url"] = cached["crop_url"]

            best_conf = 0.0
            best_box = None

            for box in boxes:
                px1, py1, px2, py2 = box.xyxy[0]
                cx = (px1 + px2) / 2
                cy = (py1 + py2) / 2

                # Plate center inside vehicle bbox
                if (
                    vehicle.x1 <= cx <= vehicle.x2
                    and vehicle.y1 <= cy <= vehicle.y2
                ):
                    conf = float(box.conf[0])
                    if conf > best_conf:
                        best_conf = conf
                        best_box = (int(px1), int(py1), int(px2), int(py2))

            if best_box is None:
                continue

            vehicle.plate_detected = True
            vehicle.plate_confidence = best_conf
            vehicle.plate_bbox = best_box

            px1, py1, px2, py2 = best_box
            h, w = frame.shape[:2]
            px1 = max(0, px1)
            py1 = max(0, py1)
            px2 = min(w, px2)
            py2 = min(h, py2)

            crop = frame[py1:py2, px1:px2]
            if crop.size > 0:
                vehicle.plate_crop = crop.copy()

                # Persist the evidence crop image to disk
                crop_name = f"plate_{vehicle.track_id}.jpg"
                crop_path = CROPS_FOLDER / crop_name
                try:
                    cv2.imwrite(str(crop_path), crop)
                    crop_url = f"/api/output/crops/{crop_name}"
                    vehicle.metadata["crop_url"] = crop_url
                    if vehicle.track_id not in self.plate_cache:
                        self.plate_cache[vehicle.track_id] = {}
                    self.plate_cache[vehicle.track_id]["crop_url"] = crop_url
                except Exception as e:
                    pass

    def update_cached_text(self, track_id: int, text: str):
        if track_id not in self.plate_cache:
            self.plate_cache[track_id] = {}
        self.plate_cache[track_id]["text"] = text

    def get_cached_text(self, track_id: int) -> Optional[str]:
        cached = self.plate_cache.get(track_id)
        return cached.get("text") if cached else None

    def reset(self):
        self.plate_cache.clear()
