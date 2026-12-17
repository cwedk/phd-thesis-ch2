"""Figure 2.13: significant wave height of the free run and the EnKF against the truth, satellite experiment."""

from thesis_ch2.io import read_hs_fields
from thesis_ch2.paths import OUTPUT_DIR, SATELLITE_EXPERIMENT
from thesis_ch2.performance import plot_scatter
from thesis_ch2.style import use_thesis_style

use_thesis_style()
fig = plot_scatter(read_hs_fields(SATELLITE_EXPERIMENT))
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
fig.savefig(
    OUTPUT_DIR / "fig2_13_scatter_satellite_experiment.pdf",
    dpi=500,
    bbox_inches="tight",
)
