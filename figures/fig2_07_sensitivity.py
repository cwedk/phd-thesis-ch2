"""Figure 2.7: RMSE of the EnKF for varied settings of the buoy experiment.

Each panel varies one setting. The dashed line marks the value of that setting
in the other experiments. The legend is in the empty ninth cell.
"""

import matplotlib.dates as mdates
import matplotlib.pyplot as plt

from thesis_ch2.io import read_scores
from thesis_ch2.paths import OUTPUT_DIR, SENSITIVITY_DIR
from thesis_ch2.style import TEXT_WIDTH_MM, figure_size, use_thesis_style

COMPUTATIONAL_SPEED = "Computation time"
# Scores of each setting: file, x label, title, value of the setting kept in the other experiments
PANELS = [
    ("rmse_list_enssize.csv", "Ensemble size", "Ensemble size", 64),
    ("rmse_list_analtimes.csv", "Analysis frequency [H]", "Analysis frequency", 6),
    (
        "rmse_list_analtimes_comptimes.csv",
        "Analysis frequency [H]",
        COMPUTATIONAL_SPEED,
        6,
    ),
    (
        "rmse_list_obsdensity.csv",
        "Observation frequency [H]",
        "Observation frequency",
        1,
    ),
    (
        "rmse_list_stdobs.csv",
        "Observation $\\sigma$ [m]",
        "Observation uncertainty",
        0.2,
    ),
    ("rmse_list_hcs.csv", "Length scale [km]", "Wind length scale", 500),
    ("rmse_list_tcs.csv", "Time scale [H]", "Wind time scale", 15),
    ("rmse_list_stdwind.csv", "Wind $\\sigma$ [m/s]", "Wind uncertainty", 2),
]

use_thesis_style()
fig, axs = plt.subplots(3, 3, figsize=figure_size(TEXT_WIDTH_MM, 120))
for ax, letter, (filename, xlabel, title, setting) in zip(
    axs.flatten(), "abcdefgh", PANELS, strict=False
):
    scores = read_scores(SENSITIVITY_DIR / filename)
    xvalues = scores["xvalues"]
    ax.plot(
        xvalues,
        scores["enkf_rmse_truth_val_list"],
        label="EnKF",
        color="k",
        marker="o",
        markersize=3,
        linewidth=0.4,
    )
    if title != COMPUTATIONAL_SPEED:
        model_rmse = scores["model_rmse_truth_val_list"][-1]
        ax.plot(
            [xvalues[0], xvalues[-1]],
            [model_rmse, model_rmse],
            label="Model",
            color="k",
            linestyle="-.",
            linewidth=0.5,
        )
    ax.axvline(
        x=setting,
        color="grey",
        linestyle="--",
        linewidth=0.8,
        label="Constant setting",
    )

    ax.set_title(f"({letter}) {title}")
    ax.set_xlabel(xlabel)
    ax.grid(color="0.85", linewidth=0.4)
    if title == COMPUTATIONAL_SPEED:
        ax.yaxis.set_major_formatter(mdates.DateFormatter("%H:%M"))
        ax.yaxis.set_major_locator(mdates.HourLocator(interval=1))
        ax.set_ylabel("Wall-clock time [HH:MM]")
        ax.text(
            0.95,
            0.95,
            "N = 64",
            transform=ax.transAxes,
            horizontalalignment="right",
            verticalalignment="top",
        )
    else:
        ax.set_ylabel("RMSE [m]")
        ax.set_ylim(0.0, 0.55)

handles, labels = axs[0, 0].get_legend_handles_labels()
axs[2, 2].axis("off")
axs[2, 2].legend(handles, labels, loc="center")

fig.tight_layout()
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
fig.savefig(OUTPUT_DIR / "fig2_07_sensitivity.pdf", dpi=300, bbox_inches="tight")
