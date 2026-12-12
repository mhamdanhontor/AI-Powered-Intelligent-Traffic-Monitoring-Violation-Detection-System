from pathlib import Path

from ultralytics import YOLO

BASE_DIR = Path(__file__).resolve().parents[2]
WEIGHTS_DIR = BASE_DIR / "weights"


def _pick_weight(*candidates: str) -> Path:
    """Prefer Pakistan fine-tuned weights when available."""
    for name in candidates:
        path = WEIGHTS_DIR / name
        if path.exists():
            return path
    # last resort: first candidate path even if missing (Ultralytics may download)
    return WEIGHTS_DIR / candidates[-1]


# --------------------------------------------------------
# Vehicle Detection
# --------------------------------------------------------

vehicle_model = YOLO(str(WEIGHTS_DIR / "yolo11n.pt"))

# --------------------------------------------------------
# Helmet Detection (prefers PK fine-tune)
# --------------------------------------------------------

helmet_weight = _pick_weight("helmet_pk.pt", "helmet.pt")
helmet_model = YOLO(str(helmet_weight))
print(f"[weights] helmet <- {helmet_weight.name}")

# --------------------------------------------------------
# Number Plate Detection (prefers PK fine-tune)
# --------------------------------------------------------

plate_weight = _pick_weight("license_plate_pk.pt", "license_plate.pt")
plate_model = YOLO(str(plate_weight))
print(f"[weights] plate  <- {plate_weight.name}")
