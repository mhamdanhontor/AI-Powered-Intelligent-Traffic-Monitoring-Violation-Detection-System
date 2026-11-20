import cv2
import numpy as np


class FrameAnnotator:
    @staticmethod
    def draw(
        frame,
        results,
        vehicles,
        line_counter,
        speed_estimator,
        potholes=None,
    ):
        """
        Draws comprehensive traffic analytics, violations, and road infrastructure
        markers onto the video frame.
        """
        annotated = results[0].plot() if results and len(results) > 0 else frame.copy()
        h, w = annotated.shape[:2]

        # --------------------------------------------------
        # 1. Road Infrastructure: Potholes
        # --------------------------------------------------
        if potholes:
            for p in potholes:
                px1, py1, px2, py2 = p["bbox"]
                severity = p.get("severity", "Moderate")
                color = (0, 140, 255) if severity == "Severe" else (0, 215, 255)

                cv2.rectangle(annotated, (px1, py1), (px2, py2), color, 2)
                cv2.putText(
                    annotated,
                    f"POTHOLE [{severity}]",
                    (px1, max(20, py1 - 8)),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.5,
                    color,
                    2,
                )

        # --------------------------------------------------
        # 2. Virtual Analytics Lines
        # --------------------------------------------------
        # Line Counter (Yellow)
        if 0 < line_counter.line_y < h:
            cv2.line(
                annotated,
                (0, line_counter.line_y),
                (w, line_counter.line_y),
                (0, 255, 255),
                2,
            )
            cv2.putText(
                annotated,
                "COUNT LINE",
                (10, line_counter.line_y - 6),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.45,
                (0, 255, 255),
                1,
            )

        # Speed Line 1 (Blue) & Speed Line 2 (Red)
        if 0 < speed_estimator.line1 < h:
            cv2.line(
                annotated,
                (0, speed_estimator.line1),
                (w, speed_estimator.line1),
                (255, 100, 0),
                1,
            )
        if 0 < speed_estimator.line2 < h:
            cv2.line(
                annotated,
                (0, speed_estimator.line2),
                (w, speed_estimator.line2),
                (0, 0, 255),
                1,
            )

        # --------------------------------------------------
        # 3. Vehicle Annotations & Violations
        # --------------------------------------------------
        for vehicle in vehicles:
            x1 = int(vehicle.x1)
            y1 = int(vehicle.y1)
            x2 = int(vehicle.x2)
            y2 = int(vehicle.y2)

            offset_y = y1 - 10

            # --- Speed ---
            if vehicle.speed is not None:
                spd_color = (0, 0, 255) if vehicle.overspeed else (0, 255, 255)
                cv2.putText(
                    annotated,
                    f"{vehicle.speed:.1f} km/h",
                    (x1, max(15, offset_y)),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.55,
                    spd_color,
                    2,
                )
                offset_y -= 22

            # --- Overspeed Alert ---
            if vehicle.overspeed:
                cv2.putText(
                    annotated,
                    "OVERSPEED!",
                    (x1, max(15, offset_y)),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.6,
                    (0, 0, 255),
                    2,
                )
                offset_y -= 22

            # --- Overweight Vehicle Alert ---
            if vehicle.is_overweight:
                ov_text = f"OVERWEIGHT: {vehicle.estimated_weight}t (Max {vehicle.weight_limit}t)"
                cv2.rectangle(
                    annotated,
                    (x1, max(0, offset_y - 18)),
                    (x1 + len(ov_text) * 9, offset_y + 4),
                    (0, 0, 180),
                    -1,
                )
                cv2.putText(
                    annotated,
                    ov_text,
                    (x1 + 2, offset_y - 2),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.5,
                    (255, 255, 255),
                    2,
                )
                offset_y -= 24

            # --- Littering Alert ---
            if vehicle.littered:
                litter_item = vehicle.litter_details.get("item", "Litter") if vehicle.litter_details else "Litter"
                lit_text = f"LITTERING DETECTED: {litter_item} (Challan Issued)"
                cv2.rectangle(
                    annotated,
                    (x1, max(0, offset_y - 18)),
                    (x1 + len(lit_text) * 9, offset_y + 4),
                    (128, 0, 128),
                    -1,
                )
                cv2.putText(
                    annotated,
                    lit_text,
                    (x1 + 2, offset_y - 2),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.5,
                    (255, 255, 255),
                    2,
                )
                offset_y -= 24

            # --- Helmet Status ---
            if vehicle.has_helmet is True:
                cv2.putText(
                    annotated,
                    "Helmet: YES",
                    (x1, max(15, offset_y)),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.5,
                    (0, 255, 0),
                    2,
                )
                offset_y -= 20
            elif vehicle.has_helmet is False:
                cv2.putText(
                    annotated,
                    "NO HELMET!",
                    (x1, max(15, offset_y)),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.6,
                    (0, 0, 255),
                    2,
                )
                offset_y -= 20

            # --- Wrong Way Alert ---
            if vehicle.wrong_way:
                cv2.putText(
                    annotated,
                    f"WRONG WAY ({vehicle.direction})",
                    (x1, max(15, offset_y)),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.6,
                    (0, 0, 255),
                    2,
                )
                cv2.rectangle(annotated, (x1, y1), (x2, y2), (0, 0, 255), 3)

            # --- Plate Detection ---
            if vehicle.plate_detected and vehicle.plate_bbox is not None:
                px1, py1, px2, py2 = vehicle.plate_bbox
                cv2.rectangle(annotated, (px1, py1), (px2, py2), (255, 255, 0), 2)
                p_label = vehicle.plate_text if vehicle.plate_text else "Plate"
                cv2.putText(
                    annotated,
                    p_label,
                    (px1, max(15, py1 - 4)),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.5,
                    (255, 255, 0),
                    2,
                )

        # --------------------------------------------------
        # 4. Top Analytics HUD Bar
        # --------------------------------------------------
        hud_h = 36
        cv2.rectangle(annotated, (0, 0), (w, hud_h), (25, 25, 25), -1)
        hud_text = (
            f"Active: {len(vehicles)}  |  "
            f"Crossed: {line_counter.vehicle_count} (Down:{line_counter.down_count} Up:{line_counter.up_count})"
        )
        cv2.putText(
            annotated,
            hud_text,
            (15, 24),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.6,
            (0, 255, 128),
            2,
        )

        return annotated
