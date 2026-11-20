from typing import Dict, Optional, Set
from app.services.vehicle import Vehicle


class LineCounter:
    """
    Counts vehicles crossing a virtual horizontal line.
    Supports adaptive line placement based on frame height
    and bidirectional crossing (both downward and upward traffic).
    """

    def __init__(self, line_y: Optional[int] = None, frame_height: int = 720):
        if line_y is None or line_y <= 0 or line_y >= frame_height:
            self.line_y = int(frame_height * 0.5)
        else:
            self.line_y = line_y

        self.frame_height = frame_height
        self.crossed_ids: Set[int] = set()
        self.previous_y: Dict[int, int] = {}
        self.vehicle_count = 0
        self.down_count = 0
        self.up_count = 0

    def update(self, vehicle: Vehicle):
        track_id = vehicle.track_id
        center_y = vehicle.center[1]

        previous_y = self.previous_y.get(track_id)
        self.previous_y[track_id] = center_y

        if previous_y is None:
            return

        if track_id in self.crossed_ids:
            return

        # Crossing top-to-bottom (increasing Y)
        crossed_down = previous_y < self.line_y <= center_y
        # Crossing bottom-to-top (decreasing Y)
        crossed_up = previous_y > self.line_y >= center_y

        if crossed_down or crossed_up:
            self.crossed_ids.add(track_id)
            self.vehicle_count += 1
            vehicle.crossed_line = True
            if crossed_down:
                self.down_count += 1
            else:
                self.up_count += 1

    def reset(self):
        self.crossed_ids.clear()
        self.previous_y.clear()
        self.vehicle_count = 0
        self.down_count = 0
        self.up_count = 0
