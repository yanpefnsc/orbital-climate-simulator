# Orbital Climate Simulator

Interactive Streamlit dashboard and Python CLI to explore fuel burn, coverage density, and attenuation trade-offs for a conceptual Solar Radiation Management (SRM) drone fleet.  
Mission parameters and per-drone telemetry are persisted locally in SQLite and plotted with Matplotlib.

<!-- SCREENSHOT_TOP: Replace `dashboard-preview.png` in the repo root if you want to upload an updated screenshot of the running Streamlit app -->
![Orbital Climate Simulator dashboard](dashboard-preview.png)

> **Disclaimer:** Educational, conceptual operations simulator — not an atmospheric physics model or a recommendation for real-world geoengineering.

## How It Works

```mermaid
flowchart LR
    UI["app.py (Streamlit)<br/>or main.py (CLI)"] --> SIM["ClimateSimulator<br/>& Drone"]
    SIM --> DB[("DatabaseManager<br/>SQLite: orbital_climate.db")]
    SIM --> VIZ["SimulationVisualizer<br/>(Matplotlib figures)"]
    VIZ --> UI
```

1. **Fleet deployment:** `ClimateSimulator.deploy_grid_fleet` places `5` to `100` simulated drones across a deterministic 2D grid for a selected regional profile (`Atacama`, `Brazil`, `Chile`, `USA`, `Canada`, `Mexico`, `Argentina`, `Colombia`, `Peru`, or `default`).
2. **State & timeline:** `Drone.update_state` computes fuel consumption, particle dispensing, and unit status (`NOMINAL`, `LOW_FUEL`, `DEPLETED`). `simulate_timeline` evaluates the 24-hour irradiance curve on a snapshot without mutating the active fleet.
3. **Persistence & export:** `DatabaseManager` saves missions and telemetry rows into `orbital_climate.db` with foreign-key constraints, and the Streamlit HUD exports telemetry to CSV.

## Project Structure

```text
orbital-climate-simulator/
├── app.py                   # Streamlit mission-control dashboard
├── main.py                  # Standalone CLI scenario runner
├── src/
│   ├── drone.py             # Drone state, fuel burn, and particle dispensing
│   ├── simulator.py         # Regional profiles, fleet grid, and attenuation model
│   ├── database.py          # SQLite schema and mission/telemetry persistence
│   └── visualizer.py        # Matplotlib plots (2D mesh & 24h irradiance curve)
├── tests/
│   └── test_simulator.py    # Unit tests for simulation, SQLite roundtrip, and plots
├── pytest.ini
└── requirements.txt
```

## Run Locally

```bash
git clone https://github.com/yanpefnsc/orbital-climate-simulator.git
cd orbital-climate-simulator
python -m venv .venv
```

Activate the virtual environment:

```powershell
# Windows PowerShell
.\.venv\Scripts\Activate.ps1
```

```bash
# macOS / Linux
source .venv/bin/activate
```

Install dependencies and launch the Streamlit dashboard:

```bash
pip install -r requirements.txt
streamlit run app.py
```

Run the standalone CLI scenario and the unit test suite (`pytest`):

```bash
python main.py
python -m pytest -v
```

## Current Limitations

- **Conceptual formulas:** Fuel burn, coverage density, and aerosol decay use simplified heuristic equations rather than atmospheric physics.
- **Stateless elapsed evaluation:** `Drone.update_state` computes remaining fuel and dispensed mass from total elapsed hours since mission start rather than discrete step-by-step integration.
- **Local database:** `orbital_climate.db` is created at runtime and excluded via `.gitignore`.

## Author

Built by [Leonardo Damaceno (`yanpefnsc`)](https://github.com/yanpefnsc).
