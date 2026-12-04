from __future__ import annotations

from src.database import DatabaseManager
from src.simulator import ClimateSimulator


def main() -> None:
    target_region = "Atacama"
    area_sq_km = 12000.0
    desired_reduction = 5.0
    drone_count = 25
    elapsed_hours = 6.0

    print(f"Initializing mission for region: {target_region}")
    print(f"Coverage Area: {area_sq_km} sq km | Target Reduction: {desired_reduction}%")

    sim = ClimateSimulator(
        target_region=target_region,
        area_sq_km=area_sq_km,
        desired_reduction_pct=desired_reduction,
    )
    sim.deploy_grid_fleet(drone_count=drone_count, seed=42)

    results = sim.run_simulation(current_hour=elapsed_hours)

    db = DatabaseManager()
    mission_id = db.save_mission(target_region, area_sq_km, desired_reduction)
    db.save_telemetry(mission_id, sim.drones)

    print("\nMission Execution Summary:")
    print(f"Mission ID: {mission_id}")
    print(f"Base Irradiance: {results.get('base_irradiance', 1000.0)} W/m2")
    print(f"Active Drones: {results['active_drones']} / {results['total_drones']}")
    print(f"Simulated Reduction: {results['simulated_reduction']}")
    print(f"Fleet Efficiency: {results['efficiency']}")
    print(f"Total Dispensed: {results['total_dispensed_kg']} kg")


if __name__ == "__main__":
    main()
