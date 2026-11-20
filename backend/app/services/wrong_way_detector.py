from collections import defaultdict
from typing import Optional, Set
from app.services.vehicle import Vehicle


class WrongWayDetector:
    """
    Detects vehicles travelling opposite to the allowed or dominant lane direction.
    Supports auto-calibration of dominant flow direction if not specified.
    """

    VEHICLE_CLASSES = {
        "car",
        "truck",
        "bus",
        "motorcycle",
        "motorbike",
    }

    def __init__(
        self,
        violation_manager,
        allowed_direction: Optional[str] = None,
        minimum_distance: int = 30,
        video_name: str = "",
    ):
        self.violation_manager = violation_manager
        self.video_name = video_name
        self.allowed_direction = allowed_direction.lower() if allowed_direction else None
        self.minimum_distance = minimum_distance
        self.violating_ids: Set[int] = set()
        self.direction_votes = defaultdict(int)

    def update(self, vehicle: Vehicle):
        if vehicle.class_name.lower() not in self.VEHICLE_CLASSES:
            return

        history = vehicle.history
        if history is None or len(history) < 3:
            return

        start_x, start_y = history[0]
        end_x, end_y = history[-1]

        dx = end_x - start_x
        dy = end_y - start_y

        if abs(dx) < 6 and abs(dy) < 6:
            vehicle.direction = "Stationary"
            vehicle.direction_score = 0
            return

        if abs(dx) > abs(dy):
            direction = "right" if dx > 0 else "left"
            score = abs(dx)
        else:
            direction = "down" if dy > 0 else "up"
            score = abs(dy)

        vehicle.direction = direction
        vehicle.direction_score = score

        # If allowed direction is not explicitly set, vote for dominant flow
        if self.allowed_direction is None:
            self.direction_votes[direction] += 1
            # Once we have enough samples, lock in the dominant direction
            if sum(self.direction_votes.values()) >= 5:
                self.allowed_direction = max(self.direction_votes, key=self.direction_votes.get)

        active_allowed = self.allowed_direction or "down"

        # Check violation only if displacement exceeds minimum distance
        if direction != active_allowed and score >= self.minimum_distance:
            vehicle.wrong_way = True
            if vehicle.track_id not in self.violating_ids:
                self.violating_ids.add(vehicle.track_id)
                self.violation_manager.add_violation(
                    violation_type="wrong_way",
                    track_id=vehicle.track_id,
                    vehicle_type=vehicle.class_name,
                    frame_number=vehicle.frame_number,
                    confidence=round(vehicle.confidence, 2),
                    metadata={
                        "direction": direction,
                        "allowed_direction": active_allowed,
                        "offense": f"Vehicle moving {direction} contrary to permitted {active_allowed} flow",
                    },
                    video_name=self.video_name,
                    plate_text=vehicle.plate_text or "",
                    fine_amount=3000.0,
                )
        else:
            vehicle.wrong_way = False
            if vehicle.track_id in self.violating_ids:
                self.violating_ids.remove(vehicle.track_id)
                self.violation_manager.remove_violation(
                    "wrong_way",
                    vehicle.track_id,
                )

    def reset(self):
        self.violating_ids.clear()
        self.direction_votes.clear()
