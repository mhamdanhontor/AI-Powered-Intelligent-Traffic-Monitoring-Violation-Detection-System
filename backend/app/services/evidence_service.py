"""
Tamper-evident evidence packaging: plate crops, event snapshots, content hashes.
"""

from __future__ import annotations

import hashlib
import json
from datetime import datetime
from pathlib import Path
from typing import Optional
from uuid import uuid4

import cv2
import numpy as np

from app.database import SessionLocal
from app.models.security_models import EvidenceRecord
from app.security.config import EVIDENCE_FOLDER, CLIPS_FOLDER


class EvidenceService:
    def __init__(self):
        EVIDENCE_FOLDER.mkdir(parents=True, exist_ok=True)
        CLIPS_FOLDER.mkdir(parents=True, exist_ok=True)

    def create_package(
        self,
        frame: np.ndarray,
        violation_type: str,
        track_id: int,
        plate_number: str = "",
        frame_number: int = 0,
        video_name: str = "",
        challan_no: str = "",
        plate_crop=None,
        bbox=None,
        metadata: Optional[dict] = None,
    ) -> dict:
        evidence_id = f"EV-{uuid4().hex[:10].upper()}"
        stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        base = f"{evidence_id}_{violation_type}_{stamp}"

        snap_path = EVIDENCE_FOLDER / f"{base}_frame.jpg"
        annotated = frame.copy()
        if bbox:
            x1, y1, x2, y2 = map(int, bbox)
            cv2.rectangle(annotated, (x1, y1), (x2, y2), (0, 0, 255), 2)
            cv2.putText(
                annotated,
                f"{violation_type.upper()} | {plate_number or 'N/A'}",
                (x1, max(20, y1 - 8)),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.55,
                (0, 0, 255),
                2,
            )
        # Watermark
        cv2.putText(
            annotated,
            f"SAFE-TRAFFIC AI | {evidence_id} | {stamp}",
            (12, annotated.shape[0] - 16),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.5,
            (0, 242, 254),
            1,
        )
        cv2.imwrite(str(snap_path), annotated)

        crop_path = ""
        if plate_crop is not None:
            crop_file = EVIDENCE_FOLDER / f"{base}_plate.jpg"
            cv2.imwrite(str(crop_file), plate_crop)
            crop_path = str(crop_file)

        content_hash = self._hash_file(snap_path)
        meta = metadata or {}
        meta.update(
            {
                "evidence_id": evidence_id,
                "content_hash": content_hash,
                "algorithm": "SHA-256",
            }
        )

        record = {
            "evidence_id": evidence_id,
            "challan_no": challan_no,
            "violation_type": violation_type,
            "track_id": track_id,
            "plate_number": plate_number or "",
            "frame_number": frame_number,
            "video_name": video_name,
            "crop_path": crop_path,
            "clip_path": str(snap_path),
            "content_hash": content_hash,
            "metadata_json": json.dumps(meta),
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        }
        self._persist(record)
        return record

    def _hash_file(self, path: Path) -> str:
        h = hashlib.sha256()
        with open(path, "rb") as f:
            for chunk in iter(lambda: f.read(8192), b""):
                h.update(chunk)
        return h.hexdigest()

    def _persist(self, record: dict) -> None:
        db = SessionLocal()
        try:
            db.add(EvidenceRecord(**record))
            db.commit()
        except Exception as exc:
            db.rollback()
            print(f"Evidence persist failed: {exc}")
        finally:
            db.close()

    def list_evidence(self, limit: int = 100) -> list:
        db = SessionLocal()
        try:
            rows = (
                db.query(EvidenceRecord)
                .order_by(EvidenceRecord.id.desc())
                .limit(limit)
                .all()
            )
            return [
                {
                    "evidence_id": r.evidence_id,
                    "challan_no": r.challan_no,
                    "violation_type": r.violation_type,
                    "track_id": r.track_id,
                    "plate_number": r.plate_number,
                    "frame_number": r.frame_number,
                    "video_name": r.video_name,
                    "crop_path": r.crop_path,
                    "clip_path": r.clip_path,
                    "content_hash": r.content_hash,
                    "metadata": json.loads(r.metadata_json or "{}"),
                    "timestamp": r.timestamp,
                }
                for r in rows
            ]
        finally:
            db.close()


evidence_service = EvidenceService()
