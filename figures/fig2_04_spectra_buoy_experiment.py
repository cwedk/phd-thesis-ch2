"""Figure 2.4: one-dimensional wave spectra at the validation station of the buoy experiment."""

import numpy as np

from thesis_ch2.io import read_locations, read_spectra_output, station_index
from thesis_ch2.paths import BUOY_EXPERIMENT, BUOY_VALIDATION_STATION, OUTPUT_DIR
from thesis_ch2.spectra import plot_spectra
from thesis_ch2.style import use_thesis_style

TIME = np.datetime64("2022-01-29T20:00")

use_thesis_style()
experiment = BUOY_EXPERIMENT
data = read_spectra_output(experiment)
locations = read_locations(experiment.locations)
station = station_index(locations, BUOY_VALIDATION_STATION)

fig = plot_spectra(
    data,
    station,
    TIME,
    f"$E(f)$ at {locations[station][2]} {np.datetime_as_string(TIME, unit='h')}",
)
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
fig.savefig(
    OUTPUT_DIR / "fig2_04_spectra_buoy_experiment.pdf", dpi=300, bbox_inches="tight"
)
