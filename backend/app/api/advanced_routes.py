"""
Advanced FYP modules API:
calibration, evaluation, congestion, multi-camera, evidence, ONNX, PDF verify.
"""

from pathlib import Path
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse, HTMLResponse
from pydantic import BaseModel, Field

from app.security.auth import get_current_user, require_roles, TokenUser, get_optional_user
from app.security.audit import log_action
from app.services.homography_calibrator import homography_calibrator
from app.services.evaluation_service import evaluation_service
from app.services.congestion_forecaster import congestion_forecaster
from app.services.multi_camera_manager import multi_camera_manager
from app.services.evidence_service import evidence_service
from app.services.onnx_export import onnx_export_service
from app.services.pdf_challan_service import pdf_challan_service
from app.services.plate_validator import validate_pk_plate
from app.services.challan_service import ChallanService
from app.security.config import PDF_FOLDER, EVIDENCE_FOLDER


router = APIRouter(prefix="/api", tags=["Advanced FYP Modules"])


class CalibrationRequest(BaseModel):
    image_points: List[List[float]] = Field(..., min_length=4, max_length=4)
    world_points: List[List[float]] = Field(..., min_length=4, max_length=4)


class DetectionEvalRequest(BaseModel):
    y_true: List[str]
    y_pred: List[str]
    module: str = "violations"
    suite_name: str = "custom_suite"


class OcrEvalRequest(BaseModel):
    references: List[str]
    hypotheses: List[str]
    suite_name: str = "custom_suite"


class SpeedEvalRequest(BaseModel):
    gt_speeds: List[float]
    pred_speeds: List[float]
    suite_name: str = "custom_suite"


class CameraRegisterRequest(BaseModel):
    camera_id: str
    name: str
    source: str
    location: str = ""


class PlateValidateRequest(BaseModel):
    plate: str


# ---------------- Calibration ----------------

@router.get("/calibration")
def get_calibration(user: TokenUser = Depends(get_current_user)):
    return homography_calibrator.to_dict()


@router.post("/calibration")
def set_calibration(
    payload: CalibrationRequest,
    user: TokenUser = Depends(require_roles("admin", "officer")),
):
    try:
        result = homography_calibrator.set_points(
            [tuple(p) for p in payload.image_points],
            [tuple(p) for p in payload.world_points],
        )
        log_action(user.username, "calibration_updated", resource="homography", details=result)
        return result
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


# ---------------- Evaluation ----------------

@router.get("/evaluation/demo")
def evaluation_demo(user: TokenUser = Depends(get_current_user)):
    return evaluation_service.demo_benchmark()


@router.get("/evaluation/labeled-clips")
def evaluation_labeled_clips(
    refresh: bool = False,
    user: TokenUser = Depends(require_roles("admin", "officer", "auditor")),
):
    """
    Formal metrics against research/datasets/eval_clips ground truth.
    Set refresh=true to re-run the evaluator (slower; runs detection on clips).
    """
    from pathlib import Path
    import json
    import subprocess
    import sys

    root = Path(__file__).resolve().parents[3]
    report_path = root / "research" / "EVALUATION_LABELED_REPORT.json"
    script = root / "research" / "evaluate_labeled_clips.py"
    gt = root / "research" / "datasets" / "eval_clips" / "ground_truth.json"

    if refresh or not report_path.exists():
        if not gt.exists():
            gen = root / "research" / "datasets" / "generate_pk_datasets.py"
            subprocess.check_call([sys.executable, str(gen)], cwd=str(root))
        subprocess.check_call([sys.executable, str(script)], cwd=str(root))

    if not report_path.exists():
        raise HTTPException(status_code=500, detail="Labeled evaluation report missing")
    return json.loads(report_path.read_text(encoding="utf-8"))


@router.get("/evaluation/metrics")
def evaluation_metrics(user: TokenUser = Depends(get_current_user)):
    return evaluation_service.list_metrics()


@router.post("/evaluation/detections")
def evaluation_detections(
    payload: DetectionEvalRequest,
    user: TokenUser = Depends(require_roles("admin", "officer", "auditor")),
):
    return evaluation_service.evaluate_detections(
        payload.y_true, payload.y_pred, payload.module, payload.suite_name
    )


@router.post("/evaluation/ocr")
def evaluation_ocr(
    payload: OcrEvalRequest,
    user: TokenUser = Depends(require_roles("admin", "officer", "auditor")),
):
    return evaluation_service.evaluate_ocr(
        payload.references, payload.hypotheses, payload.suite_name
    )


@router.post("/evaluation/speed")
def evaluation_speed(
    payload: SpeedEvalRequest,
    user: TokenUser = Depends(require_roles("admin", "officer", "auditor")),
):
    return evaluation_service.evaluate_speed(
        payload.gt_speeds, payload.pred_speeds, payload.suite_name
    )


