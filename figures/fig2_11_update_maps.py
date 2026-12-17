"""Figure 2.11: background, update and error reduction of wind speed and Hs, satellite experiment, 2022-01-31 07:00 UTC."""

from datetime import datetime

import cartopy.crs as ccrs
import matplotlib.pyplot as plt
import numpy as np

from thesis_ch2 import palette
from thesis_ch2.altimetry import altimeter_indices, pass_hour, track_labels
from thesis_ch2.io import (
    read_analysis_background,
    read_locations,
    read_map_with_wind_speed,
    read_points_unique_times,
    read_wind_analysis_background,
    station_index,
)
from thesis_ch2.maps import (
    LONGITUDE_OFFSET,
    contour_panel,
    create_projection,
    mark_anasuria,
    new_map_axes,
    plot_wave_direction,
    plot_wind_barbs,
    scatter_values,
    wind_speed_panel,
)
from thesis_ch2.paths import ANASURIA, OUTPUT_DIR, SATELLITE_EXPERIMENT
from thesis_ch2.style import TEXT_WIDTH_MM, figure_size, use_thesis_style

TIME = datetime(2022, 1, 31, 7)
# The wind map files are stamped one output step late: their analysis updates
# appear one hour after those of the wave maps. Stamp 08:00 holds the wind of
# the 07:00 analysis.
WIND_TIME = datetime(2022, 1, 31, 8)

experiment = SATELLITE_EXPERIMENT
enkf = experiment.enkf

# Maps of the ensemble mean
analysis, forecast = read_analysis_background(
    enkf / "northsea2d_fg_map_analysis.nc", enkf / "northsea2d_fg_map_forecast.nc"
)
wind_analysis, wind_forecast = read_wind_analysis_background(enkf)
truth = read_map_with_wind_speed(experiment.truth / "northsea2d_fg_map.nc")

update_hs = analysis.hs - forecast.hs
update_wind = wind_analysis.windres - wind_forecast.windres
error_hs_enkf = np.abs(truth.hs - analysis.hs)
error_hs_model = np.abs(truth.hs - forecast.hs)
error_wind_enkf = np.abs(truth.windres - wind_analysis.windres)
error_wind_model = np.abs(truth.windres - wind_forecast.windres)

# Altimeter observations and innovations at the output points
points = {
    "forecast": read_points_unique_times(enkf / "northsea2d_points_fg_forecast.nc"),
    "observations": read_points_unique_times(
        experiment.truth / "northsea2d_points_fg_analysis.nc"
    ),
}
observation_hs = points["observations"].Hsig
innovation_hs = observation_hs - points["forecast"].Hsig
locations = read_locations(experiment.locations)
anasuria = locations[station_index(locations, ANASURIA)]

# Altimeter points of the analysis time
selected = []
innovations = []
observations = []
for index in altimeter_indices(locations):
    location = locations[index]
    hour = pass_hour(location[2])
    if hour == TIME:
        selected.append(location)
        time = np.datetime64(hour)
        innovations.append(innovation_hs.isel(Station=index).sel(Time=time))
        observations.append(observation_hs.isel(Station=index).sel(Time=time).values)
selected_lons = [float(location[0]) for location in selected]
selected_lats = [float(location[1]) for location in selected]
track_info = track_labels(selected)

# Colormaps
cmap_hs = palette.SEA
cmap_hs_update = palette.DIFF
cmap_wind_update = palette.DIFF_2
cmap_hs_error = palette.DIFF
cmap_wind_error = palette.DIFF_2

use_thesis_style()
plate_carree, orthographic = create_projection()
fig, axs = plt.subplots(
    2,
    3,
    figsize=figure_size(TEXT_WIDTH_MM, 118),
    subplot_kw={"projection": orthographic},
)
for ax in axs.flat:
    new_map_axes(ax, plate_carree, orthographic, label_steps=(4, 2))
fig.subplots_adjust(
    left=0.03, right=0.97, bottom=0.03, top=0.93, wspace=0.4, hspace=0.2
)

lon = analysis.longitude + LONGITUDE_OFFSET
lat = analysis.latitude

