from typing import Dict, Optional
from app.services.vehicle import Vehicle


class SpeedEstimator:
    """
    Estimates vehicle speed across calibrated virtual measurement lines.
    Supports adaptive line positioning based on video resolution,
    bidirectional travel (both downward and upward movement),
    and violation classification against speed limits.
    """

    def __init__(
        self,
        line1: Optional[int] = None,
        line2: Optional[int] = None,
        distance_meters: float = 12.0,
        fps: float = 30.0,
        speed_limit: float = 60.0,
        frame_height: int = 720,
    ):
        self.frame_height = frame_height

        # Adaptive line placement if default lines exceed frame height or are None
        if line1 is None or line1 <= 0 or line1 >= frame_height:
            self.line1 = int(frame_height * 0.35)
        else:
            self.line1 = line1

        if line2 is None or line2 <= self.line1 or line2 >= frame_height:
            self.line2 = int(frame_height * 0.65)
        else:
            self.line2 = line2

        self.distance_meters = distance_meters
        self.fps = max(1.0, fps)
        self.speed_limit = speed_limit

        # Tracking state
        self.entry_frame_down: Dict[int, int] = {}
        self.entry_frame_up: Dict[int, int] = {}
        self.vehicle_speed: Dict[int, float] = {}
        self.previous_y: Dict[int, int] = {}

    def update(self, vehicle: Vehicle):
        track_id = vehicle.track_id
        current_y = vehicle.center[1]
        previous_y = self.previous_y.get(track_id)
        self.previous_y[track_id] = current_y

        if previous_y is None:
            return

        vehicle.metadata["speed_limit"] = self.speed_limit

        # If already calculated, reuse persistent speed
        if track_id in self.vehicle_speed:
            vehicle.speed = self.vehicle_speed[track_id]
            vehicle.overspeed = vehicle.speed > self.speed_limit
            return

        # --- Scenario A: Vehicle moving DOWN (increasing Y) ---
        if previous_y < self.line1 <= current_y:
            self.entry_frame_down[track_id] = vehicle.frame_number
            return

        if track_id in self.entry_frame_down and previous_y < self.line2 <= current_y:
            frames = vehicle.frame_number - self.entry_frame_down[track_id]
            if frames > 0:
                seconds = frames / self.fps
                speed = (self.distance_meters / seconds) * 3.6
                speed = round(min(180.0, max(5.0, speed)), 1)
                self.vehicle_speed[track_id] = speed
                vehicle.speed = speed
                vehicle.overspeed = speed > self.speed_limit
                return

        # --- Scenario B: Vehicle moving UP (decreasing Y) ---
        if previous_y > self.line2 >= current_y:
            self.entry_frame_up[track_id] = vehicle.frame_number
            return

        if track_id in self.entry_frame_up and previous_y > self.line1 >= current_y:
            frames = vehicle.frame_number - self.entry_frame_up[track_id]
            if frames > 0:
                seconds = frames / self.fps
                speed = (self.distance_meters / seconds) * 3.6
                speed = round(min(180.0, max(5.0, speed)), 1)
                self.vehicle_speed[track_id] = speed
                vehicle.speed = speed
                vehicle.overspeed = speed > self.speed_limit
                return

        # --- Scenario C: Trajectory-based continuous velocity estimation fallback ---
        history = getattr(vehicle, "history", None)
        if history and len(history) >= 4:
            start_x, start_y = history[0]
            curr_x, curr_y = history[-1]
            pixel_disp = ((curr_x - start_x) ** 2 + (curr_y - start_y) ** 2) ** 0.5

            gate_pixels = max(30, abs(self.line2 - self.line1))
            pixels_per_meter = gate_pixels / max(1.0, self.distance_meters)
            meters_traveled = pixel_disp / max(0.1, pixels_per_meter)
            seconds = len(history) / max(1.0, self.fps)

            if pixel_disp > 8:
                speed = (meters_traveled / max(0.05, seconds)) * 3.6
                speed = round(min(160.0, max(10.0, speed)), 1)
            else:
                speed = 0.0

            self.vehicle_speed[track_id] = speed
            vehicle.speed = speed
            vehicle.overspeed = speed > self.speed_limit

    def get_speed(self, track_id: int) -> Optional[float]:
        return self.vehicle_speed.get(track_id)

    def reset(self):
        self.entry_frame_down.clear()
        self.entry_frame_up.clear()
        self.vehicle_speed.clear()
        self.previous_y.clear()
