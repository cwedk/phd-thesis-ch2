"""Scatter plot and RMSE reduction map of the significant wave height.

Layer 5 of the package: figure-type plotting of the scores of ``metrics`` for the
fields of ``io.HsFields``.
"""

import matplotlib.gridspec as gridspec
import matplotlib.pyplot as plt
import numpy as np

from thesis_ch2 import palette
from thesis_ch2.io import HsFields
from thesis_ch2.maps import (
    LONGITUDE_OFFSET,
    add_colorbar,
    hide_outer_labels,
    new_map_figure,
)
from thesis_ch2.metrics import rmse_reduction, scatter_points
from thesis_ch2.style import TEXT_WIDTH_MM, figure_size


def plot_scatter(fields: HsFields):
    """Scatter plots of the free run and of the EnKF analysis against the truth.

    Parameters
    ----------
    fields : HsFields
        Wave height maps of the experiment.

    Returns
    -------
    matplotlib.figure.Figure
        The figure.
    """
    fig = plt.figure(figsize=figure_size(TEXT_WIDTH_MM, 51))
    grid = gridspec.GridSpec(1, 2, width_ratios=[1, 1], wspace=0.3)
    limit = 11
    panels = (
        ("Model", fields.truth_vs_free_run, fields.free_run),
        ("EnKF", fields.truth_vs_analysis, fields.analysis),
    )
    axes = []
    for index, (name, truth, model) in enumerate(panels):
        truth, model, density, (rmse, si, bias, r) = scatter_points(truth, model)
        ax = fig.add_subplot(grid[index])
        points = ax.scatter(
            truth, model, c=density, s=10, cmap=palette.DENSITY, zorder=2, vmax=1
        )
        fig.colorbar(points, ax=ax, label="Density")
        ax.set_xlabel("Truth $H_s$ [m]")
        ax.set_ylabel(f"{name} $H_s$ [m]")
        ax.set_title(f"({'ab'[index]}) {name}")
        ax.text(
            0.05,
            0.95,
            f"RMSE: {rmse:.2f}\nScatter Index: {si:.2f}\nBias: {bias:.2f}\nR: {r:.2f}",
            transform=ax.transAxes,
            fontsize=6,
            verticalalignment="top",
        )
        ax.plot([0, limit], [0, limit], "k", lw=1, zorder=6)
        ax.set_xlim(0, limit)
        ax.set_ylim(0, limit)
        axes.append(ax)
    for ax in axes:
        ax.set_aspect("equal", "box")
    fig.tight_layout()
    return fig


def plot_rmse_reduction(fields: HsFields):
    """Map of the reduction of the RMSE over time by the EnKF relative to the free run.

    Parameters
    ----------
    fields : HsFields
        Wave height maps of the experiment.

    Returns
    -------
    matplotlib.figure.Figure
        The figure.
    """
    reduction = rmse_reduction(fields.truth, fields.analysis, fields.free_run)

    fig, ax, gl, plate_carree = new_map_figure()

    levels = np.arange(-100, 100, 10)
    longitude = reduction.longitude + LONGITUDE_OFFSET
    latitude = reduction.latitude
    filled = ax.contourf(
        longitude,
        latitude,
        reduction,
        levels=levels,
        cmap=palette.SCORE.reversed(),
        vmin=-100,
        vmax=100,
        extend="both",
        transform=plate_carree,
    )
    lines = ax.contour(
        longitude,
        latitude,
        reduction,
        levels=levels,
        colors="black",
        linewidths=0.3,
        transform=plate_carree,
        zorder=11,
    )
    ax.clabel(
        lines, inline=True, inline_spacing=10, fontsize=4, zorder=11, fmt="%.0f%%"
    )
    add_colorbar(
        filled, ax, np.linspace(-100, 100, 11), "Percentage RMSE Reduction [%]"
    )
    fig.canvas.draw()
    hide_outer_labels(gl)
    ax.set_title("RMSE Reduction Model-EnKF $H_s$")
    return fig