# Wind background
wind_speed_panel(
    axs[0, 0],
    wind_forecast.longitude,
    wind_forecast.latitude,
    wind_forecast.windres.sel(time=WIND_TIME),
    plate_carree,
)
plot_wind_barbs(
    axs[0, 0],
    lon,
    lat,
    wind_forecast.u.sel(time=WIND_TIME),
    wind_forecast.v.sel(time=WIND_TIME),
    3,
    plate_carree,
)
axs[0, 0].set_title("(a) Background $U_{10}$")

# Wind update
contour_panel(
    axs[0, 1],
    wind_analysis.longitude,
    wind_analysis.latitude,
    update_wind.sel(time=WIND_TIME),
    np.arange(-3, 3, 0.1),
    cmap_wind_update,
    -3,
    3,
    np.linspace(-3, 3, 7),
    "[m/s]",
    plate_carree,
)
plot_wind_barbs(
    axs[0, 1],
    update_wind.longitude + LONGITUDE_OFFSET,
    update_wind.latitude,
    wind_analysis.u.sel(time=WIND_TIME),
    wind_analysis.v.sel(time=WIND_TIME),
    3,
    plate_carree,
)
axs[0, 1].set_title("(b) Update $U_{10}$")

# Wind error reduction
contour_panel(
    axs[0, 2],
    analysis.longitude,
    analysis.latitude,
    error_wind_model.sel(time=WIND_TIME) - error_wind_enkf.sel(time=WIND_TIME),
    np.arange(-1.5, 1.5, 0.05),
    cmap_wind_error,
    -1.5,
    1.5,
    np.linspace(-1.5, 1.5, 7),
    "[m/s]",
    plate_carree,
)
axs[0, 2].set_title("(c) Error reduction $U_{10}$")

# Hs background, with the altimeter observations
contour_panel(
    axs[1, 0],
    analysis.longitude,
    analysis.latitude,
    forecast.hs.sel(time=TIME),
    np.arange(0, 6.0, 0.2),
    cmap_hs,
    0,
    6,
    np.linspace(0, 6, 7),
    "[m]",
    plate_carree,
)
plot_wave_direction(
    axs[1, 0],
    analysis.longitude,
    analysis.latitude,
    forecast.theta0.sel(time=TIME),
    2,
    plate_carree,
)
observed = scatter_values(
    axs[1, 0], selected_lons, selected_lats, observations, cmap_hs, 0, 6
)
axs[1, 0].legend(handles=[observed], loc="lower right", handletextpad=0.05)
axs[1, 0].set_title("(d) Background $H_s$")

# Hs update, with the innovations
contour_panel(
    axs[1, 1],
    analysis.longitude,
    analysis.latitude,
    update_hs.sel(time=TIME),
    np.arange(-0.2, 0.2, 0.01),
    cmap_hs_update,
    -0.2,
    0.2,
    np.linspace(-0.2, 0.2, 5),
    "[m]",
    plate_carree,
)
innovation = scatter_values(
    axs[1, 1],
    selected_lons,
    selected_lats,
    innovations,
    cmap_hs_update,
    -0.2,
    0.2,
    label="Innovation",
)
for info in track_info.values():
    axs[1, 1].text(
        info["middle_point"][0] - 1,
        info["middle_point"][1] - 2,
        "Haiyang-2B",
        transform=ccrs.Geodetic(),
        fontsize=6,
        rotation=info["angle"],
        zorder=1,
    )
station = mark_anasuria(axs[1, 1], *anasuria[:2])
axs[1, 1].set_title("(e) Update $H_s$")
axs[1, 1].legend(handles=[innovation, station], loc="lower right", handletextpad=0.05)

# Hs error reduction
contour_panel(
    axs[1, 2],
    analysis.longitude,
    analysis.latitude,
    error_hs_model.sel(time=TIME) - error_hs_enkf.sel(time=TIME),
    np.arange(-0.5, 0.5, 0.05),
    cmap_hs_error,
    -0.55,
    0.55,
    np.linspace(-0.5, 0.5, 5),
    "[m]",
    plate_carree,
)
station = mark_anasuria(axs[1, 2], *anasuria[:2])
axs[1, 2].legend(handles=[station], loc="lower right", handletextpad=0.05)
axs[1, 2].set_title("(f) Error reduction $H_s$")

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
fig.savefig(OUTPUT_DIR / "fig2_11_update_maps.pdf", dpi=300)
