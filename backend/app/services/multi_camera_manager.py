"""
Multi-camera command-center manager.
Runs several live sources with independent AI pipelines (threaded).
"""

from __future__ import annotations

import threading
import time
from typing import Dict, Optional

import cv2

from app.services.yolo_service import vehicle_model, helmet_model
from app.services.vehicle_pipeline import VehiclePipeline
from app.services.line_counter import LineCounter
from app.services.speed_estimator import SpeedEstimator
from app.services.trajectory_manager import TrajectoryManager
from app.services.violation_manager import ViolationManager
from app.services.wrong_way_detector import WrongWayDetector
from app.services.helmet_detector import HelmetDetector
from app.services.annotator import FrameAnnotator
from app.services.challan_service import ChallanService
from app.services.red_light_detector import RedLightDetector
from app.services.triple_riding_detector import TripleRidingDetector
from app.services.near_miss_detector import NearMissDetector
from app.services.congestion_forecaster import congestion_forecaster
from app.database import SessionLocal
from app.models.security_models import CameraFeed


class _CameraWorker:
    def __init__(self, camera_id: str, name: str, source: str):
        self.camera_id = camera_id
        self.name = name
        self.source = source
        self.is_running = False
        self.cap: Optional[cv2.VideoCapture] = None
        self.thread: Optional[threading.Thread] = None
        self.lock = threading.Lock()
        self.latest_jpeg: Optional[bytes] = None
        self.reconnect_attempts = 0
        self.active_vehicles = 0
        self.total_violations = 0
        self.last_error = ""

        self.challan_service = ChallanService()
        self.violation_manager = ViolationManager(
            video_name=f"cam_{camera_id}",
            challan_service=self.challan_service,
        )
        self.pipeline = VehiclePipeline(vehicle_model)
        self.trajectory = TrajectoryManager()
        self.line_counter = LineCounter(frame_height=720)
        self.speed = SpeedEstimator(fps=20.0, frame_height=720)
        self.wrong_way = WrongWayDetector(
            violation_manager=self.violation_manager,
            video_name=f"cam_{camera_id}",
        )
        self.helmet = HelmetDetector(
            helmet_model=helmet_model,
            violation_manager=self.violation_manager,
            video_name=f"cam_{camera_id}",
        )
        self.red_light = RedLightDetector(
            violation_manager=self.violation_manager,
            video_name=f"cam_{camera_id}",
        )
        self.triple = TripleRidingDetector(
            violation_manager=self.violation_manager,
            video_name=f"cam_{camera_id}",
        )
        self.near_miss = NearMissDetector(
            violation_manager=self.violation_manager,
            video_name=f"cam_{camera_id}",
        )
        self.frame_number = 0
        self.last_db_save = 0.0

    def start(self) -> bool:
        self.stop()
        src = 0 if self.source in ("0", "", "webcam") else self.source
        self.cap = cv2.VideoCapture(src)
        if not self.cap.isOpened():
            self.last_error = f"Cannot open source {self.source}"
            return False
        self.is_running = True
        self.thread = threading.Thread(target=self._loop, daemon=True)
        self.thread.start()
        return True

    def stop(self) -> None:
        self.is_running = False
        if self.cap:
            try:
                self.cap.release()
            except Exception:
                pass
            self.cap = None

    def _loop(self) -> None:
        while self.is_running:
            if self.cap is None or not self.cap.isOpened():
                self._reconnect()
                continue

            ok, frame = self.cap.read()
            if not ok or frame is None:
                self.reconnect_attempts += 1
                self._reconnect()
                continue

            self.reconnect_attempts = 0
            self.frame_number += 1
            try:
                results = vehicle_model.track(
                    frame, persist=True, tracker="bytetrack.yaml", verbose=False
                )
                vehicles = self.pipeline.build(results, self.frame_number)
                for v in vehicles:
                    self.trajectory.update(v)
                    self.line_counter.update(v)
                    self.speed.update(v)
                    self.violation_manager.add_overspeed(v, video_name=f"cam_{self.camera_id}")
                    self.wrong_way.update(v)
                    self.red_light.update(v)
                self.helmet.update(frame, vehicles)
                self.triple.update(vehicles, results)
                self.near_miss.update(vehicles)

                annotated = FrameAnnotator.draw(
                    frame=frame,
                    results=results,
                    vehicles=vehicles,
                    line_counter=self.line_counter,
                    speed_estimator=self.speed,
                    potholes=[],
                )
                self.active_vehicles = len(vehicles)
                self.total_violations = self.violation_manager.get_count()

                if self.frame_number % 30 == 0:
                    congestion_forecaster.record(
                        vehicle_count=self.active_vehicles,
                        camera_id=self.camera_id,
                        persist=True,
                    )

                now = time.time()
                if now - self.last_db_save > 8:
                    self.violation_manager.save_to_database()
                    self.last_db_save = now

                ok_j, buf = cv2.imencode(".jpg", annotated, [int(cv2.IMWRITE_JPEG_QUALITY), 70])
                if ok_j:
                    with self.lock:
                        self.latest_jpeg = buf.tobytes()
            except Exception as exc:
                self.last_error = str(exc)
                time.sleep(0.05)

    def _reconnect(self) -> None:
        time.sleep(min(5, 0.5 * max(1, self.reconnect_attempts)))
        if self.cap:
            try:
                self.cap.release()
            except Exception:
                pass
        src = 0 if self.source in ("0", "", "webcam") else self.source
        self.cap = cv2.VideoCapture(src)

    def mjpeg_generator(self):
        while self.is_running:
            with self.lock:
                frame = self.latest_jpeg
            if frame:
                yield (
                    b"--frame\r\nContent-Type: image/jpeg\r\n\r\n" + frame + b"\r\n"
                )
            time.sleep(0.04)


