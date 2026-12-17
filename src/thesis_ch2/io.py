"""Readers of the model and observation files and their time conventions.

Layer 2 of the package: this module reads the SWAN output of the identical-twin
experiments, the saved scores and the altimeter files. It pairs the analysis with
the background, drops the reference time steps and derives the wind speed. It
imports only ``paths`` and performs no statistics and no plotting.
"""

import csv
import glob
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import NamedTuple

import numpy as np
import pandas as pd
import xarray as xr

from thesis_ch2.paths import ENSEMBLE_SIZE, Experiment

# Analysis points north of this latitude (deg) are excluded from the scatter
# plot and the maps.
MAX_LATITUDE = 61


def read_locations(path: Path) -> list[tuple[float, float, str]]:
    """Read the SWAN output locations (``locations.txt``).

    Parameters
    ----------
    path : Path
        File with one location per line: longitude, latitude, and a comment
        ``# 'name'``.

    Returns
    -------
    list of tuple
        (longitude [deg east], latitude [deg north], name) per location.
    """
    locations = []
    with open(path) as file:
        for line in file:
            parts = line.split()
            if len(parts) >= 3:
                locations.append(
                    (float(parts[0]), float(parts[1]), parts[3].strip("'"))
                )
    return locations


def read_scores(path: Path) -> dict[str, list]:
    """Read the scores of one sensitivity experiment (``rmse_list_*.csv``).

    Parameters
    ----------
    path : Path
        CSV file with one column per quantity. A column can be shorter than the
        others, its missing cells are empty.

    Returns
    -------
    dict of list
        Values of each column up to its last filled cell: integers, floats
        (``nan`` for a missing score) or, for wall-clock times, ``datetime``.
    """
    with open(path, newline="") as file:
        rows = list(csv.reader(file))
    scores = {}
    for name, cells in zip(rows[0], zip(*rows[1:], strict=True), strict=True):
        values = []
        for cell in cells:
            if cell == "":
                break
            values.append(_parse_score(cell))
        scores[name] = values
    return scores


def _parse_score(cell: str) -> int | float | datetime:
    """Convert one CSV cell to an integer, a float or a ``datetime``."""
    if "T" in cell:
        return datetime.fromisoformat(cell)
    try:
        return int(cell)
    except ValueError:
        return float(cell)


def read_members(ensemble_dir: Path, filename: str, time_dim: str) -> list[xr.Dataset]:
    """Open a file of every ensemble member ``ens1`` to ``ens63``.

    The first time step holds a reference time and is dropped.

    Parameters
    ----------
    ensemble_dir : Path
        Folder with the member folders ``ens<i>``.
    filename : str
        File below each member folder.
    time_dim : str
        Name of the time dimension (``Time`` for point output, ``time`` otherwise).

    Returns
    -------
    list of xarray.Dataset
        The members in order.
    """
    return [
        xr.open_dataset(ensemble_dir / f"ens{i}" / filename).isel(
            {time_dim: slice(1, None)}
        )
        for i in range(1, ENSEMBLE_SIZE)
    ]


# Names of the wind components in the SWAN map, wind map and point files.
_WIND_COMPONENTS = (("X-Windv", "Y-Windv"), ("u", "v"), ("xwnd", "ywnd"))


def wind_speed(ds: xr.Dataset) -> xr.DataArray:
    """Wind speed (m/s) from the wind components of a SWAN output file.

    Parameters
    ----------
    ds : xarray.Dataset
        File with the components ``X-Windv``/``Y-Windv``, ``u``/``v`` or
        ``xwnd``/``ywnd``.

    Returns
    -------
    xarray.DataArray
        Wind speed.
    """
    for x, y in _WIND_COMPONENTS:
        if x in ds and y in ds:
            return np.sqrt(ds[x] ** 2 + ds[y] ** 2)
    raise KeyError(f"no wind components in {list(ds.data_vars)}")


