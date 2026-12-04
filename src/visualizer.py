from __future__ import annotations

from typing import Sequence

from matplotlib.figure import Figure
from matplotlib.patches import Circle
import matplotlib.pyplot as plt

from src.drone import Drone

STATUS_COLORS = {
    "NOMINAL": "#00ffcc",
    "LOW_FUEL": "#ffcc00",
    "DEPLETED": "#ff3366",
}


class SimulationVisualizer:
    """Builds Matplotlib figures for fleet deployment and irradiance attenuation."""

    @staticmethod
    def plot_drone_positions(drones: Sequence[Drone], region_label: str) -> Figure:
        x_coords = [float(d.position[0]) for d in drones]
        y_coords = [float(d.position[1]) for d in drones]
        colors = [STATUS_COLORS.get(d.status, "#00ffcc") for d in drones]

        fig, ax = plt.subplots(figsize=(5, 3.8))
        fig.patch.set_facecolor("#0e1117")
        ax.set_facecolor("#0e1117")

        for x, y in zip(x_coords, y_coords):
            ax.add_patch(Circle((x, y), radius=2.0, color="cyan", alpha=0.15, zorder=1))

        ax.scatter(x_coords, y_coords, color=colors, edgecolors="#ffffff", linewidths=0.8, s=45, zorder=3)
        ax.set_title(f"2D Mesh Grid ({region_label.title()})", color="#ffffff", fontsize=10)
        ax.tick_params(colors="#a0a0a0", labelsize=8)
        ax.grid(True, linestyle=":", alpha=0.3, color="#444444")
        fig.tight_layout()
        return fig

    @staticmethod
    def plot_irradiance_timeline(
        hours_timeline: Sequence[float],
        irradiance_curve: Sequence[float],
        target_irradiance: float,
        elapsed_hours: float,
    ) -> Figure:
        fig, ax = plt.subplots(figsize=(5, 3.8))
        fig.patch.set_facecolor("#0e1117")
        ax.set_facecolor("#0e1117")

        ax.plot(hours_timeline, irradiance_curve, color="#ff9900", linewidth=2, label="Simulated Irradiance")
        ax.axhline(y=target_irradiance, color="#ff3366", linestyle="--", label="Target")
        ax.axvline(x=elapsed_hours, color="#00d2ff", linestyle=":", label="Current Hour")

        ax.set_title("Irradiance Attenuation Timeline", color="#ffffff", fontsize=10)
        ax.set_xlabel("Mission Time (Hours)", color="#a0a0a0", fontsize=8)
        ax.set_ylabel("Irradiance (W/m²)", color="#a0a0a0", fontsize=8)
        ax.tick_params(colors="#a0a0a0", labelsize=8)
        ax.grid(True, linestyle=":", alpha=0.3, color="#444444")
        ax.legend(fontsize=7, facecolor="#161b22", edgecolor="#30363d")
        fig.tight_layout()
        return fig