class MultiCameraManager:
    def __init__(self):
        self.cameras: Dict[str, _CameraWorker] = {}
        self.lock = threading.Lock()

    def register(self, camera_id: str, name: str, source: str, location: str = "") -> dict:
        with self.lock:
            worker = _CameraWorker(camera_id, name, source)
            ok = worker.start()
            if not ok:
                return {"success": False, "error": worker.last_error}
            self.cameras[camera_id] = worker

        db = SessionLocal()
        try:
            existing = db.query(CameraFeed).filter(CameraFeed.camera_id == camera_id).first()
            if existing:
                existing.name = name
                existing.source_url = source
                existing.location = location
                existing.is_active = True
            else:
                db.add(
                    CameraFeed(
                        camera_id=camera_id,
                        name=name,
                        source_url=source,
                        location=location,
                        is_active=True,
                    )
                )
            db.commit()
        except Exception:
            db.rollback()
        finally:
            db.close()

        return {"success": True, "camera_id": camera_id, "name": name, "source": source}

    def stop(self, camera_id: str) -> dict:
        with self.lock:
            worker = self.cameras.pop(camera_id, None)
        if worker:
            worker.stop()
        return {"success": True, "camera_id": camera_id}

    def stop_all(self) -> None:
        with self.lock:
            ids = list(self.cameras.keys())
        for cid in ids:
            self.stop(cid)

    def status(self) -> list:
        out = []
        with self.lock:
            items = list(self.cameras.items())
        for cid, w in items:
            out.append(
                {
                    "camera_id": cid,
                    "name": w.name,
                    "source": w.source,
                    "is_running": w.is_running,
                    "active_vehicles": w.active_vehicles,
                    "total_violations": w.total_violations,
                    "last_error": w.last_error,
                    "stream_url": f"/api/cameras/{cid}/stream",
                }
            )
        return out

    def get_worker(self, camera_id: str) -> Optional[_CameraWorker]:
        return self.cameras.get(camera_id)


multi_camera_manager = MultiCameraManager()
