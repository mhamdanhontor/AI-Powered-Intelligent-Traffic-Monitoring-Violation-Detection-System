from sqlalchemy import Column, Float, Integer, String, Text, Boolean
from app.database import Base


class Violation(Base):
    __tablename__ = "violations"

    id = Column(
        Integer,
        primary_key=True,
        index=True,
    )

    video_name = Column(
        String,
        nullable=True,
        default="",
    )

    violation_type = Column(
        String,
        nullable=False,
    )

    track_id = Column(
        Integer,
        nullable=False,
    )

    vehicle_type = Column(
        String,
        nullable=False,
    )

    frame_number = Column(
        Integer,
        nullable=False,
    )

    confidence = Column(
        Float,
        nullable=False,
    )

    timestamp = Column(
        String,
        nullable=False,
    )

    plate_text = Column(
        String,
        nullable=True,
        default="",
    )

    challan_id = Column(
        String,
        nullable=True,
        default="",
    )

    fine_amount = Column(
        Float,
        nullable=True,
        default=0.0,
    )

    violation_metadata = Column(
        Text,
        nullable=False,
        default="{}",
    )


class TrackedVehicleRecord(Base):
    __tablename__ = "tracked_vehicles"

    id = Column(
        Integer,
        primary_key=True,
        index=True,
    )

    video_name = Column(
        String,
        nullable=True,
        default="",
    )

    track_id = Column(
        Integer,
        nullable=False,
    )

    class_name = Column(
        String,
        nullable=False,
    )

    confidence = Column(
        Float,
        nullable=True,
        default=0.0,
    )

    speed = Column(
        Float,
        nullable=True,
    )

    direction = Column(
        String,
        nullable=True,
    )

    has_helmet = Column(
        Boolean,
        nullable=True,
    )

    plate_text = Column(
        String,
        nullable=True,
    )

    is_overweight = Column(
        Boolean,
        nullable=True,
        default=False,
    )

    estimated_weight = Column(
        Float,
        nullable=True,
    )

    littered = Column(
        Boolean,
        nullable=True,
        default=False,
    )

    wrong_way = Column(
        Boolean,
        nullable=True,
        default=False,
    )

    overspeed = Column(
        Boolean,
        nullable=True,
        default=False,
    )

    frame_number = Column(
        Integer,
        nullable=True,
        default=0,
    )

    timestamp = Column(
        String,
        nullable=True,
    )


class ChallanRecord(Base):
    __tablename__ = "challans"

    id = Column(
        Integer,
        primary_key=True,
        index=True,
    )

    challan_no = Column(
        String,
        unique=True,
        index=True,
        nullable=False,
    )

    video_name = Column(
        String,
        nullable=True,
        default="",
    )

    violation_type = Column(
        String,
        nullable=False,
    )

    track_id = Column(
        Integer,
        nullable=False,
    )

    vehicle_type = Column(
        String,
        nullable=False,
    )

    plate_number = Column(
        String,
        nullable=True,
        default="UNKNOWN",
    )

    fine_amount = Column(
        Float,
        nullable=False,
        default=1000.0,
    )

    violation_code = Column(
        String,
        nullable=False,
        default="TRAFFIC-RULE",
    )

    description = Column(
        String,
        nullable=True,
        default="",
    )

    status = Column(
        String,
        nullable=False,
        default="ISSUED",
    )

    frame_number = Column(
        Integer,
        nullable=False,
    )

    timestamp = Column(
        String,
        nullable=False,
    )
