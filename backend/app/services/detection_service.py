from pathlib import Path
from typing import Dict
import cv2

from app.services.yolo_service import (
    vehicle_model,
    helmet_model,
    plate_model,
)

from app.services.helmet_detector import HelmetDetector
from app.services.video_processor import VideoProcessor
from app.services.vehicle_pipeline import VehiclePipeline
from app.services.statistics import StatisticsCollector
from app.services.line_counter import LineCounter
from app.services.speed_estimator import SpeedEstimator
from app.services.trajectory_manager import TrajectoryManager
from app.services.violation_manager import ViolationManager
from app.services.wrong_way_detector import WrongWayDetector
from app.services.annotator import FrameAnnotator
from app.services.plate_detector import PlateDetector
from app.services.ocr_service import OCRService
from app.services.overweight_detector import OverweightDetector
from app.services.pothole_detector import PotholeDetector
from app.services.litter_detector import LitterDetector
from app.services.challan_service import ChallanService
from app.services.red_light_detector import RedLightDetector
from app.services.triple_riding_detector import TripleRidingDetector
from app.services.near_miss_detector import NearMissDetector
from app.services.evidence_service import evidence_service
from app.services.pdf_challan_service import pdf_challan_service
from app.services.congestion_forecaster import congestion_forecaster
from app.services.plate_validator import postprocess_ocr_plate

from app.database import SessionLocal
from app.models.violation_model import TrackedVehicleRecord


