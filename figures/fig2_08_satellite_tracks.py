"""Figure 2.8: altimeter tracks around the experiment period, with the tracks of 2022-01-31 coloured by Hs."""

from datetime import datetime

import numpy as np

from thesis_ch2 import palette
from thesis_ch2.io import read_altimeter_tracks
from thesis_ch2.maps import (
    LONGITUDE_OFFSET,
    add_colorbar,
    hide_outer_labels,
    mark_anasuria,
    new_map_figure,
)
from thesis_ch2.paths import ALTIMETRY_DIR, OUTPUT_DIR
from thesis_ch2.style import use_thesis_style

DAY = datetime(2022, 1, 31)
PERIOD = (datetime(2022, 1, 27, 9, 0), datetime(2022, 2, 2, 21, 0))
# lon_min, lon_max, lat_min, lat_max (deg)
EXTENT = [-3.0, 10, 51.5, 61.5]
# Subfolder and file name pattern of each satellite
SATELLITES = {
    "altika": ("al/", "*global_vavh_l3_rt_al_"),
    "jason3": ("jason3/", "*global_vavh_l3_rt_j3_"),
    "sentinel3a": ("sentinel3a/", "*global_vavh_l3_rt_s3a_"),
    "sentinel3b": ("sentinel3b/", "*global_vavh_l3_rt_s3b_"),
    "saral": ("sa/", "*global_vavh_l3_rt_sa_"),
    "cryosat": ("c2/", "*global_vavh_l3_rt_c2_"),
    "cfosat": ("cfo/", "*global_vavh_l3_rt_cfo_"),
    "haiyang2b": ("h2b/", "*global_vavh_l3_rt_h2b_"),
}
VALIDATION_STATION = (0.785556, 57.260556)  # Anasuria (deg east, deg north)
VMIN, VMAX = 2, 10

# Altimeter data of all satellites within the period and the model domain
tracks = read_altimeter_tracks(ALTIMETRY_DIR, SATELLITES, PERIOD, EXTENT)
tracks_of_day = tracks.where((tracks["time"].dt.date == DAY.date()), drop=True)

use_thesis_style()
fig, ax, gl, plate_carree = new_map_figure()

for _, group in tracks.groupby("satellite_type"):
    ax.scatter(
        group["longitude"] + LONGITUDE_OFFSET,
        group["latitude"],
        c="gray",
        s=1,
        transform=plate_carree,
        alpha=0.5,
        zorder=10,
        label="All tracks",
    )
for _, group in tracks_of_day.groupby("satellite_type"):
    points = ax.scatter(
        group["longitude"] + LONGITUDE_OFFSET,
        group["latitude"],
        c=group.VAVH,
        cmap=palette.SEA,
        vmin=VMIN,
        vmax=VMAX,
        s=2,
        transform=plate_carree,
        zorder=11,
    )
station = mark_anasuria(ax, *VALIDATION_STATION, size=8, zorder=11)
fig.canvas.draw()
hide_outer_labels(gl)

colorbar = add_colorbar(points, ax, np.linspace(VMIN, VMAX, 11), "$H_s$ [m]")
colorbar.ax.tick_params(labelsize=6, width=0.5)
ax.set_title("Altimetry tracks during 2022-01-31", fontsize=6)
ax.legend(
    handles=[station],
    loc="lower right",
    bbox_to_anchor=(0.95, 0.05),
    handletextpad=0.05,
)
fig.tight_layout()
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
fig.savefig(OUTPUT_DIR / "fig2_08_satellite_tracks.pdf", bbox_inches="tight", dpi=500)
