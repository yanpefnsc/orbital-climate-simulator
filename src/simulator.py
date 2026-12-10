from __future__ import annotations

import math
from typing import Iterable

import numpy as np

from src.drone import Drone

REGIONAL_PROFILES: dict[str, dict[str, float]] = {
    "usa": {"base_irradiance": 1050.0, "wind_speed": 1.0, "aerosol_half_life_hours": 14.0},
    "eua": {"base_irradiance": 1050.0, "wind_speed": 1.0, "aerosol_half_life_hours": 14.0},
    "estados unidos": {"base_irradiance": 1050.0, "wind_speed": 1.0, "aerosol_half_life_hours": 14.0},
    "canada": {"base_irradiance": 950.0, "wind_speed": 1.2, "aerosol_half_life_hours": 10.0},
    "brazil": {"base_irradiance": 1020.0, "wind_speed": 1.1, "aerosol_half_life_hours": 7.0},
    "brasil": {"base_irradiance": 1020.0, "wind_speed": 1.1, "aerosol_half_life_hours": 7.0},
    "sao paulo": {"base_irradiance": 1020.0, "wind_speed": 1.1, "aerosol_half_life_hours": 7.0},
    "sp": {"base_irradiance": 1020.0, "wind_speed": 1.1, "aerosol_half_life_hours": 7.0},
    "mexico": {"base_irradiance": 1080.0, "wind_speed": 1.0, "aerosol_half_life_hours": 12.0},
    "argentina": {"base_irradiance": 950.0, "wind_speed": 1.3, "aerosol_half_life_hours": 11.0},
    "chile": {"base_irradiance": 1100.0, "wind_speed": 1.4, "aerosol_half_life_hours": 15.0},
    "atacama": {"base_irradiance": 1280.0, "wind_speed": 1.6, "aerosol_half_life_hours": 18.0},
    "colombia": {"base_irradiance": 980.0, "wind_speed": 0.9, "aerosol_half_life_hours": 6.0},
    "peru": {"base_irradiance": 1150.0, "wind_speed": 1.2, "aerosol_half_life_hours": 16.0},
    "default": {"base_irradiance": 1000.0, "wind_speed": 1.0, "aerosol_half_life_hours": 10.0},
}


class ClimateSimulator:
    """Conceptual Solar Radiation Management fleet simulation engine."""

    def __init__(
        self,
        target_region: str,
        area_sq_km: float,
        desired_reduction_pct: float,
    ) -> None:
        if not math.isfinite(area_sq_km) or area_sq_km <= 0:
            raise ValueError("area_sq_km must be a finite number greater than zero.")
        if not math.isfinite(desired_reduction_pct) or desired_reduction_pct < 0:
            raise ValueError("desired_reduction_pct must be a finite non-negative number.")

        self.target_region = target_region
        self.area_sq_km = float(area_sq_km)
        self.desired_reduction_pct = float(desired_reduction_pct)
        self.drones: list[Drone] = []

        region_key = target_region.strip().lower()
        self.profile = REGIONAL_PROFILES.get(region_key, REGIONAL_PROFILES["default"])

    def add_drone(self, drone: Drone) -> None:
        self.drones.append(drone)

    def deploy_grid_fleet(
        self,
        drone_count: int,
        seed: int = 42,
        fuel: float = 100.0,
        particle_capacity: float = 3000.0,
    ) -> None:
        """Populates the fleet across a deterministic 2D mesh with slight drift."""
        if isinstance(drone_count, bool) or not isinstance(drone_count, int) or drone_count <= 0:
            raise ValueError("drone_count must be a positive integer.")

        grid_size = int(math.ceil(math.sqrt(drone_count)))
        spacing = math.sqrt(self.area_sq_km) / grid_size
        rng = np.random.default_rng(seed)
        next_id = max((d.drone_id for d in self.drones), default=0) + 1

        for i in range(drone_count):
            row, col = divmod(i, grid_size)
            pos_x = 100.0 + (col * spacing * 0.1) + float(rng.uniform(-0.4, 0.4))
            pos_y = 50.0 + (row * spacing * 0.1) + float(rng.uniform(-0.4, 0.4))
            self.add_drone(
                Drone(
                    drone_id=next_id + i,
                    position=(pos_x, pos_y),
                    fuel=fuel,
                    particle_capacity=particle_capacity,
                )
            )

    def refuel_fleet(self) -> None:
        for drone in self.drones:
            drone.refuel()

    def _compute_metrics(self, current_hour: float, drones: list[Drone]) -> dict[str, float | int | str]:
        hour_value = float(current_hour)
        if not math.isfinite(hour_value):
            raise ValueError("current_hour must be a finite number.")
        hours = max(0.0, hour_value)
        total_drones = len(drones)
        area_density_factor = float(np.sqrt(self.area_sq_km) / 100.0)
        effective_hours = hours * self.profile["wind_speed"]

        for drone in drones:
            drone.update_state(effective_hours, consumption_multiplier=area_density_factor)

        active_drones = [d for d in drones if d.status != "DEPLETED"]
        total_dispensed = sum(d.dispensed_kg for d in drones)

        density_coverage = len(active_drones) / (self.area_sq_km / 500.0)
        coverage_factor = min(1.0, density_coverage)

        base_reduction = (total_dispensed / 50000.0) * 5.0 * coverage_factor
        half_life = self.profile["aerosol_half_life_hours"]
        decay = 0.5 ** (hours / half_life)
        simulated_reduction = min(100.0, max(0.0, base_reduction * decay))

        efficiency = (
            (simulated_reduction / self.desired_reduction_pct) * 100.0
            if self.desired_reduction_pct > 0
            else 0.0
        )

        return {
            "target_region": self.target_region,
            "base_irradiance": self.profile["base_irradiance"],
            "total_drones": total_drones,
            "active_drones": len(active_drones),
            "total_dispensed_kg": round(total_dispensed, 2),
            "simulated_reduction": f"{simulated_reduction:.2f}%",
            "simulated_reduction_val": float(simulated_reduction),
            "efficiency": f"{min(efficiency, 100.0):.1f}%",
        }

    def run_simulation(self, current_hour: float) -> dict[str, float | int | str]:
        if not self.drones:
            return {}
        return self._compute_metrics(current_hour, self.drones)

    def simulate_timeline(self, hours_series: Iterable[float]) -> list[float]:
        """Computes irradiance (W/m2) across time points without mutating active fleet state."""
        base_irradiance = self.profile["base_irradiance"]
        if not self.drones:
            return [base_irradiance for _ in hours_series]

        snapshot_drones = [
            Drone(
                drone_id=d.drone_id,
                position=(float(d.position[0]), float(d.position[1])),
                fuel=d.initial_fuel,
                particle_capacity=d.particle_capacity,
            )
            for d in self.drones
        ]
        irradiance_values: list[float] = []
        for hour in hours_series:
            metrics = self._compute_metrics(float(hour), snapshot_drones)
            reduction_pct = float(metrics["simulated_reduction_val"])
            irradiance_values.append(base_irradiance * (1.0 - (reduction_pct / 100.0)))
        return irradiance_values
