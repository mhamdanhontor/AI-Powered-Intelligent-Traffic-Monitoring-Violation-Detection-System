import os
from pathlib import Path

# Secret key — override via env in production
SECRET_KEY = os.getenv(
    "TRAFFIC_AI_SECRET",
    "safe-traffic-ai-fyp-2026-change-me-in-production-9f3a2b",
)
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("TOKEN_EXPIRE_MINUTES", "480"))

# Default bootstrap admin (created on first init if missing)
DEFAULT_ADMIN_USER = os.getenv("ADMIN_USER", "admin")
DEFAULT_ADMIN_PASS = os.getenv("ADMIN_PASS", "Admin@Traffic2026")
DEFAULT_OFFICER_USER = os.getenv("OFFICER_USER", "officer")
DEFAULT_OFFICER_PASS = os.getenv("OFFICER_PASS", "Officer@Traffic2026")

ROLES = ("admin", "officer", "viewer", "auditor")

BASE_DIR = Path(__file__).resolve().parents[2]
EVIDENCE_FOLDER = BASE_DIR / "output" / "evidence"
CLIPS_FOLDER = EVIDENCE_FOLDER / "clips"
PDF_FOLDER = BASE_DIR / "output" / "challans"
CALIBRATION_FILE = BASE_DIR / "calibration.json"

for folder in (EVIDENCE_FOLDER, CLIPS_FOLDER, PDF_FOLDER):
    folder.mkdir(parents=True, exist_ok=True)