def detect_vehicles(video_path: str):
    video_file = Path(video_path)
    video_name = video_file.name

    processor = VideoProcessor(video_path)
    frame_width = processor.width
    frame_height = processor.height
    fps = processor.fps

    challan_service = ChallanService()
    violation_manager = ViolationManager(
        video_name=video_name,
        challan_service=challan_service,
    )

    ocr_service = OCRService()
    plate_detector = PlateDetector()
    pipeline = VehiclePipeline(vehicle_model)
    trajectory_manager = TrajectoryManager()
    statistics = StatisticsCollector()

    line_counter = LineCounter(
        frame_height=frame_height
    )

    speed_estimator = SpeedEstimator(
        fps=fps,
        frame_height=frame_height,
        speed_limit=60.0,
        use_homography=True,
    )

    wrong_way_detector = WrongWayDetector(
        violation_manager=violation_manager,
        video_name=video_name,
    )

    helmet_detector = HelmetDetector(
        helmet_model=helmet_model,
        violation_manager=violation_manager,
        video_name=video_name,
    )

    overweight_detector = OverweightDetector(
        violation_manager=violation_manager,
    )

    pothole_detector = PotholeDetector(
        violation_manager=violation_manager,
    )

    litter_detector = LitterDetector(
        violation_manager=violation_manager,
        challan_service=challan_service,
    )

    red_light_detector = RedLightDetector(
        violation_manager=violation_manager,
        frame_height=frame_height,
        light_phase="RED",
        video_name=video_name,
    )

    triple_riding_detector = TripleRidingDetector(
        violation_manager=violation_manager,
        video_name=video_name,
    )

    near_miss_detector = NearMissDetector(
        violation_manager=violation_manager,
        video_name=video_name,
    )

    evidence_created = 0
    evidence_keys = set()
    peak_vehicles = 0

    # Dictionary to keep the final summary state of every vehicle seen
    master_vehicle_records: Dict[int, dict] = {}

    frame_number = 0

    while True:
        success, frame = processor.read()
        if not success:
            break

        frame_number += 1

        # ------------------------------------------
        # 1. Pothole / Road Surface Detection (Every 2nd frame for speed)
        # ------------------------------------------
        if frame_number % 2 == 1 or frame_number == 1:
            potholes = pothole_detector.update(frame, frame_number)
        else:
            potholes = pothole_detector.get_all_potholes()[-3:] if hasattr(pothole_detector, "get_all_potholes") else []

        # ------------------------------------------
        # 2. Vehicle Detection + Tracking
        # ------------------------------------------
        vehicle_results = vehicle_model.track(
            frame,
            persist=True,
            tracker="bytetrack.yaml",
            verbose=False,
        )

        # ------------------------------------------
        # 3. Build Vehicle Objects
        # ------------------------------------------
        vehicles = pipeline.build(
            vehicle_results,
            frame_number,
        )

        # ------------------------------------------
        # 4. Plate Detection (Only when vehicles present)
        # ------------------------------------------
        plate_results = None
        if len(vehicles) > 0:
            plate_results = plate_model.predict(
                frame,
                verbose=False,
                conf=0.25,
            )

        # ------------------------------------------
        # 5. Core Vehicle Analytics
        # ------------------------------------------
        peak_vehicles = max(peak_vehicles, len(vehicles))

        for vehicle in vehicles:
            trajectory_manager.update(vehicle)
            statistics.update(vehicle)
            line_counter.update(vehicle)
            speed_estimator.update(vehicle)
            violation_manager.add_overspeed(vehicle, video_name=video_name)
            wrong_way_detector.update(vehicle)
            overweight_detector.update(vehicle, frame_width=frame_width, frame_height=frame_height)
            red_light_detector.update(vehicle)

        # ------------------------------------------
        # 6. Helmet Detection
        # ------------------------------------------
        helmet_detector.update(
            frame,
            vehicles,
        )

        # ------------------------------------------
        # 7. Plate Detection + Selective OCR Caching
        # ------------------------------------------
        plate_detector.update(
            frame,
            vehicles,
            plate_results,
        )

        for vehicle in vehicles:
            if vehicle.plate_detected and vehicle.plate_crop is not None:
                # Persistent per-track plate recognition (avoid redundant OCR passes)
                cached_text = plate_detector.get_cached_text(vehicle.track_id)
                if not cached_text or len(str(cached_text).strip()) < 3:
                    read_text = ocr_service.read_plate(vehicle.plate_crop)
                    if read_text and len(str(read_text).strip()) >= 3:
                        read_text = postprocess_ocr_plate(read_text) or read_text
                        plate_detector.update_cached_text(vehicle.track_id, read_text)
                        vehicle.plate_text = read_text
                else:
                    vehicle.plate_text = cached_text

        # ------------------------------------------
        # 8. Littering + Triple-Riding + Near-Miss
        # ------------------------------------------
        litter_detector.update(
            frame=frame,
            vehicles=vehicles,
            yolo_results=vehicle_results,
            frame_number=frame_number,
            video_name=video_name,
        )
        triple_riding_detector.update(vehicles, vehicle_results)
        near_miss_detector.update(vehicles)

        # Evidence packages once per track+violation type
        for vehicle in vehicles:
            flags = []
            if vehicle.overspeed:
                flags.append("overspeed")
            if vehicle.wrong_way:
                flags.append("wrong_way")
            if vehicle.has_helmet is False:
                flags.append("no_helmet")
            if vehicle.metadata.get("red_light"):
                flags.append("red_light")
            if vehicle.metadata.get("triple_riding"):
                flags.append("triple_riding")
            if vehicle.metadata.get("near_miss"):
                flags.append("near_miss")
            for flag in flags:
                key = (vehicle.track_id, flag)
                if key in evidence_keys or evidence_created >= 40:
                    continue
                evidence_keys.add(key)
                evidence_service.create_package(
                    frame=frame,
                    violation_type=flag,
                    track_id=vehicle.track_id,
                    plate_number=vehicle.plate_text or "",
                    frame_number=frame_number,
                    video_name=video_name,
                    plate_crop=vehicle.plate_crop,
                    bbox=vehicle.bbox,
                    metadata={"all_flags": flags},
                )
                evidence_created += 1

        # ------------------------------------------
        # 9. Update Master Records for Vehicle Registry
        # ------------------------------------------
        for vehicle in vehicles:
            tid = vehicle.track_id
            if tid not in master_vehicle_records:
                master_vehicle_records[tid] = {
                    "track_id": tid,
                    "video_name": video_name,
                    "class_name": vehicle.class_name,
                    "confidence": vehicle.confidence,
                    "speed": vehicle.speed,
                    "direction": vehicle.direction,
                    "has_helmet": vehicle.has_helmet,
                    "plate_text": vehicle.plate_text,
                    "is_overweight": vehicle.is_overweight,
                    "estimated_weight": vehicle.estimated_weight,
                    "littered": vehicle.littered,
                    "wrong_way": vehicle.wrong_way,
                    "overspeed": vehicle.overspeed,
                    "frame_number": frame_number,
                    "timestamp": processor.cap.get(cv2.CAP_PROP_POS_MSEC) if hasattr(processor, "cap") else 0,
                }
            else:
                rec = master_vehicle_records[tid]
                rec["confidence"] = max(rec["confidence"], vehicle.confidence)
                if vehicle.speed is not None:
                    rec["speed"] = vehicle.speed
                if vehicle.direction:
                    rec["direction"] = vehicle.direction
                if vehicle.has_helmet is not None:
                    rec["has_helmet"] = vehicle.has_helmet
                if vehicle.plate_text:
                    rec["plate_text"] = vehicle.plate_text
                if vehicle.is_overweight:
                    rec["is_overweight"] = True
                    rec["estimated_weight"] = vehicle.estimated_weight
                if vehicle.littered:
                    rec["littered"] = True
                if vehicle.wrong_way:
                    rec["wrong_way"] = True
                if vehicle.overspeed:
                    rec["overspeed"] = True
                rec["frame_number"] = frame_number

        # ------------------------------------------
        # 10. Frame Annotation
        # ------------------------------------------
        annotated = FrameAnnotator.draw(
            frame=frame,
            results=vehicle_results,
            vehicles=vehicles,
            line_counter=line_counter,
            speed_estimator=speed_estimator,
            potholes=potholes,
        )

        processor.write(annotated)

    processor.release()
    violation_manager.save_to_database()

    # Save master vehicle records to database
    _save_vehicles_to_db(master_vehicle_records.values())

    all_violations = violation_manager.get_all()
    all_challans = challan_service.get_all_challans(video_name=video_name)

    # Generate PDF/HTML challan receipts for issued citations
    for ch in all_challans[:25]:
        try:
            pdf_challan_service.generate(ch)
        except Exception:
            pass

    congestion = congestion_forecaster.record(
        vehicle_count=peak_vehicles,
        camera_id="batch_upload",
        persist=True,
    )

    return {
        "statistics": statistics.get_statistics(),
        "vehicles_crossed": line_counter.vehicle_count,
        "speed_estimation": speed_estimator.vehicle_speed,
        "speed_calibration": getattr(speed_estimator, "calibration_mode", "uncalibrated"),
        "violations": all_violations,
        "challans": all_challans,
        "potholes": pothole_detector.get_all_potholes(),
        "evidence_count": evidence_created,
        "congestion": congestion,
        "output_video": str(processor.output_path),
        "output_filename": processor.output_path.name,
    }


