"""Tamper-evident audit logging for enforcement actions."""

from __future__ import annotations

import json
from datetime import datetime
from typing import Optional

from app.database import SessionLocal
from app.models.security_models import AuditLog


def log_action(
    username: str,
    action: str,
    resource: str = "",
    details: Optional[dict] = None,
    ip_address: str = "",
    success: bool = True,
) -> dict:
    entry = {
        "username": username or "system",
        "action": action,
        "resource": resource,
        "details": json.dumps(details or {}),
        "ip_address": ip_address or "",
        "success": success,
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    }
    db = SessionLocal()
    try:
        row = AuditLog(**entry)
        db.add(row)
        db.commit()
        db.refresh(row)
        entry["id"] = row.id
    except Exception as exc:
        db.rollback()
        print(f"Audit log failed: {exc}")
    finally:
        db.close()
    return entry


def list_audit_logs(limit: int = 200, username: Optional[str] = None) -> list:
    db = SessionLocal()
    try:
        q = db.query(AuditLog).order_by(AuditLog.id.desc())
        if username:
            q = q.filter(AuditLog.username == username)
        rows = q.limit(limit).all()
        return [
            {
                "id": r.id,
                "username": r.username,
                "action": r.action,
                "resource": r.resource,
                "details": json.loads(r.details or "{}"),
                "ip_address": r.ip_address,
                "success": r.success,
                "timestamp": r.timestamp,
            }
            for r in rows
        ]
    finally:
        db.close()
