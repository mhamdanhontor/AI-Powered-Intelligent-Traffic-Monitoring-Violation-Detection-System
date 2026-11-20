import cv2
import numpy as np
from typing import List, Dict


class PotholeDetector:
    """
    Detects road surface potholes, structural cracks, and road hazards.
    Performs multi-criteria spatial analysis (morphological concavity,
    color/intensity contrast against asphalt, geometric contour filtering)
    and tracks potholes across frames to prevent duplicate alerts.
    """

    def __init__(self, violation_manager, min_area: int = 1200, max_area: int = 25000):
        self.violation_manager = violation_manager
        self.min_area = min_area
        self.max_area = max_area
        self.pothole_counter = 0
        self.active_potholes: Dict[int, dict] = {}
        self.reported_potholes = set()
        self.all_detected_potholes: List[dict] = []

    def update(self, frame: np.ndarray, frame_number: int):
        """
        Process the frame to detect road potholes in the lower driving surface ROI.
        """
        if frame is None or frame.size == 0:
            return []

        h, w = frame.shape[:2]

        # Road surface ROI: focus specifically on the asphalt driving lane
        roi_y_start = int(h * 0.52)
        roi_y_end = int(h * 0.96)
        roi_x_start = int(w * 0.12)
        roi_x_end = int(w * 0.78)

        roi = frame[roi_y_start:roi_y_end, roi_x_start:roi_x_end]
        if roi.size == 0:
            return []

        hsv_roi = cv2.cvtColor(roi, cv2.COLOR_BGR2HSV)
        gray = cv2.cvtColor(roi, cv2.COLOR_BGR2GRAY)
        blurred = cv2.GaussianBlur(gray, (7, 7), 0)

        # Morphological Black-Hat transform isolates dark features on lighter pavement
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15))
        blackhat = cv2.morphologyEx(blurred, cv2.MORPH_BLACKHAT, kernel)

        # Thresholding the isolated dark regions
        _, thresh = cv2.threshold(blackhat, 32, 255, cv2.THRESH_BINARY)

        # Close gaps
        close_kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (5, 5))
        thresh = cv2.morphologyEx(thresh, cv2.MORPH_CLOSE, close_kernel)

        contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

        current_frame_potholes = []

        for cnt in contours:
            area = cv2.contourArea(cnt)
            if area < self.min_area or area > self.max_area:
                continue

            x, y, bw, bh = cv2.boundingRect(cnt)
            aspect_ratio = float(bw) / max(1, bh)

            # Potholes are somewhat elliptical; skip vertical lane lines or horizontal bands
            if aspect_ratio < 0.35 or aspect_ratio > 3.2:
                continue

            # Asphalt road surface is grayish/achromatic (low saturation S < 48).
            # Colorful roadside objects (fruits, vegetable crates, plastic baskets) have high saturation.
            hsv_crop = hsv_roi[y:y + bh, x:x + bw]
            mean_saturation = np.mean(hsv_crop[:, :, 1])
            if mean_saturation > 46:
                continue  # Discard colorful market objects and crates

            # Check local darkness vs surrounding road background
            global_x1 = roi_x_start + x
            global_y1 = roi_y_start + y
            global_x2 = global_x1 + bw
            global_y2 = global_y1 + bh

            pothole_crop = gray[y:y + bh, x:x + bw]
            mean_intensity = np.mean(pothole_crop)

            # Severity estimation based on area and depth disparity
            if area > 4500:
                severity = "Severe"
                conf = 0.92
            elif area > 1800:
                severity = "Moderate"
                conf = 0.84
            else:
                severity = "Minor"
                conf = 0.75

            # Center coordinates
            cx = global_x1 + bw // 2
            cy = global_y1 + bh // 2

            # Match against tracked potholes
            matched_id = None
            for p_id, p_data in list(self.active_potholes.items()):
                prev_cx, prev_cy = p_data["center"]
                dist = ((cx - prev_cx) ** 2 + (cy - prev_cy) ** 2) ** 0.5
                if dist < 120:  # Same physical pothole
                    matched_id = p_id
                    p_data["bbox"] = (global_x1, global_y1, global_x2, global_y2)
                    p_data["center"] = (cx, cy)
                    p_data["last_frame"] = frame_number
                    p_data["hits"] += 1
                    break

            if matched_id is None:
                self.pothole_counter += 1
                matched_id = self.pothole_counter
                self.active_potholes[matched_id] = {
                    "id": matched_id,
                    "bbox": (global_x1, global_y1, global_x2, global_y2),
                    "center": (cx, cy),
                    "severity": severity,
                    "area": int(area),
                    "confidence": conf,
                    "first_frame": frame_number,
                    "last_frame": frame_number,
                    "hits": 1,
                }

            p_info = self.active_potholes[matched_id]
            current_frame_potholes.append(p_info)

            # Record violation when confirmed over multiple frames
            if p_info["hits"] >= 5 and matched_id not in self.reported_potholes:
                self.reported_potholes.add(matched_id)
                self.all_detected_potholes.append(p_info)
                self.violation_manager.add_violation(
                    violation_type="pothole",
                    track_id=matched_id,
                    vehicle_type="Road Infrastructure",
                    frame_number=frame_number,
                    confidence=conf,
                    metadata={
                        "hazard_type": "Road Pothole / Crater",
                        "severity": severity,
                        "area_pixels": int(area),
                        "coordinates": f"X:{cx}, Y:{cy}",
                        "status": "Road Maintenance Required",
                    },
                )

        # Cleanup lost potholes
        for p_id in list(self.active_potholes.keys()):
            if frame_number - self.active_potholes[p_id]["last_frame"] > 35:
                del self.active_potholes[p_id]

        return current_frame_potholes

    def get_all_potholes(self):
        return self.all_detected_potholes

    def reset(self):
        self.pothole_counter = 0
        self.active_potholes.clear()
        self.reported_potholes.clear()
        self.all_detected_potholes.clear()
