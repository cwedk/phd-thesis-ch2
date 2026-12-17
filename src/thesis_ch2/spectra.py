"""One-dimensional wave spectra at an output station.

Layer 5 of the package: figure-type plotting built on ``io`` and ``style``.
"""

import matplotlib.pyplot as plt
import numpy as np

from thesis_ch2.io import SpectraOutput
from thesis_ch2.paths import ENSEMBLE_SIZE
from thesis_ch2.style import COLORS, figure_size, legend_handles


def plot_spectra(
    data: SpectraOutput,
    station_index: int,
    time: np.datetime64,
    title: str,
    ensemble_time: np.datetime64 | None = None,
):
    """One-dimensional wave spectra at a station and time.

    The ensemble curves are the members at positions 1 to 62 of the
    ensemble dimension.

    Parameters
    ----------
    data : SpectraOutput
        ``energy_1d`` of the members, the EnKF mean (after and before the
        analysis), the truth and the free run.
    station_index : int
        Position of the station.
    time : numpy.datetime64
        Time of the spectra.
    title : str
        Figure title.
    ensemble_time : numpy.datetime64, optional
        Time of the member spectra, `time` if not given.

    Returns
    -------
    matplotlib.figure.Figure
        The figure.
    """
    fig, ax = plt.subplots(figsize=figure_size(100, 75))

    member_time = time if ensemble_time is None else ensemble_time
    for i in range(1, ENSEMBLE_SIZE - 1):
        member = data.ensemble.isel(ensemble=i, points=station_index).sel(
            time=member_time
        )
        ax.plot(
            member.frequency.values,
            member.values,
            color=COLORS["ensemble"],
            alpha=0.9,
        )
    for ds, color in (
        (data.analysis, COLORS["analysis"]),
        (data.forecast, COLORS["background"]),
        (data.truth, COLORS["truth"]),
        (data.free_run, COLORS["free_run"]),
    ):
        ax.plot(
            ds.frequency.values,
            ds.energy_1d.sel(time=time).isel(points=station_index),
            color=color,
            zorder=6,
        )

    ax.set_title(title)
    ax.set_xlabel("$f$ [Hz]")
    ax.set_ylabel("$E(f)$ [$m^2$/Hz] ")
    ax.set_xlim([0, 0.4])
    legend = ax.legend(handles=legend_handles())
    legend.set_frame_on(False)
    return fig