def station_index(locations: list[tuple[float, float, str]], name: str) -> int:
    """Position of the output point called `name` among the `locations`."""
    names = [location[2] for location in locations]
    if names.count(name) != 1:
        raise ValueError(f"{name!r} is not exactly once among the output points")
    return names.index(name)


def read_analysis_background(
    analysis_path: Path,
    background_path: Path,
    time_dim: str = "time",
) -> tuple[xr.Dataset, xr.Dataset]:
    """Open the files of the analysis and of the background (forecast) of the ensemble mean.

    Both files of an experiment start with a reference time step, which is
    dropped. The forecast file holds the background of every analysis time, so
    it can end one output step after the analysis file (and, in the buoy
    experiment, start one step after it). The background is cut at the last
    analysis time, so both cover the same times apart from that start. Repeated
    time stamps are reduced to the first.

    Parameters
    ----------
    analysis_path, background_path : Path
        NetCDF files after and before the analysis.
    time_dim : str, optional
        Name of the time dimension (``Time`` for point files).

    Returns
    -------
    tuple of xarray.Dataset
        Analysis and background.
    """
    analysis, background = (
        xr.open_dataset(path).isel({time_dim: slice(1, None)})
        for path in (analysis_path, background_path)
    )
    analysis, background = (
        ds if ds.indexes[time_dim].is_unique else ds.drop_duplicates(time_dim)
        for ds in (analysis, background)
    )
    last = analysis[time_dim].values[-1]
    return analysis, background.sel({time_dim: slice(None, last)})


def read_wind_analysis_background(enkf_dir: Path) -> tuple[xr.Dataset, xr.Dataset]:
    """Wind maps of the ensemble mean after and before the analysis.

    The files are those of `read_analysis_background`. The datasets have
    dimensions (time, latitude, longitude) and the wind speed ``windres``.

    Parameters
    ----------
    enkf_dir : Path
        Output folder of the ensemble mean.

    Returns
    -------
    tuple of xarray.Dataset
        Analysis and background.
    """
    analysis, background = read_analysis_background(
        enkf_dir / "northsea2d_wind_map_analysis.nc",
        enkf_dir / "northsea2d_wind_map_forecast.nc",
    )
    analysis, background = (
        ds.transpose("time", "latitude", "longitude") for ds in (analysis, background)
    )
    for ds in (analysis, background):
        ds["windres"] = wind_speed(ds)
    return analysis, background


def read_points_unique_times(path: Path) -> xr.Dataset:
    """Open a point output file and keep the first of repeated times."""
    ds = xr.open_dataset(path)
    return ds.sel(Time=pd.Index(ds.Time.values).unique())


@dataclass
class StationOutput:
    """Output at the stations of the EnKF run, the truth and the free run.

    Attributes
    ----------
    ensemble : list of xarray.Dataset
        Members ``ens1`` to ``ens63``.
    analysis, forecast : xarray.Dataset
        Ensemble mean after and before the analysis (``ens0``).
    truth, free_run : xarray.Dataset
        Truth and free model run.
    """

    ensemble: list[xr.Dataset]
    analysis: xr.Dataset
    forecast: xr.Dataset
    truth: xr.Dataset
    free_run: xr.Dataset


def read_station_output(
    experiment: Experiment,
    analysis_file: str,
    forecast_file: str,
    truth_file: str = "northsea2d_points_fg_analysis.nc",
) -> StationOutput:
    """Read the point output of an experiment and add the wind speed ``windres``.

    The first time step of every file is dropped (reference time). Analysis and
    forecast are read with `read_analysis_background`.

    Parameters
    ----------
    experiment : Experiment
        Experiment folders.
    analysis_file, forecast_file : str
        Point files of the EnKF run, the members and ``ens0``.
    truth_file : str, optional
        Point file of the truth and the free run.

    Returns
    -------
    StationOutput
        The datasets.
    """
    analysis, forecast = read_analysis_background(
        experiment.enkf / analysis_file,
        experiment.enkf / forecast_file,
        time_dim="Time",
    )
    out = StationOutput(
        ensemble=read_members(experiment.ensemble_dir, analysis_file, "Time"),
        analysis=analysis,
        forecast=forecast,
        truth=xr.open_dataset(experiment.truth / truth_file).isel(Time=slice(1, None)),
        free_run=xr.open_dataset(experiment.free_run / truth_file).isel(
            Time=slice(1, None)
        ),
    )
    for ds in (out.analysis, out.forecast, out.truth, out.free_run):
        ds["windres"] = wind_speed(ds)
    return out


