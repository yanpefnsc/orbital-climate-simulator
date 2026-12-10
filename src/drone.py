from __future__ import annotations

import math

import numpy as np


class Drone:
    """Represents a single aerosol-dispensing unit in the simulated fleet."""

    def __init__(
        self,
        drone_id: int,
        position: tuple[float, float],
        fuel: float = 100.0,
        particle_capacity: float = 3000.0,
    ) -> None:
        self.drone_id = drone_id
        self.position = np.array(position, dtype=float)
        if not np.all(np.isfinite(self.position)):
            raise ValueError("position coordinates must be finite numbers.")
        if not math.isfinite(float(fuel)) or not math.isfinite(float(particle_capacity)):
            raise ValueError("fuel and particle_capacity must be finite numbers.")
        self.initial_fuel = max(0.0, float(fuel))
        self.max_fuel = max(100.0, self.initial_fuel)
        self.fuel = self.initial_fuel
        self.particle_capacity = max(0.0, float(particle_capacity))
        self.dispensed_kg = 0.0
        self.status = self._resolve_status()

    def _resolve_status(self) -> str:
        if self.fuel <= 0.0:
            return "DEPLETED"
        if self.fuel < 20.0:
            return "LOW_FUEL"
        return "NOMINAL"

    def update_state(self, elapsed_hours: float, consumption_multiplier: float = 1.0) -> None:
        if not math.isfinite(float(elapsed_hours)) or not math.isfinite(float(consumption_multiplier)):
            raise ValueError("elapsed_hours and consumption_multiplier must be finite numbers.")
        hours = max(0.0, float(elapsed_hours))
        safe_multiplier = min(max(0.0, float(consumption_multiplier)), 2.0)
        fuel_burn_rate = 4.0 * safe_multiplier

        self.fuel = max(0.0, self.initial_fuel - (hours * fuel_burn_rate))

        operating_hours = min(hours, self.initial_fuel / fuel_burn_rate) if fuel_burn_rate > 0 else hours
        dispense_rate = 120.0
        self.dispensed_kg = min(self.particle_capacity, operating_hours * dispense_rate)
        self.status = self._resolve_status()

    def refuel(self) -> None:
        self.initial_fuel = self.max_fuel
        self.fuel = self.max_fuel
        self.dispensed_kg = 0.0
        self.status = self._resolve_status()

    def get_dict(self) -> dict[str, float | int | str]:
        return {
            "drone_id": self.drone_id,
            "x": round(float(self.position[0]), 2),
            "y": round(float(self.position[1]), 2),
            "fuel_pct": round(float(self.fuel), 1),
            "dispensed_kg": round(float(self.dispensed_kg), 1),
            "status": self.status,
        }
