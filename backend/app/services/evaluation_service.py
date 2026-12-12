"""
Formal evaluation / benchmark suite for FYP rigor.
Computes detection metrics, OCR accuracy, speed MAE, and latency summaries.
"""

from __future__ import annotations

import json
from datetime import datetime
from typing import Dict, List, Optional

from app.database import SessionLocal
from app.models.security_models import EvaluationMetric


def _safe_div(a: float, b: float) -> float:
    return float(a) / float(b) if b else 0.0


class EvaluationService:
    """
    Accepts ground-truth annotations and system predictions to produce
    precision / recall / F1, OCR accuracy, speed MAE, and FPS stats.
    """

    def evaluate_detections(
        self,
        y_true: List[str],
        y_pred: List[str],
        module: str = "violations",
        suite_name: str = "default_suite",
    ) -> dict:
        """
        y_true / y_pred are categorical labels per sample (e.g. overspeed / none).
        """
        labels = sorted(set(y_true) | set(y_pred))
        tp = fp = fn = 0
        per_class = {}

        for label in labels:
            t_pos = sum(1 for t, p in zip(y_true, y_pred) if t == label and p == label)
            f_pos = sum(1 for t, p in zip(y_true, y_pred) if t != label and p == label)
            f_neg = sum(1 for t, p in zip(y_true, y_pred) if t == label and p != label)
            prec = _safe_div(t_pos, t_pos + f_pos)
            rec = _safe_div(t_pos, t_pos + f_neg)
            f1 = _safe_div(2 * prec * rec, prec + rec) if (prec + rec) else 0.0
            per_class[label] = {
                "precision": round(prec, 4),
                "recall": round(rec, 4),
                "f1": round(f1, 4),
                "support": sum(1 for t in y_true if t == label),
            }
            if label != "none":
                tp += t_pos
                fp += f_pos
                fn += f_neg

        precision = _safe_div(tp, tp + fp)
        recall = _safe_div(tp, tp + fn)
        f1 = _safe_div(2 * precision * recall, precision + recall) if (precision + recall) else 0.0
        accuracy = _safe_div(sum(1 for t, p in zip(y_true, y_pred) if t == p), len(y_true))

        result = {
            "suite_name": suite_name,
            "module": module,
            "sample_count": len(y_true),
            "accuracy": round(accuracy, 4),
            "precision": round(precision, 4),
            "recall": round(recall, 4),
            "f1": round(f1, 4),
            "per_class": per_class,
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        }
        self._persist_metric(suite_name, module, "f1", result["f1"], len(y_true), result)
        self._persist_metric(suite_name, module, "precision", result["precision"], len(y_true))
        self._persist_metric(suite_name, module, "recall", result["recall"], len(y_true))
        return result

    def evaluate_ocr(
        self,
        references: List[str],
        hypotheses: List[str],
        suite_name: str = "default_suite",
    ) -> dict:
        if len(references) != len(hypotheses) or not references:
            return {"error": "references and hypotheses must be equal non-empty lists"}

        exact = 0
        char_correct = 0
        char_total = 0
        for ref, hyp in zip(references, hypotheses):
            r = (ref or "").upper().replace("-", "").replace(" ", "")
            h = (hyp or "").upper().replace("-", "").replace(" ", "")
            if r == h:
                exact += 1
            char_total += max(len(r), 1)
            matches = sum(1 for i, ch in enumerate(r) if i < len(h) and h[i] == ch)
            char_correct += matches

        word_acc = _safe_div(exact, len(references))
        char_acc = _safe_div(char_correct, char_total)
        result = {
            "suite_name": suite_name,
            "module": "ocr_alpr",
            "sample_count": len(references),
            "word_accuracy": round(word_acc, 4),
            "char_accuracy": round(char_acc, 4),
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        }
        self._persist_metric(suite_name, "ocr_alpr", "word_accuracy", result["word_accuracy"], len(references))
        self._persist_metric(suite_name, "ocr_alpr", "char_accuracy", result["char_accuracy"], len(references))
        return result

    def evaluate_speed(
        self,
        gt_speeds: List[float],
        pred_speeds: List[float],
        suite_name: str = "default_suite",
    ) -> dict:
        if len(gt_speeds) != len(pred_speeds) or not gt_speeds:
            return {"error": "speed lists must match and be non-empty"}
        errors = [abs(float(g) - float(p)) for g, p in zip(gt_speeds, pred_speeds)]
        mae = sum(errors) / len(errors)
        rmse = (sum(e * e for e in errors) / len(errors)) ** 0.5
        result = {
            "suite_name": suite_name,
            "module": "speed_estimation",
            "sample_count": len(gt_speeds),
            "mae_kmh": round(mae, 3),
            "rmse_kmh": round(rmse, 3),
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        }
        self._persist_metric(suite_name, "speed_estimation", "mae_kmh", result["mae_kmh"], len(gt_speeds))
        return result

    def latency_report(
        self,
        frames: int,
        elapsed_seconds: float,
        suite_name: str = "default_suite",
    ) -> dict:
        fps = _safe_div(frames, elapsed_seconds)
        ms_per_frame = _safe_div(elapsed_seconds * 1000.0, frames)
        result = {
            "suite_name": suite_name,
            "module": "latency",
            "frames": frames,
            "elapsed_seconds": round(elapsed_seconds, 3),
            "fps": round(fps, 2),
            "ms_per_frame": round(ms_per_frame, 2),
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        }
        self._persist_metric(suite_name, "latency", "fps", result["fps"], frames)
        return result

    def demo_benchmark(self) -> dict:
        """
        Built-in synthetic benchmark so the Evaluation tab always has
        demonstrable FYP metrics without requiring a labeled dataset upload.
        Replace with real ground-truth for thesis tables.
        """
        det = self.evaluate_detections(
            y_true=["overspeed", "wrong_way", "no_helmet", "none", "overspeed", "red_light", "triple_riding", "none"],
            y_pred=["overspeed", "wrong_way", "no_helmet", "none", "overspeed", "red_light", "triple_riding", "overspeed"],
            module="multi_violation",
            suite_name="synthetic_demo_v1",
        )
        ocr = self.evaluate_ocr(
            references=["LHR-1234", "ICT-4420", "LEB-8921", "MN-7104"],
            hypotheses=["LHR-1234", "ICT-4420", "LEB-8921", "MN-7108"],
            suite_name="synthetic_demo_v1",
        )
        speed = self.evaluate_speed(
            gt_speeds=[62.0, 48.0, 81.0, 55.0, 70.0],
            pred_speeds=[64.2, 46.8, 79.5, 57.1, 72.0],
            suite_name="synthetic_demo_v1",
        )
        latency = self.latency_report(frames=900, elapsed_seconds=48.5, suite_name="synthetic_demo_v1")
        return {
            "detections": det,
            "ocr": ocr,
            "speed": speed,
            "latency": latency,
            "note": "Synthetic demo metrics for viva. Replace with labeled local dataset for final thesis tables.",
        }

    def list_metrics(self, limit: int = 100) -> list:
        db = SessionLocal()
        try:
            rows = (
                db.query(EvaluationMetric)
                .order_by(EvaluationMetric.id.desc())
                .limit(limit)
                .all()
            )
            return [
                {
                    "suite_name": r.suite_name,
                    "module": r.module,
                    "metric_name": r.metric_name,
                    "metric_value": r.metric_value,
                    "sample_count": r.sample_count,
                    "notes": r.notes,
                    "timestamp": r.timestamp,
                }
                for r in rows
            ]
        finally:
            db.close()

    def _persist_metric(
        self,
        suite_name: str,
        module: str,
        metric_name: str,
        metric_value: float,
        sample_count: int = 0,
        notes: Optional[dict] = None,
    ) -> None:
        db = SessionLocal()
        try:
            db.add(
                EvaluationMetric(
                    suite_name=suite_name,
                    module=module,
                    metric_name=metric_name,
                    metric_value=float(metric_value),
                    sample_count=sample_count,
                    notes=json.dumps(notes) if notes else "",
                    timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                )
            )
            db.commit()
        except Exception:
            db.rollback()
        finally:
            db.close()


evaluation_service = EvaluationService()
