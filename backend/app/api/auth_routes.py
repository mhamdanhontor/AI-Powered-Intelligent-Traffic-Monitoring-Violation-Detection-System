from datetime import datetime
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Request, status
from pydantic import BaseModel, Field

from app.database import SessionLocal
from app.models.security_models import UserAccount
from app.security.auth import (
    hash_password,
    verify_password,
    create_access_token,
    get_current_user,
    require_roles,
    TokenUser,
)
from app.security.audit import log_action, list_audit_logs
from app.security.config import ROLES


router = APIRouter(prefix="/api/auth", tags=["Authentication"])


class LoginRequest(BaseModel):
    username: str
    password: str


class RegisterRequest(BaseModel):
    username: str = Field(min_length=3, max_length=64)
    password: str = Field(min_length=6, max_length=128)
    full_name: str = ""
    email: str = ""
    role: str = "viewer"


class ChallanDecisionRequest(BaseModel):
    decision: str  # approve | reject
    notes: str = ""


@router.post("/login")
def login(payload: LoginRequest, request: Request):
    db = SessionLocal()
    try:
        user = db.query(UserAccount).filter(UserAccount.username == payload.username).first()
        if not user or not user.is_active or not verify_password(payload.password, user.hashed_password):
            log_action(
                payload.username,
                "login_failed",
                resource="auth",
                ip_address=request.client.host if request.client else "",
                success=False,
            )
            raise HTTPException(status_code=401, detail="Invalid username or password")

        user.last_login = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        db.commit()
        token = create_access_token(user.username, user.role, user.full_name or "")
        log_action(
            user.username,
            "login_success",
            resource="auth",
            ip_address=request.client.host if request.client else "",
        )
        return {
            "access_token": token,
            "token_type": "bearer",
            "user": {
                "username": user.username,
                "full_name": user.full_name,
                "email": user.email,
                "role": user.role,
            },
        }
    finally:
        db.close()


@router.get("/me")
def me(user: TokenUser = Depends(get_current_user)):
    return {
        "username": user.username,
        "full_name": user.full_name,
        "role": user.role,
    }


@router.post("/register")
def register(
    payload: RegisterRequest,
    request: Request,
    admin: TokenUser = Depends(require_roles("admin")),
):
    if payload.role not in ROLES:
        raise HTTPException(status_code=400, detail=f"Role must be one of {ROLES}")

    db = SessionLocal()
    try:
        exists = db.query(UserAccount).filter(UserAccount.username == payload.username).first()
        if exists:
            raise HTTPException(status_code=400, detail="Username already exists")

        user = UserAccount(
            username=payload.username,
            full_name=payload.full_name,
            email=payload.email,
            hashed_password=hash_password(payload.password),
            role=payload.role,
            is_active=True,
            created_at=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        )
        db.add(user)
        db.commit()
        log_action(
            admin.username,
            "user_created",
            resource=payload.username,
            details={"role": payload.role},
            ip_address=request.client.host if request.client else "",
        )
        return {"message": "User created", "username": payload.username, "role": payload.role}
    finally:
        db.close()


@router.get("/users")
def list_users(admin: TokenUser = Depends(require_roles("admin", "auditor"))):
    db = SessionLocal()
    try:
        users = db.query(UserAccount).order_by(UserAccount.id.asc()).all()
        return [
            {
                "id": u.id,
                "username": u.username,
                "full_name": u.full_name,
                "email": u.email,
                "role": u.role,
                "is_active": u.is_active,
                "created_at": u.created_at,
                "last_login": u.last_login,
            }
            for u in users
        ]
    finally:
        db.close()


@router.get("/audit")
def audit_logs(
    limit: int = 200,
    username: Optional[str] = None,
    user: TokenUser = Depends(require_roles("admin", "auditor", "officer")),
):
    return list_audit_logs(limit=limit, username=username)


@router.post("/challans/{challan_no}/review")
def review_challan(
    challan_no: str,
    payload: ChallanDecisionRequest,
    request: Request,
    user: TokenUser = Depends(require_roles("admin", "officer")),
):
    from app.models.violation_model import ChallanRecord

    decision = payload.decision.lower().strip()
    if decision not in ("approve", "reject"):
        raise HTTPException(status_code=400, detail="decision must be approve or reject")

    db = SessionLocal()
    try:
        row = db.query(ChallanRecord).filter(ChallanRecord.challan_no == challan_no).first()
        if not row:
            raise HTTPException(status_code=404, detail="Challan not found")
        row.status = "APPROVED" if decision == "approve" else "REJECTED"
        db.commit()
        log_action(
            user.username,
            f"challan_{decision}",
            resource=challan_no,
            details={"notes": payload.notes, "status": row.status},
            ip_address=request.client.host if request.client else "",
        )
        return {
            "challan_no": challan_no,
            "status": row.status,
            "reviewed_by": user.username,
        }
    finally:
        db.close()
