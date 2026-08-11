from fastapi import APIRouter

from app.database import SessionLocal
from app.models.violation_model import Violation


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
        "status": "ok"
    }


# =========================================================
# VIOLATIONS
# =========================================================

@router.get("/violations")
def get_violations():

    db = SessionLocal()

    try:

        violations = db.query(
            Violation
        ).all()

        result = []

        for violation in violations:

            result.append({

                "id": violation.id,

                "violation_type":
                    violation.violation_type,

                "track_id":
                    violation.track_id,

                "vehicle_type":
                    violation.vehicle_type,

                "confidence":
                    violation.confidence,

                "frame_number":
                    violation.frame_number,

                "timestamp":
                    violation.timestamp,

                # Do NOT return violation.metadata here.
                # SQLAlchemy reserves "metadata".
                "metadata": {}

            })

        return result

    finally:

        db.close()


# =========================================================
# STATISTICS
# =========================================================

@router.get("/statistics")
def statistics():

    db = SessionLocal()

    try:

        violations = db.query(
            Violation
        ).all()

        overspeed = 0
        wrong_way = 0
        helmet = 0

        for violation in violations:

            if violation.violation_type == "overspeed":

                overspeed += 1

            elif violation.violation_type == "wrong_way":

                wrong_way += 1

            elif violation.violation_type == "no_helmet":

                helmet += 1

        return {

            "total": len(violations),

            "overspeed": overspeed,

            "wrong_way": wrong_way,

            "no_helmet": helmet,

        }

    finally:

        db.close()


# =========================================================
# VEHICLES
# =========================================================

@router.get("/vehicles")
def get_vehicles():

    db = SessionLocal()

    try:

        violations = db.query(
            Violation
        ).all()

        vehicles = {}

        for violation in violations:

            track_id = violation.track_id

            # ---------------------------------------------
            # Create vehicle record
            # ---------------------------------------------

            if track_id not in vehicles:

                vehicles[track_id] = {

                    "track_id": track_id,

                    "vehicle_type": (
                        violation.vehicle_type
                        if violation.vehicle_type
                        else "unknown"
                    ),

                    "confidence": (
                        float(violation.confidence)
                        if violation.confidence is not None
                        else 0
                    ),

                    "frame_number": (
                        violation.frame_number
                        if violation.frame_number is not None
                        else 0
                    ),

                    "timestamp": violation.timestamp,

                    "violations": []

                }

            # ---------------------------------------------
            # Add violation information
            # ---------------------------------------------

            vehicles[track_id]["violations"].append({

                "violation_type":
                    violation.violation_type,

                "frame_number":
                    violation.frame_number,

                "timestamp":
                    violation.timestamp,

                "confidence": (
                    float(violation.confidence)
                    if violation.confidence is not None
                    else 0
                )

            })

        # -------------------------------------------------
        # Convert dictionary to list
        # -------------------------------------------------

        vehicle_list = list(
            vehicles.values()
        )

        return {

            "total": len(vehicle_list),

            "vehicles": vehicle_list

        }

    finally:

        db.close()