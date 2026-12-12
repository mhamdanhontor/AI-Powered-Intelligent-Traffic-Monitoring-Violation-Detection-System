import json
from typing import Optional
from fastapi import APIRouter, HTTPException, Query
from app.database import SessionLocal
from app.models.violation_model import Violation, TrackedVehicleRecord, ChallanRecord


router = APIRouter(
    prefix="/api",
    tags=["Dashboard"],
)


# =========================================================
# HEALTH
# =========================================================

@router.get("/health")
def health():
    return {
        "status": "ok",
        "service": "AI Traffic Analysis System",
        "version": "2.0.0",
    }


# =========================================================
# VIOLATIONS
# =========================================================

@router.get("/violations")
def get_violations(video_name: Optional[str] = Query(None)):
    db = SessionLocal()
    try:
        query = db.query(Violation)
        if video_name:
            query = query.filter(Violation.video_name == video_name)
        violations = query.order_by(Violation.id.desc()).all()

        result = []
        for v in violations:
            meta = {}
            if v.violation_metadata:
                try:
                    meta = json.loads(v.violation_metadata)
                except Exception:
                    meta = {}

            result.append({
                "id": v.id,
                "video_name": v.video_name,
                "violation_type": v.violation_type,
                "track_id": v.track_id,
                "vehicle_type": v.vehicle_type,
                "confidence": v.confidence,
                "frame_number": v.frame_number,
                "timestamp": v.timestamp,
                "plate_text": v.plate_text or "",
                "challan_id": v.challan_id or "",
                "fine_amount": v.fine_amount or 0.0,
                "metadata": meta,
            })

        return result
    finally:
        db.close()


# =========================================================
# STATISTICS
# =========================================================

@router.get("/statistics")
def statistics(video_name: Optional[str] = Query(None)):
    db = SessionLocal()
    try:
        q_v = db.query(Violation)
        q_c = db.query(ChallanRecord)
        q_t = db.query(TrackedVehicleRecord)

        if video_name:
            q_v = q_v.filter(Violation.video_name == video_name)
            q_c = q_c.filter(ChallanRecord.video_name == video_name)
            q_t = q_t.filter(TrackedVehicleRecord.video_name == video_name)

        violations = q_v.all()
        challans = q_c.all()
        total_tracked = q_t.count()

        overspeed = 0
        wrong_way = 0
        helmet = 0
        overweight = 0
        pothole = 0
        littering = 0
        red_light = 0
        triple_riding = 0
        near_miss = 0
        total_fines = 0.0

        for v in violations:
            v_type = v.violation_type.lower()
            if v_type == "overspeed":
                overspeed += 1
            elif v_type == "wrong_way":
                wrong_way += 1
            elif v_type == "no_helmet":
                helmet += 1
            elif v_type == "overweight":
                overweight += 1
            elif v_type == "pothole":
                pothole += 1
            elif v_type == "littering":
                littering += 1
            elif v_type == "red_light":
                red_light += 1
            elif v_type == "triple_riding":
                triple_riding += 1
            elif v_type == "near_miss":
                near_miss += 1

        for c in challans:
            total_fines += (c.fine_amount or 0.0)

        return {
            "total": len(violations),
            "total_vehicles": total_tracked,
            "overspeed": overspeed,
            "wrong_way": wrong_way,
            "no_helmet": helmet,
            "overweight": overweight,
            "pothole": pothole,
            "littering": littering,
            "red_light": red_light,
            "triple_riding": triple_riding,
            "near_miss": near_miss,
            "total_challans": len(challans),
            "total_fines": round(total_fines, 2),
        }
    finally:
        db.close()


# =========================================================
# VEHICLES
# =========================================================

