"""Time series at the output stations.

Layer 5 of the package: figure-type plotting built on ``io``, ``altimetry`` and
``style``.
"""

from datetime import datetime

import matplotlib.pyplot as plt
import xarray as xr

from thesis_ch2.altimetry import unique_pass_hours
from thesis_ch2.io import StationOutput, wind_speed
from thesis_ch2.style import COLORS, format_time_ticks, legend_handles

# Pass hour drawn in the marking colour: the Haiyang-2B pass of 2022-01-31 07:12 UTC,
# the analysis time of figure 2.11.
HIGHLIGHTED_PASS_HOUR = datetime(2022, 1, 31, 7)
# Dashed line of a marked time, dark grey
MARK_COLOR = "0.35"


def draw_passover_times(ax, locations) -> None:
    """Draw a vertical line at every hour with altimeter points.

    Parameters
    ----------
    ax : matplotlib.axes.Axes
        Time axis.
    locations : list of tuple
        Altimeter output points (longitude, latitude, name).
    """
    for hour in unique_pass_hours(locations):
        if hour == HIGHLIGHTED_PASS_HOUR:
            ax.axvline(x=hour, color=MARK_COLOR, linestyle="--", linewidth=1)
        else:
            ax.axvline(x=hour, color="gray", linestyle="--", linewidth=0.5)


def _variable(ds: xr.Dataset, name: str) -> xr.DataArray:
    """Variable of a point file, the wind speed for ``windres``."""
    return wind_speed(ds) if name == "windres" else ds[name]


def _plot_series(ax, data: StationOutput, variable: str, station_index: int) -> None:
    """Draw the members, the analysis, the truth, the free run and the background."""
    for member in data.ensemble:
        series = _variable(member, variable)[:, station_index]
        ax.plot(
            series.isel(Time=slice(0, -1)).Time,
            series.isel(Time=slice(0, -1)).values,
            color=COLORS["ensemble"],
            alpha=0.9,
        )
    for ds, color, zorder in (
        (data.analysis, COLORS["analysis"], 4),
        (data.truth, COLORS["truth"], 3),
        (data.free_run, COLORS["free_run"], 3),
        (data.forecast, COLORS["background"], 2),
    ):
        ax.plot(
            ds.Time,
            ds[variable][:, station_index].values,
            color=color,
            alpha=1,
            zorder=zorder,
        )


def _format_time_axis(ax, data: StationOutput) -> None:
    """Dates and six-hourly ticks on the time axis, limited to the analysis times."""
    ax.set_xlim(
        data.analysis.Time.isel(Time=1).values, data.analysis.Time.isel(Time=-1).values
    )
    format_time_ticks(ax)


def plot_station_timeseries(
    data: StationOutput,
    variable: str,
    unit: str,
    label: str,
    station_index: int,
    station_name: str,
    ylim: list[float],
    fig_size: tuple[float, float],
    passover_locations=None,
):
    """Time series of a variable at one station: ensemble, EnKF, truth and model.

    The members are drawn without the last time step. The time axis runs from
    the second to the last time of the analysis.

    Parameters
    ----------
    data : StationOutput
        Point output of the experiment.
    variable : str
        Variable in the point files (``windres`` is the wind speed).
    unit : str
        Unit in brackets for the axis label.
    label : str
        Variable name for the axis label and title.
    station_index : int
        Position of the station in the point files.
    station_name : str
        Name for the title.
    ylim : list of float
        Limits of the y-axis.
    fig_size : tuple of float
        Figure size (inch).
    passover_locations : list of tuple, optional
        Altimeter output points; their pass hours are drawn as vertical lines.

    Returns
    -------
    matplotlib.figure.Figure
        The figure.
    """
    fig, ax = plt.subplots(figsize=fig_size)
    _plot_series(ax, data, variable, station_index)
    if passover_locations is not None:
        draw_passover_times(ax, passover_locations)

    ax.set_xlabel("Time [H]")
    ax.set_ylabel(label + unit)
    ax.set_title(f"{label} at {station_name}")
    ax.set_ylim(ylim[0], ylim[1])
    _format_time_axis(ax, data)
    fig.tight_layout()

    legend = ax.legend(
        handles=legend_handles(passover_locations is not None),
        fontsize=6,
        loc="upper left",
    )
    legend.set_frame_on(False)
    return fig


def plot_station_panels(
    data: StationOutput,
    panels: list[tuple[str, str, str, list[float]]],
    station_index: int,
    marked_time: datetime,
    fig_size: tuple[float, float],
):
    """Time series of several variables at one station in stacked panels.

    The panels share the time axis and the legend. Each shows the ensemble, the
    EnKF analysis and background, the truth and the model, as
    `plot_station_timeseries`.

    Parameters
    ----------
    data : StationOutput
        Point output of the experiment.
    panels : list of tuple
        (variable, unit in brackets, label, y-axis limits) of each panel,
        from top to bottom. ``windres`` is the wind speed.
    station_index : int
        Position of the station in the point files.
    marked_time : datetime.datetime
        Time drawn as a dashed line in every panel.
    fig_size : tuple of float
        Figure size (inch).

    Returns
    -------
    matplotlib.figure.Figure
        The figure.
    """
    fig, axes = plt.subplots(len(panels), 1, sharex=True, figsize=fig_size)
    for ax, letter, (variable, unit, label, ylim) in zip(
        axes, "abcdefgh", panels, strict=False
    ):
        _plot_series(ax, data, variable, station_index)
        ax.axvline(x=marked_time, color=MARK_COLOR, linestyle="--", linewidth=1)
        ax.set_ylabel(label + unit)
        ax.set_title(f"{label} at validation station")
        ax.set_ylim(ylim[0], ylim[1])
        ax.text(0, 1.02, f"({letter})", transform=ax.transAxes, va="bottom")
    axes[-1].set_xlabel("Time [UTC]")
    _format_time_axis(axes[-1], data)
    fig.legend(handles=legend_handles(), loc="upper center", ncol=5, fontsize=6)
    fig.tight_layout(rect=(0, 0, 1, 0.97))
    return fig
