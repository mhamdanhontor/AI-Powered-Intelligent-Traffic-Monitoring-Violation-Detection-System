"""
Perspective / homography camera calibration for meter-accurate speed estimation.
Maps 4 image points on the road plane to real-world coordinates (meters).
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import List, Optional, Tuple

import cv2
import numpy as np

from app.security.config import CALIBRATION_FILE


class HomographyCalibrator:
    def __init__(self, calibration_path: Optional[Path] = None):
        self.path = Path(calibration_path) if calibration_path else CALIBRATION_FILE
        self.image_points: List[List[float]] = []
        self.world_points: List[List[float]] = []
        self.homography: Optional[np.ndarray] = None
        self.pixels_per_meter: float = 0.0
        self.distance_meters: float = 12.0
        self.is_calibrated: bool = False
        self.load()

    def set_points(
        self,
        image_points: List[Tuple[float, float]],
        world_points: List[Tuple[float, float]],
    ) -> dict:
        if len(image_points) != 4 or len(world_points) != 4:
            raise ValueError("Exactly 4 image points and 4 world points are required")

        self.image_points = [[float(x), float(y)] for x, y in image_points]
        self.world_points = [[float(x), float(y)] for x, y in world_points]

        src = np.array(self.image_points, dtype=np.float32)
        dst = np.array(self.world_points, dtype=np.float32)
        H, status = cv2.findHomography(src, dst, method=0)
        if H is None:
            raise ValueError("Homography computation failed")

        self.homography = H
        self.is_calibrated = True

        # Estimate pixels-per-meter from opposite edge lengths
        img_len = np.linalg.norm(src[1] - src[0])
        world_len = np.linalg.norm(dst[1] - dst[0]) or 1.0
        self.pixels_per_meter = float(img_len / world_len)
        self.distance_meters = float(world_len)
        self.save()
        return self.to_dict()

    def image_to_world(self, x: float, y: float) -> Tuple[float, float]:
        if self.homography is None:
            return float(x), float(y)
        pt = np.array([[[x, y]]], dtype=np.float32)
        mapped = cv2.perspectiveTransform(pt, self.homography)
        return float(mapped[0, 0, 0]), float(mapped[0, 0, 1])

    def pixel_distance_to_meters(self, p1: Tuple[float, float], p2: Tuple[float, float]) -> float:
        if self.homography is None:
            # Fallback: assume ~40 px per meter at mid-frame (uncalibrated)
            px = float(np.linalg.norm(np.array(p1) - np.array(p2)))
            return px / 40.0
        w1 = self.image_to_world(*p1)
        w2 = self.image_to_world(*p2)
        return float(np.linalg.norm(np.array(w1) - np.array(w2)))

    def save(self) -> None:
        payload = {
            "image_points": self.image_points,
            "world_points": self.world_points,
            "homography": self.homography.tolist() if self.homography is not None else None,
            "pixels_per_meter": self.pixels_per_meter,
            "distance_meters": self.distance_meters,
            "is_calibrated": self.is_calibrated,
        }
        self.path.write_text(json.dumps(payload, indent=2), encoding="utf-8")

    def load(self) -> bool:
        if not self.path.exists():
            return False
        try:
            payload = json.loads(self.path.read_text(encoding="utf-8"))
            self.image_points = payload.get("image_points", [])
            self.world_points = payload.get("world_points", [])
            H = payload.get("homography")
            self.homography = np.array(H, dtype=np.float64) if H else None
            self.pixels_per_meter = float(payload.get("pixels_per_meter", 0))
            self.distance_meters = float(payload.get("distance_meters", 12.0))
            self.is_calibrated = bool(payload.get("is_calibrated", False))
            return self.is_calibrated
        except Exception as exc:
            print(f"Calibration load failed: {exc}")
            return False

    def to_dict(self) -> dict:
        return {
            "is_calibrated": self.is_calibrated,
            "image_points": self.image_points,
            "world_points": self.world_points,
            "pixels_per_meter": round(self.pixels_per_meter, 3),
            "distance_meters": round(self.distance_meters, 3),
            "homography": self.homography.tolist() if self.homography is not None else None,
        }


# Singleton used by speed estimator / API
homography_calibrator = HomographyCalibrator()
