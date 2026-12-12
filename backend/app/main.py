from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import router
from app.api.dashboard import router as dashboard_router
from app.api.live_stream import router as live_router
from app.api.auth_routes import router as auth_router
from app.api.advanced_routes import router as advanced_router

# Ensure DB tables + default users exist on startup
try:
    from app.init_db import bootstrap_users
    from app.database import Base, engine
    import app.models.violation_model  # noqa: F401
    import app.models.security_models  # noqa: F401

    Base.metadata.create_all(bind=engine)
    bootstrap_users()
except Exception as exc:
    print(f"Startup DB init warning: {exc}")


app = FastAPI(
    title="AI Traffic Analysis System",
    version="3.0.0",
    description=(
        "SAFE-TRAFFIC AI — Intelligent Traffic Monitoring, Multi-Violation Detection, "
        "E-Challan, Homography Speed Calibration, Evidence Packaging, Multi-Camera "
        "Command Center, Congestion Forecasting, Evaluation Suite & RBAC Security"
    ),
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router)
app.include_router(dashboard_router)
app.include_router(live_router)
app.include_router(auth_router)
app.include_router(advanced_router)


@app.get("/")
def root():
    return {
        "system": "SAFE-TRAFFIC AI",
        "version": "3.0.0",
        "docs": "/docs",
        "modules": [
            "vehicle_detection",
            "tracking",
            "speed_homography",
            "wrong_way",
            "helmet",
            "alpr",
            "overweight",
            "pothole",
            "litter",
            "red_light",
            "triple_riding",
            "near_miss",
            "e_challan_pdf",
            "evidence",
            "live_stream",
            "multi_camera",
            "congestion_forecast",
            "evaluation",
            "onnx_edge",
            "rbac_security",
            "audit_log",
        ],
    }
