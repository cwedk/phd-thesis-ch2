"""Figure 2.9: significant wave height at Anasuria of the satellite experiment."""

from thesis_ch2.altimetry import altimeter_points
from thesis_ch2.io import read_locations, read_station_output, station_index
from thesis_ch2.paths import ANASURIA, OUTPUT_DIR, SATELLITE_EXPERIMENT
from thesis_ch2.style import TEXT_WIDTH_MM, figure_size, use_thesis_style
from thesis_ch2.timeseries import plot_station_timeseries

use_thesis_style()
experiment = SATELLITE_EXPERIMENT
locations = read_locations(experiment.locations)
anasuria = station_index(locations, ANASURIA)
data = read_station_output(
    experiment,
    analysis_file="northsea2d_points_fg_analysis.nc",
    forecast_file="northsea2d_points_fg_forecast.nc",
)

fig = plot_station_timeseries(
    data,
    "Hsig",
    "[m]",
    "$H_s$",
    anasuria,
    "Anasuria",
    [2, 9],
    fig_size=figure_size(TEXT_WIDTH_MM, 62),
    passover_locations=altimeter_points(locations),
)
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
fig.savefig(
    OUTPUT_DIR / "fig2_09_timeseries_satellite_experiment.pdf",
    dpi=300,
    bbox_inches="tight",
)
