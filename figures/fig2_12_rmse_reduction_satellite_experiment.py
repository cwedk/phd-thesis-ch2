"""Figure 2.12: reduction of the RMSE of the wave height by the EnKF, satellite experiment."""

from thesis_ch2.io import read_hs_fields
from thesis_ch2.paths import OUTPUT_DIR, SATELLITE_EXPERIMENT
from thesis_ch2.performance import plot_rmse_reduction
from thesis_ch2.style import use_thesis_style

use_thesis_style()
fig = plot_rmse_reduction(read_hs_fields(SATELLITE_EXPERIMENT))
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
fig.savefig(
    OUTPUT_DIR / "fig2_12_rmse_reduction_satellite_experiment.pdf",
    dpi=500,
    bbox_inches="tight",
)