def _save_vehicles_to_db(vehicle_records):
    db = SessionLocal()
    try:
        for rec in vehicle_records:
            exists = db.query(TrackedVehicleRecord).filter(
                TrackedVehicleRecord.video_name == rec.get("video_name", ""),
                TrackedVehicleRecord.track_id == rec["track_id"],
            ).first()

            if exists:
                exists.speed = rec.get("speed")
                exists.direction = rec.get("direction")
                exists.has_helmet = rec.get("has_helmet")
                exists.plate_text = rec.get("plate_text")
                exists.is_overweight = rec.get("is_overweight", False)
                exists.estimated_weight = rec.get("estimated_weight")
                exists.littered = rec.get("littered", False)
                exists.wrong_way = rec.get("wrong_way", False)
                exists.overspeed = rec.get("overspeed", False)
                exists.frame_number = rec.get("frame_number", 0)
            else:
                db.add(
                    TrackedVehicleRecord(
                        video_name=rec.get("video_name", ""),
                        track_id=rec["track_id"],
                        class_name=rec["class_name"],
                        confidence=rec["confidence"],
                        speed=rec.get("speed"),
                        direction=rec.get("direction"),
                        has_helmet=rec.get("has_helmet"),
                        plate_text=rec.get("plate_text"),
                        is_overweight=rec.get("is_overweight", False),
                        estimated_weight=rec.get("estimated_weight"),
                        littered=rec.get("littered", False),
                        wrong_way=rec.get("wrong_way", False),
                        overspeed=rec.get("overspeed", False),
                        frame_number=rec.get("frame_number", 0),
                    )
                )
        db.commit()
    except Exception as e:
        db.rollback()
        print(f"Warning saving vehicle records to DB: {e}")
    finally:
        db.close()