@router.get("/vehicles")
def get_vehicles(video_name: Optional[str] = Query(None)):
    db = SessionLocal()
    try:
        valid_classes = [
            "car", "motorcycle", "motorbike", "bus", "truck",
            "bicycle", "van", "suv", "rickshaw", "auto_rickshaw"
        ]
        q_t = db.query(TrackedVehicleRecord).filter(TrackedVehicleRecord.class_name.in_(valid_classes))
        if video_name:
            q_t = q_t.filter(TrackedVehicleRecord.video_name == video_name)
        vehicle_records = q_t.order_by(TrackedVehicleRecord.id.desc()).all()

        # If tracked_vehicles table is empty (e.g. legacy data), fallback to violations
        if not vehicle_records:
            q_v = db.query(Violation)
            if video_name:
                q_v = q_v.filter(Violation.video_name == video_name)
            violations = q_v.all()
            vehicles = {}
            for v in violations:
                tid = v.track_id
                if tid not in vehicles:
                    vehicles[tid] = {
                        "track_id": tid,
                        "class_name": v.vehicle_type or "unknown",
                        "vehicle_type": v.vehicle_type or "unknown",
                        "confidence": float(v.confidence) if v.confidence is not None else 0.0,
                        "speed": None,
                        "direction": "N/A",
                        "has_helmet": None,
                        "plate_text": v.plate_text or "",
                        "is_overweight": False,
                        "littered": False,
                        "wrong_way": v.violation_type == "wrong_way",
                        "overspeed": v.violation_type == "overspeed",
                        "frame_number": v.frame_number,
                        "timestamp": v.timestamp,
                        "violations": [],
                    }
                vehicles[tid]["violations"].append({
                    "violation_type": v.violation_type,
                    "confidence": float(v.confidence) if v.confidence is not None else 0.0,
                    "frame_number": v.frame_number,
                })
            vehicle_list = list(vehicles.values())
            return {
                "total": len(vehicle_list),
                "vehicles": vehicle_list,
            }

        # Otherwise map tracked vehicles
        result_vehicles = []
        for r in vehicle_records:
            # Query violations specifically for this vehicle
            v_items = db.query(Violation).filter(
                Violation.track_id == r.track_id,
                Violation.video_name == r.video_name,
            ).all()

            v_list = []
            for vi in v_items:
                v_list.append({
                    "violation_type": vi.violation_type,
                    "confidence": vi.confidence,
                    "frame_number": vi.frame_number,
                    "challan_id": vi.challan_id,
                    "fine_amount": vi.fine_amount,
                })

            result_vehicles.append({
                "id": r.id,
                "track_id": r.track_id,
                "video_name": r.video_name,
                "class_name": r.class_name,
                "vehicle_type": r.class_name,
                "confidence": r.confidence,
                "speed": r.speed,
                "direction": r.direction or "N/A",
                "has_helmet": r.has_helmet,
                "helmet_detected": r.has_helmet,
                "plate_text": r.plate_text or "",
                "number_plate": r.plate_text or "",
                "is_overweight": r.is_overweight,
                "estimated_weight": r.estimated_weight,
                "littered": r.littered,
                "wrong_way": r.wrong_way,
                "overspeed": r.overspeed,
                "frame_number": r.frame_number,
                "violations": v_list,
            })

        return {
            "total": len(result_vehicles),
            "vehicles": result_vehicles,
        }
    finally:
        db.close()


# =========================================================
# CHALLANS
# =========================================================

@router.get("/challans")
def get_challans(video_name: Optional[str] = Query(None)):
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
        return {
            "total": len(results),
            "challans": results,
        }
    finally:
        db.close()


@router.get("/challans/{challan_no}")
def get_challan_detail(challan_no: str):
    db = SessionLocal()
    try:
        r = db.query(ChallanRecord).filter(ChallanRecord.challan_no == challan_no).first()
        if not r:
            raise HTTPException(status_code=404, detail="Challan not found")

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


# =========================================================
# POTHOLES / ROAD HAZARDS
# =========================================================

@router.get("/potholes")
def get_potholes(video_name: Optional[str] = Query(None)):
    db = SessionLocal()
    try:
        query = db.query(Violation).filter(Violation.violation_type == "pothole")
        if video_name:
            query = query.filter(Violation.video_name == video_name)
        potholes = query.order_by(Violation.id.desc()).all()

        results = []
        for p in potholes:
            meta = {}
            if p.violation_metadata:
                try:
                    meta = json.loads(p.violation_metadata)
                except Exception:
                    pass

            results.append({
                "id": p.id,
                "video_name": p.video_name,
                "pothole_id": p.track_id,
                "confidence": p.confidence,
                "frame_number": p.frame_number,
                "timestamp": p.timestamp,
                "severity": meta.get("severity", "Moderate"),
                "area_pixels": meta.get("area_pixels", 0),
                "coordinates": meta.get("coordinates", "N/A"),
                "status": meta.get("status", "Maintenance Required"),
            })
        return {
            "total": len(results),
            "potholes": results,
        }
    finally:
        db.close()
