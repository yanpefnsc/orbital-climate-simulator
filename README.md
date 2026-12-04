# Orbital Climate Simulator

> An interactive mission-control dashboard and CLI simulation for exploring the operational trade-offs of a conceptual Solar Radiation Management (SRM) drone fleet.

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-dashboard-FF4B4B?logo=streamlit&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-mission%20data-003B57?logo=sqlite&logoColor=white)

## Dashboard Preview

![Orbital Climate Simulator dashboard](dashboard-preview.png)

## Why This Project?

Climate interventions are often discussed at a global scale, but their execution is an operations problem: **how large is the coverage area, how many units stay active, how does fuel burn limit deployment, and how does aerosol half-life affect attenuation over time?**

**Orbital Climate Simulator** turns those questions into an inspectable operational simulation with SQLite persistence and a Streamlit telemetry interface.

> **Disclaimer:** This is an educational, conceptual simulator—not a physical atmospheric model and not a recommendation for real-world geoengineering.

## Implemented Features

- Regional operating profiles (`Atacama`, `Brazil`, `Chile`, `USA`, `Canada`, `Mexico`, `Argentina`, `Colombia`, `Peru`, plus `default` fallback) adjusting baseline irradiance, wind speed factor, and aerosol half-life.
- Deterministic 2D fleet grid deployment (`5` to `100` simulated drones) with per-unit fuel burn, particle dispensing, and operational status (`NOMINAL`, `LOW_FUEL`, `DEPLETED`).
- Real-time 24-hour irradiance attenuation timeline derived from the simulation model without mutating active fleet state.
- SQLite persistence (`missions` and `telemetry` tables with foreign-key constraints) created locally at runtime (`orbital_climate.db`).
- Fleet refueling cycle, interactive telemetry table, and CSV export in the Streamlit UI.
- Standalone CLI scenario runner (`main.py`).

## Technology

| Layer | Tools |
| --- | --- |
| Interface | Streamlit |
| Visualization | Matplotlib |
| Numerical & data handling | NumPy, pandas |
| Persistence | SQLite (`sqlite3`) |
| Testing & CI | pytest, GitHub Actions |

## Architecture

```text
orbital-climate-simulator/
├── app.py                   # Streamlit mission-control dashboard
├── main.py                  # Standalone CLI mission runner
├── src/
│   ├── drone.py             # Drone state, fuel burn, and particle dispensing
│   ├── simulator.py         # Regional profiles, fleet grid, and attenuation model
│   ├── database.py          # SQLite schema and mission/telemetry persistence
│   └── visualizer.py        # Matplotlib figures for spatial mesh and timeline
├── tests/
│   └── test_simulator.py    # Unit tests for simulation, persistence, and charts
└── requirements.txt
```

## Run Locally

```bash
git clone https://github.com/yanpefnsc/orbital-climate-simulator.git
cd orbital-climate-simulator
python -m venv .venv
```

Activate the environment:

```powershell
# Windows PowerShell
.\.venv\Scripts\Activate.ps1
```

```bash
# macOS / Linux
source .venv/bin/activate
```

Install dependencies and launch the dashboard:

```bash
pip install -r requirements.txt
streamlit run app.py
```

Or run the CLI scenario and unit tests:

```bash
python main.py
python -m pytest -v
```

## Current Limitations

- **Conceptual formulas:** Fuel burn, coverage density, and aerosol decay use simplified heuristic equations rather than atmospheric physics.
- **Stateless time evaluation:** `Drone.update_state` computes fuel and dispensed mass from total elapsed hours since mission start rather than discrete event stepping.
- **Local database:** `orbital_climate.db` is generated locally at runtime and excluded from version control.

## Author

Built by [Leonardo Damaceno (`yanpefnsc`)](https://github.com/yanpefnsc).
