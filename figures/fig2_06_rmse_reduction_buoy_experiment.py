"""Figure 2.6: reduction of the RMSE of the wave height by the EnKF, buoy experiment."""

from thesis_ch2.io import read_hs_fields
from thesis_ch2.paths import BUOY_EXPERIMENT, OUTPUT_DIR
from thesis_ch2.performance import plot_rmse_reduction
from thesis_ch2.style import use_thesis_style

use_thesis_style()
fig = plot_rmse_reduction(read_hs_fields(BUOY_EXPERIMENT))
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
fig.savefig(
    OUTPUT_DIR / "fig2_06_rmse_reduction_buoy_experiment.pdf",
    dpi=500,
    bbox_inches="tight",
)
