"""
Edge optimization hooks: export YOLO weights to ONNX and benchmark CPU inference.
"""

from __future__ import annotations

import time
from pathlib import Path
from typing import Optional

import numpy as np

from app.config import WEIGHTS_FOLDER


class OnnxExportService:
    def __init__(self):
        self.export_dir = WEIGHTS_FOLDER / "onnx"
        self.export_dir.mkdir(parents=True, exist_ok=True)

    def export_model(self, model_name: str = "yolo11n.pt") -> dict:
        src = WEIGHTS_FOLDER / model_name
        if not src.exists():
            return {"success": False, "error": f"Model not found: {src}"}

        try:
            from ultralytics import YOLO

            model = YOLO(str(src))
            exported = model.export(format="onnx", imgsz=640, simplify=True)
            exported_path = Path(str(exported))
            dest = self.export_dir / exported_path.name
            if exported_path.exists() and exported_path.resolve() != dest.resolve():
                dest.write_bytes(exported_path.read_bytes())
            return {
                "success": True,
                "source": str(src),
                "onnx_path": str(dest if dest.exists() else exported_path),
                "format": "onnx",
                "imgsz": 640,
            }
        except Exception as exc:
            return {"success": False, "error": str(exc)}

    def benchmark(
        self,
        model_name: str = "yolo11n.pt",
        iterations: int = 20,
        imgsz: int = 640,
    ) -> dict:
        try:
            from ultralytics import YOLO

            model = YOLO(str(WEIGHTS_FOLDER / model_name))
            dummy = np.zeros((imgsz, imgsz, 3), dtype=np.uint8)

            # Warmup
            for _ in range(3):
                model.predict(dummy, verbose=False)

            start = time.perf_counter()
            for _ in range(iterations):
                model.predict(dummy, verbose=False)
            elapsed = time.perf_counter() - start
            fps = iterations / elapsed if elapsed else 0.0

            onnx_path = self.export_dir / f"{Path(model_name).stem}.onnx"
            return {
                "model": model_name,
                "iterations": iterations,
                "elapsed_seconds": round(elapsed, 3),
                "fps": round(fps, 2),
                "ms_per_frame": round((elapsed / iterations) * 1000, 2) if iterations else 0,
                "onnx_available": onnx_path.exists(),
                "onnx_path": str(onnx_path) if onnx_path.exists() else "",
                "note": "PyTorch path benchmark. Export ONNX then compare on target edge device.",
            }
        except Exception as exc:
            return {"success": False, "error": str(exc)}


onnx_export_service = OnnxExportService()