# ---------------- Congestion ----------------

@router.get("/congestion/forecast")
def congestion_forecast(horizon: int = 6, user: TokenUser = Depends(get_current_user)):
    congestion_forecaster.load_from_db()
    return congestion_forecaster.forecast(horizon=horizon)


@router.post("/congestion/record")
def congestion_record(
    vehicle_count: int,
    camera_id: str = "default",
    user: TokenUser = Depends(require_roles("admin", "officer")),
):
    return congestion_forecaster.record(vehicle_count=vehicle_count, camera_id=camera_id)


# ---------------- Multi-camera ----------------

@router.get("/cameras")
def list_cameras(user: TokenUser = Depends(get_current_user)):
    return multi_camera_manager.status()


@router.post("/cameras/register")
def register_camera(
    payload: CameraRegisterRequest,
    user: TokenUser = Depends(require_roles("admin", "officer")),
):
    result = multi_camera_manager.register(
        payload.camera_id, payload.name, payload.source, payload.location
    )
    if not result.get("success"):
        raise HTTPException(status_code=400, detail=result.get("error", "Camera start failed"))
    log_action(user.username, "camera_registered", resource=payload.camera_id, details=result)
    return result


@router.post("/cameras/{camera_id}/stop")
def stop_camera(
    camera_id: str,
    user: TokenUser = Depends(require_roles("admin", "officer")),
):
    result = multi_camera_manager.stop(camera_id)
    log_action(user.username, "camera_stopped", resource=camera_id)
    return result


@router.get("/cameras/{camera_id}/stream")
def camera_stream(camera_id: str):
    from fastapi.responses import StreamingResponse

    worker = multi_camera_manager.get_worker(camera_id)
    if not worker or not worker.is_running:
        raise HTTPException(status_code=404, detail="Camera not running")
    return StreamingResponse(
        worker.mjpeg_generator(),
        media_type="multipart/x-mixed-replace; boundary=frame",
    )


# ---------------- Evidence ----------------

@router.get("/evidence")
def list_evidence(user: TokenUser = Depends(get_current_user)):
    return evidence_service.list_evidence()


@router.get("/evidence/file/{filename}")
def get_evidence_file(filename: str, user: TokenUser = Depends(get_current_user)):
    safe = Path(filename).name
    path = EVIDENCE_FOLDER / safe
    if not path.exists():
        raise HTTPException(status_code=404, detail="Evidence file not found")
    return FileResponse(path)


# ---------------- ONNX / Edge ----------------

@router.post("/edge/export-onnx")
def export_onnx(
    model_name: str = "yolo11n.pt",
    user: TokenUser = Depends(require_roles("admin")),
):
    result = onnx_export_service.export_model(model_name)
    log_action(user.username, "onnx_export", resource=model_name, details=result)
    return result


@router.get("/edge/benchmark")
def edge_benchmark(
    model_name: str = "yolo11n.pt",
    iterations: int = 15,
    user: TokenUser = Depends(require_roles("admin", "officer", "auditor")),
):
    return onnx_export_service.benchmark(model_name=model_name, iterations=iterations)


# ---------------- Plate validation ----------------

@router.post("/plates/validate")
def plates_validate(payload: PlateValidateRequest, user: TokenUser = Depends(get_current_user)):
    ok, formatted, meta = validate_pk_plate(payload.plate)
    return {"valid": ok, "normalized": formatted, "meta": meta}


# ---------------- PDF challan + public verify ----------------

@router.get("/challans/{challan_no}/pdf")
def download_challan_pdf(challan_no: str, user: Optional[TokenUser] = Depends(get_optional_user)):
    service = ChallanService()
    challan = service.get_challan(challan_no)
    if not challan:
        raise HTTPException(status_code=404, detail="Challan not found")

    generated = pdf_challan_service.generate(challan)
    pdf_path = Path(generated.get("pdf_path") or "")
    html_path = Path(generated.get("html_path") or "")

    if pdf_path.exists():
        return FileResponse(pdf_path, media_type="application/pdf", filename=pdf_path.name)
    if html_path.exists():
        return FileResponse(html_path, media_type="text/html", filename=html_path.name)
    raise HTTPException(status_code=500, detail="Unable to generate challan document")


@router.get("/challans/verify/{challan_no}", response_class=HTMLResponse)
def verify_challan_public(challan_no: str):
    service = ChallanService()
    challan = service.get_challan(challan_no)
    if not challan:
        return HTMLResponse(
            f"<h2>Challan {challan_no} not found</h2><p>Invalid or expired citation reference.</p>",
            status_code=404,
        )
    generated = pdf_challan_service.generate(challan)
    html_path = Path(generated.get("html_path") or "")
    if html_path.exists():
        return HTMLResponse(html_path.read_text(encoding="utf-8"))
    return HTMLResponse(f"<h2>Verified</h2><pre>{challan}</pre>")
