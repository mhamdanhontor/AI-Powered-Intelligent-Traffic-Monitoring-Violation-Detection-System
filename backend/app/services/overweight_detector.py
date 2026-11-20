from typing import Dict, Set
from app.services.vehicle import Vehicle


class OverweightDetector:
    """
    Detects overloaded / overweight commercial and transport vehicles.
    Uses volumetric perspective estimation, vehicle classification,
    and configured highway / municipal gross weight limits.
    """

    # Gross vehicle weight limits in Metric Tons
    DEFAULT_WEIGHT_LIMITS = {
        "truck": 14.0,       # Max permissible road weight for 2-3 axle truck
        "bus": 12.0,         # Max permissible weight for passenger bus
        "car": 3.0,          # Standard passenger car limit
    }

    # Base unladen tare weights in Metric Tons
    BASE_TARE_WEIGHTS = {
        "truck": 6.5,
        "bus": 8.0,
        "car": 1.4,
        "motorcycle": 0.2,
    }

    def __init__(
        self,
        violation_manager,
        truck_limit: float = 14.0,
        bus_limit: float = 12.0,
        cargo_multiplier: float = 60.0,
    ):
        self.violation_manager = violation_manager
        self.weight_limits = {
            "truck": truck_limit,
            "bus": bus_limit,
            "car": 3.0,
        }
        self.cargo_multiplier = cargo_multiplier
        self.reported_ids: Set[int] = set()

    def update(self, vehicle: Vehicle, frame_width: int = 1280, frame_height: int = 720):
        cls_name = vehicle.class_name.lower()
        if cls_name not in self.weight_limits:
            return

        limit = self.weight_limits.get(cls_name, 14.0)
        base_tare = self.BASE_TARE_WEIGHTS.get(cls_name, 5.0)

        # Perspective normalized bounding volume
        norm_area = (vehicle.width * vehicle.height) / float(frame_width * frame_height)

        # Perspective depth correction: vehicles lower in frame appear larger
        y_pos = max(10, min(frame_height, vehicle.center[1]))
        perspective_scale = (y_pos / float(frame_height)) ** 1.3
        perspective_scale = max(0.18, perspective_scale)

        # Estimated cargo payload
        cargo_factor = self.cargo_multiplier if cls_name == "truck" else (self.cargo_multiplier * 0.4 if cls_name == "bus" else 6.0)
        estimated_cargo = (norm_area / perspective_scale) * cargo_factor

        # Estimated Gross Vehicle Weight (GVW) in Metric Tons
        estimated_weight = base_tare + estimated_cargo
        estimated_weight = round(max(base_tare, estimated_weight), 1)

        vehicle.estimated_weight = estimated_weight
        vehicle.weight_limit = limit

        if estimated_weight > limit:
            overload_tons = round(estimated_weight - limit, 1)
            overload_pct = round((overload_tons / limit) * 100.0, 1)

            vehicle.is_overweight = True
            vehicle.overload_pct = overload_pct

            if vehicle.track_id not in self.reported_ids:
                self.reported_ids.add(vehicle.track_id)
                self.violation_manager.add_violation(
                    violation_type="overweight",
                    track_id=vehicle.track_id,
                    vehicle_type=vehicle.class_name,
                    frame_number=vehicle.frame_number,
                    confidence=min(0.95, round(0.70 + (overload_pct / 100.0) * 0.25, 2)),
                    metadata={
                        "estimated_weight_tons": estimated_weight,
                        "weight_limit_tons": limit,
                        "overload_tons": overload_tons,
                        "overload_pct": f"{overload_pct}%",
                        "vehicle_type": vehicle.class_name,
                    },
                )
        else:
            vehicle.is_overweight = False

    def reset(self):
        self.reported_ids.clear()
