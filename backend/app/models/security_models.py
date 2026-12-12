from sqlalchemy import Column, Integer, String, Text, Boolean, Float
from app.database import Base


class UserAccount(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True, nullable=False)
    full_name = Column(String, nullable=True, default="")
    email = Column(String, nullable=True, default="")
    hashed_password = Column(String, nullable=False)
    role = Column(String, nullable=False, default="viewer")
    is_active = Column(Boolean, nullable=False, default=True)
    created_at = Column(String, nullable=True, default="")
    last_login = Column(String, nullable=True, default="")


class AuditLog(Base):
    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, nullable=False, index=True)
    action = Column(String, nullable=False)
    resource = Column(String, nullable=True, default="")
    details = Column(Text, nullable=True, default="{}")
    ip_address = Column(String, nullable=True, default="")
    success = Column(Boolean, nullable=False, default=True)
    timestamp = Column(String, nullable=False)


class CameraFeed(Base):
    __tablename__ = "camera_feeds"

    id = Column(Integer, primary_key=True, index=True)
    camera_id = Column(String, unique=True, index=True, nullable=False)
    name = Column(String, nullable=False)
    source_url = Column(String, nullable=False)
    location = Column(String, nullable=True, default="")
    lat = Column(Float, nullable=True)
    lon = Column(Float, nullable=True)
    is_active = Column(Boolean, nullable=False, default=True)
    notes = Column(Text, nullable=True, default="")


class EvidenceRecord(Base):
    __tablename__ = "evidence_packages"

    id = Column(Integer, primary_key=True, index=True)
    evidence_id = Column(String, unique=True, index=True, nullable=False)
    challan_no = Column(String, nullable=True, default="")
    violation_type = Column(String, nullable=False)
    track_id = Column(Integer, nullable=True)
    plate_number = Column(String, nullable=True, default="")
    frame_number = Column(Integer, nullable=True, default=0)
    video_name = Column(String, nullable=True, default="")
    crop_path = Column(String, nullable=True, default="")
    clip_path = Column(String, nullable=True, default="")
    content_hash = Column(String, nullable=False, default="")
    metadata_json = Column(Text, nullable=True, default="{}")
    timestamp = Column(String, nullable=False)


class EvaluationMetric(Base):
    __tablename__ = "evaluation_metrics"

    id = Column(Integer, primary_key=True, index=True)
    suite_name = Column(String, nullable=False)
    module = Column(String, nullable=False)
    metric_name = Column(String, nullable=False)
    metric_value = Column(Float, nullable=False)
    sample_count = Column(Integer, nullable=True, default=0)
    notes = Column(Text, nullable=True, default="")
    timestamp = Column(String, nullable=False)


class CongestionSnapshot(Base):
    __tablename__ = "congestion_snapshots"

    id = Column(Integer, primary_key=True, index=True)
    camera_id = Column(String, nullable=True, default="default")
    vehicle_count = Column(Integer, nullable=False, default=0)
    congestion_score = Column(Float, nullable=False, default=0.0)
    risk_level = Column(String, nullable=True, default="LOW")
    timestamp = Column(String, nullable=False)
