"""Figure 2.3: time series at the validation station of the buoy experiment.

Panels: significant wave height, mean wave period Tm01, mean wave direction and
wind speed. The dashed line marks the time of figure 2.4.
"""

from datetime import datetime

from thesis_ch2.io import read_locations, read_station_output, station_index
from thesis_ch2.paths import BUOY_EXPERIMENT, BUOY_VALIDATION_STATION, OUTPUT_DIR
from thesis_ch2.style import TEXT_WIDTH_MM, figure_size, use_thesis_style
from thesis_ch2.timeseries import plot_station_panels

FIGURE_4_TIME = datetime(2022, 1, 29, 20)
# Variable in the point files, unit, axis label and y-axis limits of each panel.
PANELS = [
    ("Hsig", "[m]", "$H_s$", [2, 9]),
    ("Tm01", "[s]", "$T_{m_{01}}$", [5, 13]),
    ("Dir", "[$^\\circ$]", "$\\theta$", [240, 360]),
    ("windres", "[m/s]", "$|U_{10}|$", [0, 35]),
]

use_thesis_style()
experiment = BUOY_EXPERIMENT
data = read_station_output(
    experiment,
    analysis_file="northsea2d_points_analysis_fg.nc",
    forecast_file="northsea2d_points_forecast_fg.nc",
)
station = station_index(read_locations(experiment.locations), BUOY_VALIDATION_STATION)

fig = plot_station_panels(
    data, PANELS, station, FIGURE_4_TIME, figure_size(TEXT_WIDTH_MM, 137)
)
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
fig.savefig(
    OUTPUT_DIR / "fig2_03_timeseries_buoy_experiment.pdf", dpi=300, bbox_inches="tight"
)
