from pathlib import Path

from fastapi import APIRouter, UploadFile, File, HTTPException
from fastapi.responses import FileResponse

from app.services.upload_service import save_uploaded_video
from app.services.detection_service import detect_vehicles
from app.config import OUTPUT_FOLDER


router = APIRouter()


@router.get("/")
async def home():

    return {
        "project": "AI Traffic Analysis System",
        "version": "1.0.0",
        "status": "Running"
    }


@router.get("/health")
async def health():

    return {
        "status": "healthy"
    }


# =========================================================
# Upload + Process Video
# =========================================================

@router.post("/upload")
async def upload_video(
    file: UploadFile = File(...)
):

    uploaded = save_uploaded_video(file)

    result = detect_vehicles(
        uploaded["path"]
    )

    return {

        "message":
            "Video Processed Successfully",

        "uploaded_video":
            uploaded,

        "statistics":
            result["statistics"],

        "vehicles_crossed":
            result["vehicles_crossed"],

        "speed_estimation":
            result["speed_estimation"],

        "violations":
            result["violations"],

        "output_video":
            result["output_video"],

    }


# =========================================================
# Serve Processed Video
# =========================================================

@router.get("/output/{filename}")
async def get_output_video(
    filename: str
):

    safe_filename = Path(
        filename
    ).name

    file_path = (
        OUTPUT_FOLDER /
        safe_filename
    )

    if not file_path.exists():

        raise HTTPException(
            status_code=404,
            detail="Processed video not found."
        )

    return FileResponse(
        path=str(file_path),
        media_type="video/mp4",
        filename=safe_filename
    )


# =========================================================
# Download SQLite Database
# =========================================================

@router.get("/database/download")
async def download_database():

    database_path = (
        Path(__file__)
        .resolve()
        .parents[2]
        / "traffic_analysis.db"
    )

    if not database_path.exists():

        raise HTTPException(
            status_code=404,
            detail="SQLite database not found."
        )

    return FileResponse(
        path=str(database_path),
        media_type="application/x-sqlite3",
        filename="traffic_analysis.db"
    )