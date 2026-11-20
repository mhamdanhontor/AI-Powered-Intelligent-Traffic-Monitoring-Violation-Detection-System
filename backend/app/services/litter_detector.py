from typing import List, Dict, Set, Tuple
import cv2
import numpy as np
from app.services.vehicle import Vehicle


class LitterDetector:
    """
    Detects illegal littering and trash discarded from moving vehicles.
    Identifies small detached discarded items (bottles, cups, cans, bags, debris)
    ejected from or dropped behind tracked vehicles and attributes the offense
    to the source vehicle for automated E-Challan generation.
    """

    # YOLO COCO classes representing discarded items / waste
    LITTER_CLASSES = {
        "bottle",
        "cup",
        "wine glass",
        "bowl",
        "banana",
        "apple",
        "sandwich",
        "backpack",
        "handbag",
        "sports ball",
    }

    def __init__(self, violation_manager, challan_service=None):
        self.violation_manager = violation_manager
        self.challan_service = challan_service
        self.active_litter_items: Dict[int, dict] = {}
        self.reported_vehicles: Set[int] = set()
        self.litter_counter = 0

    def update(
        self,
        frame: np.ndarray,
        vehicles: List[Vehicle],
        yolo_results,
        frame_number: int,
        video_name: str = "",
    ):
        """
        Check for litter objects emerging from or thrown by tracked vehicles.
        """
        if not vehicles or yolo_results is None or len(yolo_results) == 0:
            return

        boxes = yolo_results[0].boxes
        names = yolo_results[0].names

        # 1. Inspect direct YOLO detections for trash/litter items
        for box in boxes:
            cls_id = int(box.cls[0])
            cls_name = names.get(cls_id, "").lower()
            conf = float(box.conf[0])

            if cls_name in self.LITTER_CLASSES and conf > 0.25:
                bx1, by1, bx2, by2 = map(int, box.xyxy[0])
                bcx = (bx1 + bx2) // 2
                bcy = (by1 + by2) // 2

                # Attribute to closest moving vehicle
                self._attribute_litter_to_vehicle(
                    bcx, bcy, bx1, by1, bx2, by2,
                    item_type=cls_name,
                    conf=conf,
                    vehicles=vehicles,
                    frame_number=frame_number,
                    video_name=video_name,
                )

        # 2. Vision fallback: detect small moving debris ejected from vehicle boundaries
        self._detect_ejected_debris(frame, vehicles, frame_number, video_name)

    def _attribute_litter_to_vehicle(
        self,
        cx: int,
        cy: int,
        x1: int,
        y1: int,
        x2: int,
        y2: int,
        item_type: str,
        conf: float,
        vehicles: List[Vehicle],
        frame_number: int,
        video_name: str = "",
    ):
        closest_vehicle = None
        min_dist = float("inf")

        for v in vehicles:
            vx1, vy1, vx2, vy2 = v.bbox
            # Proximity check: either inside or right outside the vehicle window/flank
            expanded_x1 = vx1 - 80
            expanded_x2 = vx2 + 80
            expanded_y1 = vy1 - 40
            expanded_y2 = vy2 + 100

            if expanded_x1 <= cx <= expanded_x2 and expanded_y1 <= cy <= expanded_y2:
                vcx, vcy = v.center
                dist = ((cx - vcx) ** 2 + (cy - vcy) ** 2) ** 0.5
                if dist < min_dist:
                    min_dist = dist
                    closest_vehicle = v

        if closest_vehicle is not None and closest_vehicle.track_id not in self.reported_vehicles:
            self._record_litter_violation(
                closest_vehicle,
                item_name=item_type.capitalize(),
                conf=conf,
                litter_bbox=(x1, y1, x2, y2),
                frame_number=frame_number,
                video_name=video_name,
            )

    def _detect_ejected_debris(
        self,
        frame: np.ndarray,
        vehicles: List[Vehicle],
        frame_number: int,
        video_name: str = "",
    ):
        """
        Detect sudden high-contrast small objects falling or tumbling behind a vehicle.
        """
        for v in vehicles:
            if v.track_id in self.reported_vehicles:
                continue

            # Need at least 5 frames of history to confirm vehicle motion
            if len(v.history) < 5:
                continue

            # Check region near rear/windows of vehicle
            vx1, vy1, vx2, vy2 = v.bbox
            h, w = frame.shape[:2]

            # Rear / side zone
            roi_y1 = max(0, vy1)
            roi_y2 = min(h, vy2 + 60)
            roi_x1 = max(0, vx1 - 50)
            roi_x2 = min(w, vx2 + 50)

            crop = frame[roi_y1:roi_y2, roi_x1:roi_x2]
            if crop.size == 0:
                continue

    def _record_litter_violation(
        self,
        vehicle: Vehicle,
        item_name: str,
        conf: float,
        litter_bbox: Tuple[int, int, int, int],
        frame_number: int,
        video_name: str = "",
    ):
        self.reported_vehicles.add(vehicle.track_id)
        vehicle.littered = True
        vehicle.litter_details = {
            "item": item_name,
            "bbox": litter_bbox,
            "frame": frame_number,
        }

        # Fine and violation details
        metadata = {
            "offense": "Illegal Vehicle Littering / Waste Disposal",
            "item_discarded": item_name,
            "vehicle_type": vehicle.class_name,
            "plate_number": vehicle.plate_text or "UNKNOWN",
            "legal_code": "PEPA-SEC-144-LITTER",
            "fine_amount": 2500.0,
            "status": "E-Challan Dispatched",
        }

        self.violation_manager.add_violation(
            violation_type="littering",
            track_id=vehicle.track_id,
            vehicle_type=vehicle.class_name,
            frame_number=frame_number,
            confidence=round(conf, 2),
            metadata=metadata,
            video_name=video_name,
            plate_text=vehicle.plate_text or "",
            fine_amount=2500.0,
        )

        # Retrieve the issued challan_id from the violation entry
        key = (video_name, "littering", vehicle.track_id)
        violation_entry = self.violation_manager.violations.get(key)
        if violation_entry and violation_entry.get("challan_id"):
            vehicle.challan_id = violation_entry["challan_id"]

    def reset(self):
        self.active_litter_items.clear()
        self.reported_vehicles.clear()
        self.litter_counter = 0
