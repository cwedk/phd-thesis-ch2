"""Figure 2.14: RMSE of the EnKF analysis and ensemble spread of Hs over time, satellite experiment."""

import matplotlib.pyplot as plt
import numpy as np
import xarray as xr

from thesis_ch2 import palette
from thesis_ch2.altimetry import altimeter_points, unique_pass_hours
from thesis_ch2.io import read_hs_ensemble, read_locations
from thesis_ch2.paths import OUTPUT_DIR, SATELLITE_EXPERIMENT
from thesis_ch2.style import (
    TEXT_WIDTH_MM,
    figure_size,
    format_time_ticks,
    use_thesis_style,
)

experiment = SATELLITE_EXPERIMENT
hs_analysis, hs_truth, spread = read_hs_ensemble(experiment)

pass_hours = unique_pass_hours(altimeter_points(read_locations(experiment.locations)))
rmse = np.sqrt(((hs_analysis - hs_truth) ** 2).mean(dim=["latitude", "longitude"]))
spread = spread.mean(dim=["latitude", "longitude"])
rmse, spread = xr.align(rmse, spread)

use_thesis_style()
fig, ax = plt.subplots(figsize=figure_size(TEXT_WIDTH_MM, 55))
ax.plot(rmse.time, rmse, label="RMSE", color=palette.ANALYSIS_LINE)
ax.set_xlabel("Time [H]")
ax.plot(spread.time, spread, label=r"Ensemble $\sigma$", color=palette.BACKGROUND_LINE)
ax.set_ylabel("[m]")
for i, hour in enumerate(pass_hours):
    ax.axvline(
        x=hour,
        color="gray",
        linestyle="--",
        linewidth=0.5,
        label="Satellite" if i == 0 else None,
    )
format_time_ticks(ax)
ax.set_xlim([rmse.time.values[0], rmse.time.values[-1]])
fig.legend(loc="upper right", bbox_to_anchor=(0.98, 0.95))
fig.tight_layout()
ax.set_title("RMSE and Ensemble Spread")

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
fig.savefig(
    OUTPUT_DIR / "fig2_14_rmse_spread_timeseries.pdf", bbox_inches="tight", dpi=300
)
