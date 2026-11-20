from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from typing import Optional
from app.services.live_stream_service import live_manager


router = APIRouter(
    prefix="/api/live",
    tags=["Live Stream"],
)


class StreamConfigRequest(BaseModel):
    source: Optional[str] = "0"  # IP camera URL (e.g. http://192.168.x.x:8080/video) or "0" for webcam


@router.post("/start")
def start_live_stream(req: StreamConfigRequest):
    source = req.source or "0"
    success = live_manager.start_stream(source)
    if not success:
        raise HTTPException(
            status_code=400,
            detail=f"Unable to connect to live stream source: {source}. Ensure your mobile app is streaming or webcam is connected.",
        )
    return {
        "status": "connected",
        "message": "Live monitoring active",
        "source": source,
    }


@router.post("/stop")
def stop_live_stream():
    live_manager.stop_stream()
    return {
        "status": "stopped",
        "message": "Live monitoring terminated",
    }


@router.get("/status")
def get_live_status():
    challans = live_manager.challan_service.get_all_challans()
    return {
        "is_running": live_manager.is_running,
        "source": live_manager.source_url,
        "active_vehicles": live_manager.active_vehicles_count,
        "total_violations": live_manager.total_violations_count,
        "recent_violations": live_manager.violation_manager.get_all()[-8:],
        "recent_challans": challans[:8] if challans else [],
    }


@router.get("/stream")
def get_live_video_stream():
    if not live_manager.is_running:
        raise HTTPException(
            status_code=400,
            detail="Live stream is not currently running. Please start the stream first.",
        )

    return StreamingResponse(
        live_manager.generate_mjpeg(),
        media_type="multipart/x-mixed-replace; boundary=frame",
    )
