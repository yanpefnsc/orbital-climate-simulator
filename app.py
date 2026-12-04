from __future__ import annotations

import html

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import streamlit as st

from src.database import DatabaseManager
from src.simulator import ClimateSimulator
from src.visualizer import SimulationVisualizer

st.set_page_config(page_title="Orbital Climate Control Operations", layout="wide")
plt.style.use("dark_background")

st.markdown(
    """
    <style>
    .stApp { background-color: #0e1117; color: #e0e6ed; }
    .hud-card { background-color: #161b22; border: 1px solid #30363d; border-radius: 8px; padding: 12px; margin-bottom: 10px; }
    .hud-title { font-size: 11px; text-transform: uppercase; color: #8b949e; margin-bottom: 4px; font-weight: 600; }
    .hud-value { font-size: 20px; font-weight: bold; color: #00d2ff; }
    .hud-sub { font-size: 11px; color: #ff9900; }
    </style>
    """,
    unsafe_allow_html=True,
)

st.title("🛰️ Orbital Aerosol Climate Control System")
st.markdown("Avionic telemetry dashboard for Solar Radiation Management (SRM) operations.")

db = DatabaseManager()

if "elapsed_hours" not in st.session_state:
    st.session_state.elapsed_hours = 1.5
if "sim" not in st.session_state:
    st.session_state.sim = None
if "mission_id" not in st.session_state:
    st.session_state.mission_id = None
if "mission_params" not in st.session_state:
    st.session_state.mission_params = None
if "refuel_message" not in st.session_state:
    st.session_state.refuel_message = False


def trigger_refuel() -> None:
    if st.session_state.sim is not None:
        st.session_state.sim.refuel_fleet()
        st.session_state.elapsed_hours = 0.0
        st.session_state.refuel_message = True


st.sidebar.header("Mission Parameters")
target_region = st.sidebar.text_input("Target Region", "Atacama")
area_sq_km = st.sidebar.number_input(
    "Coverage Area (sq km)", min_value=1000.0, max_value=100000.0, value=10000.0, step=1000.0
)
desired_reduction = st.sidebar.slider("Target Solar Reduction (%)", 0.1, 20.0, 5.0, 0.1, format="%.1f%%")
drone_count = st.sidebar.slider("Drone Fleet Size", 5, 100, 50)

st.sidebar.subheader("Simulation Control")
elapsed_hours = st.sidebar.slider("Mission Elapsed Time (Hours)", 0.0, 24.0, key="elapsed_hours", step=0.5)

if st.sidebar.button("Execute Operations"):
    sim = ClimateSimulator(
        target_region=target_region,
        area_sq_km=area_sq_km,
        desired_reduction_pct=desired_reduction,
    )
    sim.deploy_grid_fleet(drone_count=drone_count, seed=42)
    sim.run_simulation(current_hour=elapsed_hours)

    mission_id = db.save_mission(target_region, area_sq_km, desired_reduction)
    db.save_telemetry(mission_id, sim.drones)

    st.session_state.sim = sim
    st.session_state.mission_id = mission_id
    st.session_state.mission_params = {
        "target_region": target_region,
        "area_sq_km": area_sq_km,
        "desired_reduction": desired_reduction,
        "drone_count": drone_count,
    }

st.sidebar.subheader("Maintenance Control")
st.sidebar.button("🔄 Return & Refuel Fleet", on_click=trigger_refuel)

if st.session_state.refuel_message:
    st.sidebar.success("Fleet fully refueled!")
    st.session_state.refuel_message = False

if st.session_state.sim is not None and st.session_state.mission_params is not None:
    sim: ClimateSimulator = st.session_state.sim
    mission_id: int = st.session_state.mission_id
    active_params = st.session_state.mission_params

    if (
        target_region != active_params["target_region"]
        or area_sq_km != active_params["area_sq_km"]
        or desired_reduction != active_params["desired_reduction"]
        or drone_count != active_params["drone_count"]
    ):
        st.info("Sidebar mission parameters changed. Select **Execute Operations** to deploy an updated mission.")

    hours_timeline = np.linspace(0.0, 24.0, 49)
    irradiance_curve = sim.simulate_timeline(hours_timeline)
    results = sim.run_simulation(current_hour=elapsed_hours)

    achieved_red_val = float(results["simulated_reduction_val"])
    base_irradiance = float(results["base_irradiance"])
    current_irradiance = base_irradiance * (1.0 - (achieved_red_val / 100.0))
    final_irradiance_24h = irradiance_curve[-1]
    target_irradiance = base_irradiance * (1.0 - (active_params["desired_reduction"] / 100.0))
    safe_region = html.escape(active_params["target_region"].title())

    main_col, right_hud = st.columns([7.5, 2.5])

    with main_col:
        st.subheader("Orbital Telemetry & Spatial Coverage")
        c1, c2 = st.columns(2)

        with c1:
            fig = SimulationVisualizer.plot_drone_positions(sim.drones, active_params["target_region"])
            st.pyplot(fig)
            plt.close(fig)

        with c2:
            fig2 = SimulationVisualizer.plot_irradiance_timeline(
                hours_timeline=hours_timeline,
                irradiance_curve=irradiance_curve,
                target_irradiance=target_irradiance,
                elapsed_hours=elapsed_hours,
            )
            st.pyplot(fig2)
            plt.close(fig2)

        st.subheader("Fleet Telemetry Logs")
        df_telemetry = pd.DataFrame([d.get_dict() for d in sim.drones])
        st.dataframe(df_telemetry, width="stretch", height=200)

    with right_hud:
        st.subheader("Mission HUD")

        st.markdown(
            f"""
            <div class="hud-card">
                <div class="hud-title">Mission ID</div>
                <div class="hud-value">#{mission_id}</div>
                <div class="hud-sub">Region: {safe_region}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.markdown(
            f"""
            <div class="hud-card">
                <div class="hud-title">Solar Reduction</div>
                <div class="hud-value">{results['simulated_reduction']}</div>
                <div class="hud-sub">Target Goal: {active_params['desired_reduction']:.1f}%</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.markdown(
            f"""
            <div class="hud-card">
                <div class="hud-title">Irradiance (Current / Final)</div>
                <div class="hud-value">{current_irradiance:.1f} W/m²</div>
                <div class="hud-sub">Final at 24h: <b>{final_irradiance_24h:.1f} W/m²</b> (Base: {base_irradiance:.1f})</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.markdown(
            f"""
            <div class="hud-card">
                <div class="hud-title">Fleet Efficiency</div>
                <div class="hud-value">{results['efficiency']}</div>
                <div class="hud-sub">Active: {results['active_drones']} / {results['total_drones']} Units</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        nominal_count = sum(1 for d in sim.drones if d.status == "NOMINAL")
        low_fuel_count = sum(1 for d in sim.drones if d.status == "LOW_FUEL")
        depleted_count = sum(1 for d in sim.drones if d.status == "DEPLETED")

        st.markdown(
            f"""
            <div class="hud-card">
                <div class="hud-title">System Status</div>
                <div style="font-size:12px; margin-top:4px;">
                    🟢 <b>Nominal:</b> {nominal_count}<br>
                    🟡 <b>Low Fuel:</b> {low_fuel_count}<br>
                    🔴 <b>Depleted:</b> {depleted_count}
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        csv_data = df_telemetry.to_csv(index=False).encode("utf-8")
        st.download_button(
            label="📥 Export Telemetry CSV",
            data=csv_data,
            file_name=f"mission_{mission_id}_telemetry.csv",
            mime="text/csv",
            width="stretch",
        )
