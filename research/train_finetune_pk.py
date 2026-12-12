"""
Fine-tune helmet and plate YOLO weights on Pakistani synthetic datasets.
Saves:
  backend/weights/helmet_pk.pt
  backend/weights/license_plate_pk.pt

Usage (from repo root, venv active):
  python research/train_finetune_pk.py --epochs 8 --imgsz 416 --batch 8
"""

from __future__ import annotations

import argparse
import json
import shutil
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HELMET_YAML = ROOT / "research" / "datasets" / "helmet_pk" / "data.yaml"
PLATE_YAML = ROOT / "research" / "datasets" / "plate_pk" / "data.yaml"
WEIGHTS = ROOT / "backend" / "weights"
RUNS = ROOT / "research" / "runs"
REPORT = ROOT / "research" / "FINETUNE_REPORT.json"


def _base_model(preferred: Path, fallback_name: str) -> str:
    if preferred.exists():
        return str(preferred)
    # fall back to nano YOLO if specialized weight missing
    nano = WEIGHTS / "yolo11n.pt"
    if nano.exists():
        return str(nano)
    return fallback_name


def train_one(
    name: str,
    data_yaml: Path,
    base_weights: str,
    epochs: int,
    imgsz: int,
    batch: int,
    device: str,
) -> dict:
    from ultralytics import YOLO

    if not data_yaml.exists():
        raise FileNotFoundError(f"Missing dataset yaml: {data_yaml}")

    model = YOLO(base_weights)
    start = time.perf_counter()
    results = model.train(
        data=str(data_yaml),
        epochs=epochs,
        imgsz=imgsz,
        batch=batch,
        device=device,
        project=str(RUNS),
        name=name,
        exist_ok=True,
        patience=max(3, epochs // 2),
        verbose=True,
        workers=0,  # Windows-safe
    )
    elapsed = time.perf_counter() - start

    best = RUNS / name / "weights" / "best.pt"
    last = RUNS / name / "weights" / "last.pt"
    src = best if best.exists() else last
    if not src.exists():
        raise RuntimeError(f"No trained weights found for {name}")

    return {
        "name": name,
        "base_weights": base_weights,
        "data": str(data_yaml),
        "epochs": epochs,
        "imgsz": imgsz,
        "batch": batch,
        "device": device,
        "elapsed_seconds": round(elapsed, 2),
        "best_weights": str(src),
        "metrics": getattr(results, "results_dict", {}) or {},
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--epochs", type=int, default=8)
    parser.add_argument("--imgsz", type=int, default=416)
    parser.add_argument("--batch", type=int, default=8)
    parser.add_argument("--device", type=str, default="")
    parser.add_argument("--skip-helmet", action="store_true")
    parser.add_argument("--skip-plate", action="store_true")
    args = parser.parse_args()

    # Auto device
    device = args.device
    if not device:
        try:
            import torch

            device = "0" if torch.cuda.is_available() else "cpu"
        except Exception:
            device = "cpu"

    WEIGHTS.mkdir(parents=True, exist_ok=True)
    RUNS.mkdir(parents=True, exist_ok=True)

    report = {
        "started_at": time.strftime("%Y-%m-%d %H:%M:%S"),
        "device": device,
        "jobs": [],
    }

    if not args.skip_helmet:
        helmet_base = _base_model(WEIGHTS / "helmet.pt", "yolo11n.pt")
        job = train_one(
            name="helmet_pk",
            data_yaml=HELMET_YAML,
            base_weights=helmet_base,
            epochs=args.epochs,
            imgsz=args.imgsz,
            batch=args.batch,
            device=device,
        )
        dest = WEIGHTS / "helmet_pk.pt"
        shutil.copy2(job["best_weights"], dest)
        job["deployed_to"] = str(dest)
        report["jobs"].append(job)
        print(f"Helmet fine-tune saved -> {dest}")

    if not args.skip_plate:
        plate_base = _base_model(WEIGHTS / "license_plate.pt", "yolo11n.pt")
        job = train_one(
            name="plate_pk",
            data_yaml=PLATE_YAML,
            base_weights=plate_base,
            epochs=args.epochs,
            imgsz=args.imgsz,
            batch=args.batch,
            device=device,
        )
        dest = WEIGHTS / "license_plate_pk.pt"
        shutil.copy2(job["best_weights"], dest)
        job["deployed_to"] = str(dest)
        report["jobs"].append(job)
        print(f"Plate fine-tune saved -> {dest}")

    report["finished_at"] = time.strftime("%Y-%m-%d %H:%M:%S")
    REPORT.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(f"Report: {REPORT}")


if __name__ == "__main__":
    main()
