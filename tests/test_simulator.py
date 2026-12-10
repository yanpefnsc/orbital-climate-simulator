from __future__ import annotations

import math
from pathlib import Path
import sqlite3

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pytest

from src.database import DatabaseManager
from src.drone import Drone
from src.simulator import ClimateSimulator
from src.visualizer import SimulationVisualizer


def test_drone_fuel_burn_dispense_and_refuel() -> None:
    drone = Drone(drone_id=1, position=(10.0, 20.0), fuel=80.0, particle_capacity=1000.0)
    assert drone.status == "NOMINAL"

    drone.update_state(elapsed_hours=5.0, consumption_multiplier=1.0)
    assert drone.fuel == pytest.approx(60.0)
    assert drone.dispensed_kg == pytest.approx(600.0)
    assert drone.status == "NOMINAL"

    drone.update_state(elapsed_hours=16.0, consumption_multiplier=1.0)
    assert drone.fuel == pytest.approx(16.0)
    assert drone.status == "LOW_FUEL"

    drone.update_state(elapsed_hours=25.0, consumption_multiplier=1.0)
    assert drone.fuel == 0.0
    assert drone.status == "DEPLETED"
    assert drone.dispensed_kg == 1000.0

    drone.refuel()
    assert drone.fuel == 100.0
    assert drone.dispensed_kg == 0.0
    assert drone.status == "NOMINAL"

    payload = drone.get_dict()
    assert payload == {
        "drone_id": 1,
        "x": 10.0,
        "y": 20.0,
        "fuel_pct": 100.0,
        "dispensed_kg": 0.0,
        "status": "NOMINAL",
    }


def test_drone_rejects_non_finite_inputs() -> None:
    with pytest.raises(ValueError):
        Drone(drone_id=1, position=(math.nan, 0.0))

    with pytest.raises(ValueError):
        Drone(drone_id=1, position=(0.0, 0.0), fuel=math.inf)

    drone = Drone(drone_id=1, position=(0.0, 0.0))
    with pytest.raises(ValueError):
        drone.update_state(elapsed_hours=math.nan)


def test_simulator_validation_and_empty_fleet() -> None:
    with pytest.raises(ValueError):
        ClimateSimulator("Atacama", area_sq_km=0.0, desired_reduction_pct=5.0)

    with pytest.raises(ValueError):
        ClimateSimulator("Atacama", area_sq_km=-10.0, desired_reduction_pct=5.0)

    with pytest.raises(ValueError):
        ClimateSimulator("Atacama", area_sq_km=math.nan, desired_reduction_pct=5.0)

    with pytest.raises(ValueError):
        ClimateSimulator("Atacama", area_sq_km=1000.0, desired_reduction_pct=-1.0)

    with pytest.raises(ValueError):
        ClimateSimulator("Atacama", area_sq_km=1000.0, desired_reduction_pct=math.inf)

    sim = ClimateSimulator("Unknown Region", area_sq_km=5000.0, desired_reduction_pct=0.0)
    assert sim.profile["base_irradiance"] == 1000.0
    assert sim.run_simulation(1.0) == {}
    assert sim.simulate_timeline([0.0, 12.0]) == [1000.0, 1000.0]

    with pytest.raises(ValueError):
        sim.deploy_grid_fleet(drone_count=0)
    with pytest.raises(ValueError):
        sim.deploy_grid_fleet(drone_count=True)  # type: ignore[arg-type]


def test_simulator_deploy_refuel_and_timeline_non_mutating() -> None:
    sim = ClimateSimulator("Atacama", area_sq_km=10000.0, desired_reduction_pct=5.0)
    sim.deploy_grid_fleet(drone_count=20, seed=42)
    sim.deploy_grid_fleet(drone_count=5, seed=99)
    assert len(sim.drones) == 25
    assert len({d.drone_id for d in sim.drones}) == 25

    before_fuel = [d.fuel for d in sim.drones]
    timeline = sim.simulate_timeline([0.0, 4.0, 12.0])
    after_fuel = [d.fuel for d in sim.drones]

    assert before_fuel == after_fuel
    assert len(timeline) == 3
    assert timeline[0] == pytest.approx(sim.profile["base_irradiance"])
    assert timeline[1] < timeline[0]

    sim.run_simulation(current_hour=8.0)
    assert any(d.fuel < 100.0 for d in sim.drones)
    sim.refuel_fleet()
    assert all(d.fuel == 100.0 and d.status == "NOMINAL" for d in sim.drones)


def test_simulator_zero_desired_reduction_and_capped_output() -> None:
    sim = ClimateSimulator("Brazil", area_sq_km=1000.0, desired_reduction_pct=0.0)
    sim.deploy_grid_fleet(drone_count=10, seed=1)
    metrics = sim.run_simulation(current_hour=2.0)
    assert metrics["efficiency"] == "0.0%"
    assert 0.0 <= float(metrics["simulated_reduction_val"]) <= 100.0

    with pytest.raises(ValueError):
        sim.run_simulation(current_hour=math.nan)


def test_database_persistence_roundtrip_and_in_memory(tmp_path: Path) -> None:
    db_path = tmp_path / "test_missions.db"
    db = DatabaseManager(db_path=db_path)

    sim = ClimateSimulator("Brazil", area_sq_km=5000.0, desired_reduction_pct=4.0)
    sim.deploy_grid_fleet(drone_count=5, seed=7)
    sim.run_simulation(current_hour=2.0)

    mission_id = db.save_mission("Brazil", 5000.0, 4.0)
    db.save_telemetry(mission_id, [])
    assert db.get_latest_telemetry(mission_id) == []

    db.save_telemetry(mission_id, sim.drones)
    sim.run_simulation(current_hour=4.0)
    db.save_telemetry(mission_id, sim.drones)

    rows = db.get_latest_telemetry(mission_id)
    assert len(rows) == 5
    assert rows[0][0] == 1
    assert rows[-1][0] == 5
    assert rows[0][3] == pytest.approx(sim.drones[0].get_dict()["fuel_pct"])

    with pytest.raises(sqlite3.IntegrityError):
        db.save_telemetry(999999, sim.drones)

    with DatabaseManager(":memory:") as mem_db:
        mem_id = mem_db.save_mission("Chile", 3000.0, 5.0)
        mem_db.save_telemetry(mem_id, sim.drones)
        assert len(mem_db.get_latest_telemetry(mem_id)) == 5


def test_visualizer_returns_figures() -> None:
    sim = ClimateSimulator("Chile", area_sq_km=5000.0, desired_reduction_pct=5.0)
    sim.deploy_grid_fleet(drone_count=6, seed=1)
    sim.run_simulation(1.5)

    fig_pos = SimulationVisualizer.plot_drone_positions(sim.drones, "Chile")
    fig_empty = SimulationVisualizer.plot_drone_positions([], "Chile")
    fig_line = SimulationVisualizer.plot_irradiance_timeline(
        hours_timeline=[0.0, 6.0, 12.0],
        irradiance_curve=sim.simulate_timeline([0.0, 6.0, 12.0]),
        target_irradiance=1045.0,
        elapsed_hours=1.5,
    )
    assert fig_pos is not None
    assert fig_empty is not None
    assert fig_line is not None
    plt.close(fig_pos)
    plt.close(fig_empty)
    plt.close(fig_line)
