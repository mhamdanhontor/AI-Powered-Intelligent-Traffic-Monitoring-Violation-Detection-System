from pathlib import Path
from fastapi import APIRouter, UploadFile, File, HTTPException
from fastapi.responses import FileResponse

from app.services.upload_service import save_uploaded_video
from app.services.detection_service import detect_vehicles
from app.config import OUTPUT_FOLDER, UPLOAD_FOLDER, CROPS_FOLDER, BASE_DIR


router = APIRouter(
    prefix="/api",
    tags=["Main API"]
)


# =========================================================
# Upload + Process Video
# =========================================================

@router.post("/upload")
async def upload_video(
    file: UploadFile = File(...)
):
    uploaded = save_uploaded_video(file)
    result = detect_vehicles(uploaded["path"])

    output_filename = result.get("output_filename") or Path(result["output_video"]).name

    return {
        "message": "Video Processed Successfully",
        "uploaded_video": uploaded,
        "statistics": result["statistics"],
        "vehicles_crossed": result["vehicles_crossed"],
        "speed_estimation": result["speed_estimation"],
        "violations": result["violations"],
        "challans": result.get("challans", []),
        "potholes": result.get("potholes", []),
        "output_video": result["output_video"],
        "output_filename": output_filename,
        "video_url": f"/api/output/{output_filename}",
    }


# =========================================================
# Serve Processed Video
# =========================================================

@router.get("/output/{filename}")
async def get_output_video(
    filename: str
):
    safe_filename = Path(filename).name
    file_path = OUTPUT_FOLDER / safe_filename
    if not file_path.exists():
        file_path = UPLOAD_FOLDER / safe_filename

    if not file_path.exists():
        raise HTTPException(
            status_code=404,
            detail="Processed or sample video not found."
        )

    return FileResponse(
        path=str(file_path),
        media_type="video/mp4",
        filename=safe_filename
    )


# =========================================================
# Serve Plate Evidence Crops
# =========================================================

@router.get("/output/crops/{filename}")
async def get_plate_crop(filename: str):
    safe_filename = Path(filename).name
    file_path = CROPS_FOLDER / safe_filename

    if not file_path.exists():
        raise HTTPException(
            status_code=404,
            detail="Plate evidence crop not found."
        )

    return FileResponse(
        path=str(file_path),
        media_type="image/jpeg",
        filename=safe_filename
    )


# =========================================================
# Download SQLite Database
# =========================================================

@router.get("/database/download")
async def download_database():
    database_path = BASE_DIR / "traffic_analysis.db"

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