def read_map_with_wind_speed(path: Path) -> xr.Dataset:
    """Open a SWAN map file and add the wind speed ``windres``."""
    ds = xr.open_dataset(path)
    ds["windres"] = wind_speed(ds)
    return ds


@dataclass
class SpectraOutput:
    """One-dimensional spectra of the EnKF run, the truth and the free run.

    Attributes
    ----------
    ensemble : xarray.DataArray
        ``energy_1d`` of the members, dimensions (ensemble, time, points, frequency).
    analysis, forecast : xarray.Dataset
        Ensemble mean after and before the analysis.
    truth, free_run : xarray.Dataset
        Truth and free model run.
    """

    ensemble: xr.DataArray
    analysis: xr.Dataset
    forecast: xr.Dataset
    truth: xr.Dataset
    free_run: xr.Dataset


def read_spectra_output(experiment: Experiment) -> SpectraOutput:
    """Read the one-dimensional spectra at the output points of an experiment.

    Parameters
    ----------
    experiment : Experiment
        Experiment folders.

    Returns
    -------
    SpectraOutput
        The datasets.
    """
    members = read_members(
        experiment.ensemble_dir, "northsea2d_points_fg_s1d_analysis.nc", "time"
    )
    return SpectraOutput(
        ensemble=xr.concat([m["energy_1d"] for m in members], dim="ensemble"),
        analysis=xr.open_dataset(
            experiment.enkf / "northsea2d_points_fg_s1d_analysis.nc"
        ),
        forecast=xr.open_dataset(
            experiment.enkf / "northsea2d_points_fg_s1d_forecast.nc"
        ),
        truth=xr.open_dataset(experiment.truth / "northsea2d_points_fg_s1d.nc"),
        free_run=xr.open_dataset(experiment.free_run / "northsea2d_points_fg_s1d.nc"),
    )


class HsFields(NamedTuple):
    """Significant wave height maps (m), dimensions (time, latitude, longitude).

    Attributes
    ----------
    truth : xarray.DataArray
        Truth, all latitudes.
    truth_vs_analysis, truth_vs_free_run : xarray.DataArray
        Truth on the times of the analysis and of the free run, latitude up to 61 deg.
    analysis, free_run : xarray.DataArray
        EnKF analysis and free run, latitude up to 61 deg.
    """

    truth: xr.DataArray
    truth_vs_analysis: xr.DataArray
    analysis: xr.DataArray
    truth_vs_free_run: xr.DataArray
    free_run: xr.DataArray


def read_hs_fields(experiment: Experiment) -> HsFields:
    """Read the wave height maps of an experiment.

    The last time step of each field is dropped and the free run starts at
    its fourth time step.

    Parameters
    ----------
    experiment : Experiment
        Experiment folders.

    Returns
    -------
    HsFields
        The fields.
    """
    name = "northsea2d_fg_map.nc"
    truth = xr.open_dataset(experiment.truth / name)["hs"].isel(time=slice(0, -1))
    analysis = xr.open_dataset(experiment.enkf / "northsea2d_fg_map_analysis.nc")[
        "hs"
    ].isel(time=slice(0, -1))
    free_run = (
        xr.open_dataset(experiment.free_run / name)
        .isel(time=slice(3, -1))["hs"]
        .isel(time=slice(0, -1))
    )

    truth_vs_analysis, analysis = xr.align(truth, analysis)
    truth_vs_free_run, free_run = xr.align(truth, free_run)
    south = truth["latitude"] <= MAX_LATITUDE
    return HsFields(
        truth,
        truth_vs_analysis.where(south, drop=True),
        analysis.where(south, drop=True),
        truth_vs_free_run.where(south, drop=True),
        free_run.where(south, drop=True),
    )


