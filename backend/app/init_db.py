from datetime import datetime

from app.database import Base, engine, SessionLocal
import app.models.violation_model  # noqa: F401
import app.models.security_models  # noqa: F401

from app.models.security_models import UserAccount
from app.security.auth import hash_password
from app.security.config import (
    DEFAULT_ADMIN_USER,
    DEFAULT_ADMIN_PASS,
    DEFAULT_OFFICER_USER,
    DEFAULT_OFFICER_PASS,
)


def bootstrap_users():
    db = SessionLocal()
    try:
        defaults = [
            {
                "username": DEFAULT_ADMIN_USER,
                "password": DEFAULT_ADMIN_PASS,
                "full_name": "System Administrator",
                "email": "admin@safetraffic.ai",
                "role": "admin",
            },
            {
                "username": DEFAULT_OFFICER_USER,
                "password": DEFAULT_OFFICER_PASS,
                "full_name": "Traffic Enforcement Officer",
                "email": "officer@safetraffic.ai",
                "role": "officer",
            },
            {
                "username": "viewer",
                "password": "Viewer@Traffic2026",
                "full_name": "Read-Only Analyst",
                "email": "viewer@safetraffic.ai",
                "role": "viewer",
            },
            {
                "username": "auditor",
                "password": "Auditor@Traffic2026",
                "full_name": "Compliance Auditor",
                "email": "auditor@safetraffic.ai",
                "role": "auditor",
            },
        ]
        for item in defaults:
            exists = (
                db.query(UserAccount)
                .filter(UserAccount.username == item["username"])
                .first()
            )
            if exists:
                continue
            db.add(
                UserAccount(
                    username=item["username"],
                    full_name=item["full_name"],
                    email=item["email"],
                    hashed_password=hash_password(item["password"]),
                    role=item["role"],
                    is_active=True,
                    created_at=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                )
            )
        db.commit()
        print("Default users ready (admin / officer / viewer / auditor)")
    except Exception as exc:
        db.rollback()
        print(f"User bootstrap warning: {exc}")
    finally:
        db.close()


Base.metadata.create_all(bind=engine)
bootstrap_users()
print("Database Created Successfully")
