"""
Near-miss / collision-risk detection from trajectory proximity and closing speed.
Flags aggressive interactions that may precede accidents.
"""

from __future__ import annotations

from typing import Dict, List, Optional, Set, Tuple

import math

from app.services.vehicle import Vehicle


class NearMissDetector:
    def __init__(
        self,
        violation_manager,
        proximity_px: float = 55.0,
        min_closing_speed: float = 8.0,
        video_name: str = "",
    ):
        self.violation_manager = violation_manager
        self.proximity_px = proximity_px
        self.min_closing_speed = min_closing_speed
        self.video_name = video_name
        self.prev_centers: Dict[int, Tuple[int, int]] = {}
        self.flagged_pairs: Set[Tuple[int, int]] = set()

    def update(self, vehicles: List[Vehicle]) -> List[dict]:
        events = []
        current = {v.track_id: v for v in vehicles}

        ids = list(current.keys())
        for i in range(len(ids)):
            for j in range(i + 1, len(ids)):
                a, b = current[ids[i]], current[ids[j]]
                pair = tuple(sorted((a.track_id, b.track_id)))
                if pair in self.flagged_pairs:
                    continue

                dist = math.hypot(a.center[0] - b.center[0], a.center[1] - b.center[1])
                if dist > self.proximity_px:
                    continue

                closing = self._closing_rate(a, b)
                if closing < self.min_closing_speed:
                    continue

                self.flagged_pairs.add(pair)
                risk = min(1.0, (self.proximity_px - dist) / self.proximity_px * 0.6 + closing / 40.0)
                meta = {
                    "pair": list(pair),
                    "distance_px": round(dist, 1),
                    "closing_rate": round(closing, 2),
                    "risk_score": round(risk, 3),
                    "classes": [a.class_name, b.class_name],
                }
                a.metadata["near_miss"] = meta
                b.metadata["near_miss"] = meta

                v = self.violation_manager.add_violation(
                    violation_type="near_miss",
                    track_id=a.track_id,
                    vehicle_type=f"{a.class_name}+{b.class_name}",
                    confidence=float(risk),
                    frame_number=a.frame_number,
                    plate_text=a.plate_text or b.plate_text or "",
                    metadata=meta,
                )
                if v:
                    events.append(v)

        for v in vehicles:
            self.prev_centers[v.track_id] = v.center

        return events

    def _closing_rate(self, a: Vehicle, b: Vehicle) -> float:
        pa = self.prev_centers.get(a.track_id)
        pb = self.prev_centers.get(b.track_id)
        if not pa or not pb:
            return 0.0
        prev_dist = math.hypot(pa[0] - pb[0], pa[1] - pb[1])
        curr_dist = math.hypot(a.center[0] - b.center[0], a.center[1] - b.center[1])
        return max(0.0, prev_dist - curr_dist)

    def reset(self) -> None:
        self.prev_centers.clear()
        self.flagged_pairs.clear()
