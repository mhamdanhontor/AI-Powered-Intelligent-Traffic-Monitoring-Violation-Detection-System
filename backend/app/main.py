from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.routes import router
from app.api.dashboard import router as dashboard_router
from app.api.live_stream import router as live_router

app = FastAPI(
    title="AI Traffic Analysis System",
    version="2.0.0",
    description="Intelligent Traffic Monitoring, Violation Detection & E-Challan System"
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
