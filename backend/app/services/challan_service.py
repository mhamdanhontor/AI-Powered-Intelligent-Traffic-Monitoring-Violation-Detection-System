from datetime import datetime
from uuid import uuid4
from typing import List, Dict, Optional
from app.database import SessionLocal
from app.models.violation_model import ChallanRecord


class ChallanService:
    """
    Automated Electronic Challan (E-Ticket) Generation System.
    Generates legal citation records for detected traffic violations
    including Littering, Over-weight Vehicles, Speeding, Wrong-Way, and Helmet violations.
    """

    FINE_RULES = {
        "littering": {
            "code": "PEPA-SEC-144-LITTER",
            "title": "Illegal Waste Disposal / Road Littering",
            "base_fine": 2500.0,
            "authority": "Environmental Protection & Traffic Enforcement Wing",
        },
        "overweight": {
            "code": "NH-SEC-78-AXLE",
            "title": "Overweight / Commercial Load Exceedance",
            "base_fine": 5000.0,
            "authority": "National Highway & Road Transport Authority",
        },
        "overspeed": {
            "code": "MVO-SEC-112-SPEED",
            "title": "Excess Speed Violation",
            "base_fine": 2000.0,
            "authority": "Traffic Police Department",
        },
        "wrong_way": {
            "code": "MVO-SEC-87-WRONGWAY",
            "title": "Reckless One-Way / Wrong-Way Driving",
            "base_fine": 3000.0,
            "authority": "Traffic Police Department",
        },
        "no_helmet": {
            "code": "MVO-SEC-89A-HELMET",
            "title": "Failure to Wear Safety Helmet",
            "base_fine": 1000.0,
            "authority": "Traffic Police Department",
        },
        "red_light": {
            "code": "MVO-SEC-99-SIGNAL",
            "title": "Disregarding Traffic Signal / Red Light Jump",
            "base_fine": 4000.0,
            "authority": "Traffic Police Department",
        },
        "triple_riding": {
            "code": "MVO-SEC-98-OVERLOAD",
            "title": "Motorcycle Triple Riding / Excess Passengers",
            "base_fine": 1500.0,
            "authority": "Traffic Police Department",
        },
        "near_miss": {
            "code": "SAFE-ALERT-NEARMISS",
            "title": "Near-Miss / Collision Risk Event (Advisory)",
            "base_fine": 0.0,
            "authority": "Road Safety Analytics Unit",
        },
    }

    def __init__(self):
        self.issued_challans: Dict[str, dict] = {}

    def issue_challan(
        self,
        violation_type: str,
        track_id: int,
        vehicle_type: str,
        plate_number: str = "UNKNOWN",
        frame_number: int = 0,
        fine_amount: Optional[float] = None,
        violation_code: Optional[str] = None,
        description: str = "",
        video_name: str = "",
    ) -> dict:
        v_key = violation_type.lower()
        rule = self.FINE_RULES.get(v_key, {
            "code": "TRAFFIC-RULE-GENERIC",
            "title": violation_type.replace("_", " ").title(),
            "base_fine": 1500.0,
            "authority": "City Traffic Enforcement Authority",
        })

        assigned_fine = fine_amount if fine_amount is not None else rule["base_fine"]
        assigned_code = violation_code if violation_code else rule["code"]

        # Generate unique Challan reference
        challan_no = f"CH-2026-{uuid4().hex[:8].upper()}"
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        challan_data = {
            "challan_no": challan_no,
            "video_name": video_name,
            "violation_type": violation_type,
            "title": rule.get("title", violation_type.title()),
            "authority": rule.get("authority", "Traffic Authority"),
            "track_id": track_id,
            "vehicle_type": vehicle_type,
            "plate_number": plate_number if plate_number else "NOT RECOGNIZED",
            "fine_amount": float(assigned_fine),
            "violation_code": assigned_code,
            "description": description or f"Traffic citation for {rule.get('title', violation_type)}",
            "status": "ISSUED",
            "frame_number": frame_number,
            "timestamp": timestamp,
        }

        self.issued_challans[challan_no] = challan_data

        # Persist to database
        db = SessionLocal()
        try:
            record = ChallanRecord(
                challan_no=challan_no,
                video_name=video_name,
                violation_type=violation_type,
                track_id=track_id,
                vehicle_type=vehicle_type,
                plate_number=plate_number or "UNKNOWN",
                fine_amount=float(assigned_fine),
                violation_code=assigned_code,
                description=challan_data["description"],
                status="ISSUED",
                frame_number=frame_number,
                timestamp=timestamp,
            )
            db.add(record)
            db.commit()
        except Exception as e:
            db.rollback()
            print(f"Warning saving challan to DB: {e}")
        finally:
            db.close()

        return challan_data

    def get_all_challans(self, video_name: Optional[str] = None) -> List[dict]:
        db = SessionLocal()
        try:
            query = db.query(ChallanRecord)
            if video_name:
                query = query.filter(ChallanRecord.video_name == video_name)
            records = query.order_by(ChallanRecord.id.desc()).all()

            results = []
            for r in records:
                results.append({
                    "id": r.id,
                    "challan_no": r.challan_no,
                    "video_name": r.video_name,
                    "violation_type": r.violation_type,
                    "track_id": r.track_id,
                    "vehicle_type": r.vehicle_type,
                    "plate_number": r.plate_number,
                    "fine_amount": r.fine_amount,
                    "violation_code": r.violation_code,
                    "description": r.description,
                    "status": r.status,
                    "frame_number": r.frame_number,
                    "timestamp": r.timestamp,
                })
            return results
        finally:
            db.close()

    def get_challan(self, challan_no: str) -> Optional[dict]:
        db = SessionLocal()
        try:
            r = db.query(ChallanRecord).filter(ChallanRecord.challan_no == challan_no).first()
            if not r:
                return self.issued_challans.get(challan_no)
            return {
                "id": r.id,
                "challan_no": r.challan_no,
                "video_name": r.video_name,
                "violation_type": r.violation_type,
                "track_id": r.track_id,
                "vehicle_type": r.vehicle_type,
                "plate_number": r.plate_number,
                "fine_amount": r.fine_amount,
                "violation_code": r.violation_code,
                "description": r.description,
                "status": r.status,
                "frame_number": r.frame_number,
                "timestamp": r.timestamp,
            }
        finally:
            db.close()

