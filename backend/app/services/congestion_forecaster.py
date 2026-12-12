"""
Predictive congestion analytics from vehicle-count history.
Uses exponential smoothing + linear trend (lightweight, no heavy ML deps).
"""

from __future__ import annotations

from collections import deque
from datetime import datetime
from typing import Deque, List, Optional

from app.database import SessionLocal
from app.models.security_models import CongestionSnapshot


class CongestionForecaster:
    def __init__(self, window: int = 60):
        self.history: Deque[dict] = deque(maxlen=window)

    def record(
        self,
        vehicle_count: int,
        camera_id: str = "default",
        persist: bool = True,
    ) -> dict:
        # Congestion score: soft saturation curve
        score = min(100.0, (vehicle_count / 28.0) * 100.0)
        if score < 35:
            risk = "LOW"
        elif score < 65:
            risk = "MODERATE"
        elif score < 85:
            risk = "HIGH"
        else:
            risk = "CRITICAL"

        snap = {
            "camera_id": camera_id,
            "vehicle_count": int(vehicle_count),
            "congestion_score": round(score, 2),
            "risk_level": risk,
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        }
        self.history.append(snap)

        if persist:
            db = SessionLocal()
            try:
                db.add(CongestionSnapshot(**snap))
                db.commit()
            except Exception:
                db.rollback()
            finally:
                db.close()
        return snap

    def forecast(self, horizon: int = 6) -> dict:
        counts = [h["vehicle_count"] for h in self.history]
        if len(counts) < 3:
            last = counts[-1] if counts else 0
            return {
                "method": "bootstrap",
                "horizon": horizon,
                "predictions": [last] * horizon,
                "peak_hour_risk": "UNKNOWN",
                "trend": "stable",
                "history": list(self.history),
            }

        # Exponential smoothing
        alpha = 0.35
        s = float(counts[0])
        smoothed = []
        for c in counts:
            s = alpha * c + (1 - alpha) * s
            smoothed.append(s)

        # Linear trend on last N points
        n = min(12, len(smoothed))
        ys = smoothed[-n:]
        xs = list(range(n))
        x_mean = sum(xs) / n
        y_mean = sum(ys) / n
        num = sum((x - x_mean) * (y - y_mean) for x, y in zip(xs, ys))
        den = sum((x - x_mean) ** 2 for x in xs) or 1.0
        slope = num / den
        intercept = y_mean - slope * x_mean

        predictions = []
        for i in range(1, horizon + 1):
            pred = intercept + slope * (n - 1 + i)
            predictions.append(round(max(0.0, pred), 1))

        trend = "rising" if slope > 0.15 else "falling" if slope < -0.15 else "stable"
        peak = "HIGH" if (predictions[-1] if predictions else 0) > 20 else "MODERATE" if (predictions[-1] if predictions else 0) > 10 else "LOW"

        return {
            "method": "exp_smoothing_linear_trend",
            "horizon": horizon,
            "predictions": predictions,
            "slope": round(slope, 3),
            "trend": trend,
            "peak_hour_risk": peak,
            "history": list(self.history)[-30:],
            "latest": self.history[-1] if self.history else None,
        }

    def load_from_db(self, limit: int = 60, camera_id: str = "default") -> None:
        db = SessionLocal()
        try:
            rows = (
                db.query(CongestionSnapshot)
                .filter(CongestionSnapshot.camera_id == camera_id)
                .order_by(CongestionSnapshot.id.desc())
                .limit(limit)
                .all()
            )
            self.history.clear()
            for r in reversed(rows):
                self.history.append(
                    {
                        "camera_id": r.camera_id,
                        "vehicle_count": r.vehicle_count,
                        "congestion_score": r.congestion_score,
                        "risk_level": r.risk_level,
                        "timestamp": r.timestamp,
                    }
                )
        finally:
            db.close()


congestion_forecaster = CongestionForecaster()
