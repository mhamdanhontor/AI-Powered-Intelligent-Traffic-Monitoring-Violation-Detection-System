from datetime import datetime
import json
from pathlib import Path
from typing import Dict, List, Optional
from app.database import SessionLocal
from app.models.violation_model import Violation
from app.config import BASE_DIR


class ViolationManager:
    JSON_FILE = BASE_DIR / "violations.json"

    def __init__(self, video_name: str = "", challan_service=None):
        self.video_name = video_name
        self.challan_service = challan_service
        self.violations: Dict[tuple, dict] = {}
        self.active_keys = set()

    def add_violation(
        self,
        violation_type: str,
        track_id: int,
        vehicle_type: str,
        frame_number: int,
        confidence: float,
        metadata: Optional[dict] = None,
        video_name: str = "",
        plate_text: str = "",
        fine_amount: Optional[float] = None,
    ):
        v_name = video_name or self.video_name
        key = (v_name, violation_type, track_id)

        if key in self.active_keys:
            return self.violations.get(key)

        self.active_keys.add(key)
        now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        # Automatically issue Challan if service is available
        challan_no = ""
        issued_fine = float(fine_amount or 0.0)
        if self.challan_service and violation_type not in ("pothole", "near_miss"):
            ch = self.challan_service.issue_challan(
                violation_type=violation_type,
                track_id=track_id,
                vehicle_type=vehicle_type,
                plate_number=plate_text or "UNKNOWN",
                frame_number=frame_number,
                fine_amount=fine_amount,
                description=metadata.get("offense", "") if metadata else "",
                video_name=v_name,
            )
            challan_no = ch.get("challan_no", "")
            issued_fine = float(ch.get("fine_amount", issued_fine) or issued_fine)

        violation_entry = {
            "violation_type": violation_type,
            "track_id": track_id,
            "vehicle_type": vehicle_type,
            "frame_number": frame_number,
            "confidence": round(float(confidence), 2),
            "timestamp": now_str,
            "video_name": v_name,
            "plate_text": plate_text or "",
            "challan_id": challan_no,
            "fine_amount": issued_fine,
            "metadata": metadata or {},
        }

        self.violations[key] = violation_entry
        return violation_entry

    def remove_violation(
        self,
        violation_type: str,
        track_id: int,
    ):
        key = (self.video_name, violation_type, track_id)
        self.active_keys.discard(key)
        self.violations.pop(key, None)

    def get_all(self) -> List[dict]:
        return list(self.violations.values())

    def get_count(self) -> int:
        return len(self.violations)

    def clear(self):
        self.violations.clear()
        self.active_keys.clear()

    def add_overspeed(self, vehicle, video_name: str = ""):
        if not vehicle.overspeed:
            return

        speed_val = vehicle.speed or 0.0
        limit_val = getattr(vehicle, "speed_limit", 60.0) or 60.0
        excess = max(0.0, speed_val - limit_val)
        fine = 1500.0 + (excess * 50.0)

        self.add_violation(
            violation_type="overspeed",
            track_id=vehicle.track_id,
            vehicle_type=vehicle.class_name,
            frame_number=vehicle.frame_number,
            confidence=1.0,
            metadata={
                "speed_kmh": speed_val,
                "speed_limit_kmh": limit_val,
                "excess_kmh": round(excess, 1),
            },
            video_name=video_name or self.video_name,
            plate_text=vehicle.plate_text or "",
            fine_amount=round(fine, 2),
        )

    def save_to_database(self):
        db = SessionLocal()
        try:
            for violation in self.violations.values():
                exists = db.query(Violation).filter(
                    Violation.video_name == violation["video_name"],
                    Violation.track_id == violation["track_id"],
                    Violation.violation_type == violation["violation_type"],
                ).first()

                if exists:
                    continue

                db.add(
                    Violation(
                        video_name=violation["video_name"],
                        violation_type=violation["violation_type"],
                        track_id=violation["track_id"],
                        vehicle_type=violation["vehicle_type"],
                        frame_number=violation["frame_number"],
                        confidence=violation["confidence"],
                        timestamp=violation["timestamp"],
                        plate_text=violation.get("plate_text", ""),
                        challan_id=violation.get("challan_id", ""),
                        fine_amount=violation.get("fine_amount", 0.0),
                        violation_metadata=json.dumps(
                            violation["metadata"], ensure_ascii=False
                        ),
                    )
                )

            db.commit()
        except Exception as e:
            db.rollback()
            print(f"Warning saving violations to DB: {e}")
        finally:
            db.close()

        self.save_to_json()

    def save_to_json(self):
        data = list(self.violations.values())
        try:
            with open(
                self.JSON_FILE,
                "w",
                encoding="utf-8",
            ) as f:
                json.dump(
                    data,
                    f,
                    indent=4,
                    ensure_ascii=False,
                )
        except Exception as e:
            print(f"Warning saving violations.json: {e}")
