"""
Red-light / stop-line violation detection.
Uses a configurable virtual stop-line ROI and traffic-light phase
(manual override or auto-assumed RED during enforcement windows).
"""

from __future__ import annotations

from typing import Dict, Optional, Set, Tuple

from app.services.vehicle import Vehicle


class RedLightDetector:
    def __init__(
        self,
        violation_manager,
        stop_line_y: Optional[int] = None,
        frame_height: int = 720,
        light_phase: str = "RED",
        video_name: str = "",
    ):
        self.violation_manager = violation_manager
        self.frame_height = frame_height
        self.stop_line_y = stop_line_y or int(frame_height * 0.72)
        self.light_phase = light_phase.upper()  # RED | YELLOW | GREEN
        self.video_name = video_name
        self.previous_y: Dict[int, int] = {}
        self.flagged: Set[int] = set()

    def set_phase(self, phase: str) -> None:
        self.light_phase = phase.upper()

    def update(self, vehicle: Vehicle) -> Optional[dict]:
        tid = vehicle.track_id
        cy = vehicle.center[1]
        prev = self.previous_y.get(tid)
        self.previous_y[tid] = cy

        vehicle.metadata["traffic_light"] = self.light_phase
        vehicle.metadata["stop_line_y"] = self.stop_line_y

        if self.light_phase != "RED":
            return None
        if tid in self.flagged or prev is None:
            return None

        # Crossing stop-line while light is RED (moving downward through line)
        crossed = prev < self.stop_line_y <= cy or prev > self.stop_line_y >= cy
        if not crossed:
            return None

        self.flagged.add(tid)
        vehicle.metadata["red_light"] = True
        violation = self.violation_manager.add_violation(
            violation_type="red_light",
            track_id=tid,
            vehicle_type=vehicle.class_name,
            confidence=float(vehicle.confidence),
            frame_number=vehicle.frame_number,
            plate_text=vehicle.plate_text or "",
            metadata={
                "light_phase": self.light_phase,
                "stop_line_y": self.stop_line_y,
                "center_y": cy,
            },
        )
        return violation

    def reset(self) -> None:
        self.previous_y.clear()
        self.flagged.clear()