def read_hs_ensemble(
    experiment: Experiment,
) -> tuple[xr.DataArray, xr.DataArray, xr.DataArray]:
    """Read the wave height maps of the analysis and the truth and the ensemble spread.

    Parameters
    ----------
    experiment : Experiment
        Experiment folders.

    Returns
    -------
    tuple of xarray.DataArray
        Analysis of the ensemble mean, truth and standard deviation of the
        members' analyses (m), dimensions (time, latitude, longitude).
    """
    analysis = xr.open_dataset(experiment.enkf / "northsea2d_fg_map_analysis.nc")["hs"]
    truth = xr.open_dataset(experiment.truth / "northsea2d_fg_map.nc")["hs"]
    members = read_members(
        experiment.ensemble_dir, "northsea2d_fg_map_analysis.nc", "time"
    )
    spread = xr.concat([member["hs"] for member in members], dim="ensemble").std(
        dim="ensemble"
    )
    return analysis, truth, spread


def read_bathymetry(
    path: Path,
    origin: tuple[float, float] = (-7.0, 51.5),
    step: float = 0.5,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Read the SWAN bathymetry grid (``depth.GRD``) of the model domain.

    Parameters
    ----------
    path : Path
        Bathymetry file with three header lines and one grid row per latitude.
    origin : tuple of float, optional
        Longitude and latitude (deg) of the first grid point.
    step : float, optional
        Grid spacing (deg) in both directions.

    Returns
    -------
    tuple of numpy.ndarray
        Longitude and latitude (deg) and water depth (m) on the grid, missing values
        (-999) as ``nan``.
    """
    bathymetry = np.loadtxt(path, skiprows=3).T
    bathymetry[bathymetry == -999] = np.nan
    lon_start, lat_start = origin
    lons = np.arange(lon_start, lon_start + len(bathymetry[0]) * step, step)
    lats = np.arange(lat_start, lat_start + len(bathymetry) * step, step)
    lon, lat = np.meshgrid(lons, lats)
    return lon, lat, bathymetry


def read_altimeter_tracks(
    directory: Path,
    satellites: dict[str, tuple[str, str]],
    period: tuple[datetime, datetime],
    extent: list[float],
) -> xr.Dataset:
    """Read the altimeter tracks of several satellites within a period and area.

    Parameters
    ----------
    directory : Path
        Folder with one subfolder per satellite.
    satellites : dict
        Per satellite name: subfolder and file name pattern, joined as
        ``<directory>/<folder><pattern>*.nc``.
    period : tuple of datetime.datetime
        First and last time to keep.
    extent : list of float
        Longitude (deg east, -180 to 180) and latitude limits to keep: lon_min,
        lon_max, lat_min, lat_max.

    Returns
    -------
    xarray.Dataset
        Observations of all satellites along ``time``, with the variable
        ``satellite_type`` and longitudes in -180 to 180 deg.
    """
    datasets = []
    for satellite, (folder, pattern) in satellites.items():
        for file in glob.glob(f"{directory}/{folder}{pattern}*.nc"):
            ds = xr.open_dataset(file, engine="netcdf4")
            ds["satellite_type"] = satellite
            datasets.append(ds)
    tracks = xr.concat(datasets, dim="time")
    tracks = tracks.where(
        (tracks["time"] >= np.datetime64(period[0]))
        & (tracks["time"] <= np.datetime64(period[1])),
        drop=True,
    )
    longitude = xr.DataArray(
        [(lon - 360 if lon > 180 else lon) for lon in tracks.longitude.values],
        dims=["time"],
        coords={"time": tracks.time},
    )
    tracks["longitude"] = longitude
    return tracks.where(
        (longitude >= extent[0])
        & (longitude <= extent[1])
        & (tracks["latitude"] >= extent[2])
        & (tracks["latitude"] <= extent[3]),
        drop=True,
    )
