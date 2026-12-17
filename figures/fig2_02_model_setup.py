"""Figure 2.2: model grid with the stations, bathymetry and wind field."""

import cartopy.crs as ccrs
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import BoundaryNorm, LinearSegmentedColormap

from thesis_ch2 import palette
from thesis_ch2.io import (
    read_bathymetry,
    read_locations,
    read_map_with_wind_speed,
    station_index,
)
from thesis_ch2.maps import (
    LONGITUDE_OFFSET,
    create_projection,
    marker_proxy,
    new_map_axes,
    plot_wind_barbs,
    station_marker,
    wind_speed_panel,
)
from thesis_ch2.paths import BUOY_EXPERIMENT, BUOY_VALIDATION_STATION, OUTPUT_DIR
from thesis_ch2.style import TEXT_WIDTH_MM, figure_size, use_thesis_style

WIND_TIME = np.datetime64("2022-01-31T06:00")  # time stamp of the map file
STATION_LABELS = ["North Cormorant", "Anasuria", "D151", "K13a", "Europlatform"]
# Boundary points drawn in the left panel: north-east and south-west corner.
BOUNDARY_POINTS = [(2.0, 61.5), (-3.0, 59.5)]
# Model grid: origin (deg), size (deg) and number of cells.
GRID_ORIGIN = (-3.0, 51.5)
GRID_SIZE = (13.0, 10.0)
GRID_CELLS = (26, 20)
BATHYMETRY_LEVELS = [0, 10, 20, 30, 40, 60, 80, 100, 150, 200, 250, 300, 1350]


experiment = BUOY_EXPERIMENT
locations = read_locations(experiment.locations)
assimilated_stations = locations[0:5]
validation_station = locations[station_index(locations, BUOY_VALIDATION_STATION)]
lon_bathymetry, lat_bathymetry, bathymetry = read_bathymetry(
    experiment.enkf / "depth.GRD"
)
wind = read_map_with_wind_speed(experiment.free_run / "northsea2d_fg_map.nc")

bathymetry_cmap = LinearSegmentedColormap.from_list(
    "bathymetry", ["w", "CornflowerBlue", "DarkBlue"], N=len(BATHYMETRY_LEVELS) - 1
)
bathymetry_cmap.set_over("0.7")
bathymetry_norm = BoundaryNorm(
    BATHYMETRY_LEVELS, ncolors=len(BATHYMETRY_LEVELS) - 1, clip=False
)

use_thesis_style()
plate_carree, orthographic = create_projection()
fig, axs = plt.subplots(
    1,
    3,
    figsize=figure_size(TEXT_WIDTH_MM, 64),
    subplot_kw={"projection": orthographic},
)
for ax in axs.flat:
    new_map_axes(ax, plate_carree, orthographic, label_steps=(4, 2))

# Stations, boundary points and model grid
marker_proxy(axs[0], "o", palette.ASSIMILATION, "Assimilation", plate_carree, 3)
marker_proxy(axs[0], "o", palette.VALIDATION, "Validation", plate_carree, 3)
station_marker(
    axs[0], validation_station[0], validation_station[1], "o", palette.VALIDATION, 3
)
for (lon, lat, _), label in zip(assimilated_stations, STATION_LABELS, strict=True):
    station_marker(axs[0], lon, lat, "o", palette.ASSIMILATION, 3)
    axs[0].text(
        lon + 0.1,
        lat + 0.1,
        label,
        transform=ccrs.Geodetic(),
        horizontalalignment="left",
        verticalalignment="bottom",
        zorder=6,
        fontsize=6,
    )
marker_proxy(axs[0], "v", palette.BOUNDARY, "Boundary ", plate_carree, 6)
for lon, lat in BOUNDARY_POINTS:
    station_marker(axs[0], lon, lat, "v", palette.BOUNDARY, 6)
handles, labels = axs[0].get_legend_handles_labels()
fig.legend(handles, labels, loc="lower center", ncol=3, fontsize=6)
# Invisible colorbar, so that the panel has the same width as the others
dummy = plt.cm.ScalarMappable(cmap="Greys", norm=plt.Normalize(vmin=0, vmax=1))
dummy.set_array([])
plt.colorbar(dummy, ax=axs[0], shrink=0.3).ax.set_visible(False)
axs[0].set_title("(a) Model grid")

x = np.linspace(GRID_ORIGIN[0], GRID_ORIGIN[0] + GRID_SIZE[0], GRID_CELLS[0] + 1)
y = np.linspace(GRID_ORIGIN[1], GRID_ORIGIN[1] + GRID_SIZE[1], GRID_CELLS[1] + 1)
grid_x, grid_y = np.meshgrid(x, y)
for i in range(GRID_CELLS[1] + 1):
    axs[0].plot(
        grid_x[i, :],
        grid_y[i, :],
        color="grey",
        transform=ccrs.Geodetic(),
        linewidth=0.2,
        zorder=2,
    )
for j in range(GRID_CELLS[0] + 1):
    axs[0].plot(
        grid_x[:, j],
        grid_y[:, j],
        color="grey",
        transform=ccrs.Geodetic(),
        linewidth=0.2,
        zorder=2,
    )

# Bathymetry
contours = axs[1].contourf(
    lon_bathymetry,
    lat_bathymetry,
    bathymetry,
    levels=BATHYMETRY_LEVELS,
    cmap=bathymetry_cmap,
    norm=bathymetry_norm,
    extend="both",
    zorder=1,
    transform=plate_carree,
)
colorbar = plt.colorbar(
    contours,
    ax=axs[1],
    label="depth [m]",
    ticks=BATHYMETRY_LEVELS,
    spacing="uniform",
    shrink=0.4,
)
colorbar.ax.tick_params(labelsize=6)
colorbar.ax.tick_params(width=0.5)
axs[1].set_title("(b) Bathymetry")

# Wind field
wind_speed_panel(
    axs[2],
    wind.longitude,
    wind.latitude,
    wind.windres.sel(time=WIND_TIME),
    plate_carree,
    shrink=0.4,
)
plot_wind_barbs(
    axs[2],
    wind.longitude + LONGITUDE_OFFSET,
    wind.latitude,
    wind.xwnd.sel(time=WIND_TIME),
    wind.ywnd.sel(time=WIND_TIME),
    3,
    plate_carree,
)
axs[2].set_title("(c) HARMONIE $U_{10}$")

fig.tight_layout(rect=(0, 0.1, 1, 1))
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
fig.savefig(OUTPUT_DIR / "fig2_02_model_setup.pdf", dpi=300, bbox_inches="tight")
