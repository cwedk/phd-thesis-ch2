"""Figure 2.10: one-dimensional wave spectra at Anasuria in the satellite experiment.

The member spectra are those of the following hour, as in the published figure.
"""

import numpy as np

from thesis_ch2.io import read_locations, read_spectra_output, station_index
from thesis_ch2.paths import ANASURIA, OUTPUT_DIR, SATELLITE_EXPERIMENT
from thesis_ch2.spectra import plot_spectra
from thesis_ch2.style import use_thesis_style

TIME = np.datetime64("2022-01-31T07:00")
# Time of the member spectra in the published figure
ENSEMBLE_TIME = np.datetime64("2022-01-31T08:00")

use_thesis_style()
experiment = SATELLITE_EXPERIMENT
data = read_spectra_output(experiment)
anasuria = station_index(read_locations(experiment.locations), ANASURIA)

fig = plot_spectra(
    data,
    anasuria,
    TIME,
    f"$E(f)$ at Anasuria {np.datetime_as_string(TIME, unit='h')}",
    ensemble_time=ENSEMBLE_TIME,
)
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
fig.savefig(
    OUTPUT_DIR / "fig2_10_spectra_satellite_experiment.pdf",
    dpi=300,
    bbox_inches="tight",
)
