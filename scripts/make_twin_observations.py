"""Synthetic observations of significant wave height from a truth run (NOOS files).

The observations of the identical-twin experiments are the significant wave
height ``Hsig`` of the truth run plus Gaussian noise of standard deviation
0.2 m, rounded to 4 decimals, written as one NOOS file per observation point
(``twin_wave_height_hm0_<name>.noos``), the format read by OpenDA.

- Buoy experiment: one value per output time at the five assimilated buoys.
- Satellite experiment: one value per altimeter point, at the model output time
  nearest to the time in the point name ``<satellite>_<yyyymmddHHMMSS>_p<n>``.

The observation files used in the article (``stochObserver.zip`` in the
dataset) were made in this way without a fixed random seed, so a new run gives
other noise values. ``--seed`` fixes the noise of a new run.

Usage
-----
python scripts/make_twin_observations.py {buoy,satellite} OUTPUT_DIR [--seed N]
"""

import argparse
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd
import xarray as xr

from thesis_ch2.altimetry import altimeter_points
from thesis_ch2.io import read_locations, station_index
from thesis_ch2.paths import BUOY_EXPERIMENT, SATELLITE_EXPERIMENT

NOISE_STD = 0.2  # m
DECIMALS = 4
VARIABLE = "Hsig"
QUANTITY = "wave_height_hm0"
ASSIMILATED_BUOYS = ["north_cormorant", "anasuria", "d151", "k13", "europlatform"]


def write_noos(path, name, lon, lat, times, values):
    """Write one observation series in the NOOS format.

    Parameters
    ----------
    path : Path
        Output file.
    name : str
        Name of the observation point.
    lon, lat : float
        Position of the point (deg).
    times : sequence of pandas.Timestamp
        Times (UTC).
    values : numpy.ndarray
        Observed significant wave height (m).
    """
    header = [
        "#------------------------------------------------------",
        "# Timeseries written by Python",
        f"# Created at {datetime.now():%Y-%m-%d %H:%M:%S}",
        "#------------------------------------------------------",
        f"# Location    : {name}",
        f"# Position    : ({lon},{lat})",
        "# Source      : swan model",
        f"# Unit        : {QUANTITY}",
        "# Analyse time: most recent",
        "# Timezone    : GMT",
        "#------------------------------------------------------",
    ]
    lines = [f"{t:%Y%m%d%H%M}   {v}" for t, v in zip(times, values, strict=True)]
    path.write_text("\n".join(header + lines) + "\n")


def perturb(values, rng):
    """Truth values plus Gaussian noise, rounded as in the observation files."""
    return np.round(values + rng.normal(0, NOISE_STD, len(values)), DECIMALS)


def output_times(points):
    """Return the times of the truth point output.

    The output writer of the buoy runs stamps the initial state with a
    placeholder time (2010-01-07). That state is the one of one output step
    before the second time stamp, which the observation files use.
    """
    times = pd.to_datetime(points.Time.values)
    step = times[2] - times[1]
    if times[0] != times[1] - step:
        times = times.insert(1, times[1] - step).delete(0)
    return times


def main():
    """Write the observation files of one experiment."""
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("experiment", choices=["buoy", "satellite"])
    parser.add_argument("output_dir", type=Path)
    parser.add_argument("--seed", type=int, default=None)
    args = parser.parse_args()

    experiment = BUOY_EXPERIMENT if args.experiment == "buoy" else SATELLITE_EXPERIMENT
    truth = xr.open_dataset(experiment.truth / "northsea2d_points_fg_analysis.nc")
    locations = read_locations(
        experiment.root / "truth/stochModel/swanModel/locations.txt"
    )
    times = output_times(truth)
    rng = np.random.default_rng(args.seed)

    args.output_dir.mkdir(parents=True, exist_ok=True)
    if args.experiment == "buoy":
        points = [
            locations[station_index(locations, name)] for name in ASSIMILATED_BUOYS
        ]
    else:
        points = altimeter_points(locations)
    for lon, lat, name in points:
        path = args.output_dir / f"twin_{QUANTITY}_{name}.noos"
        if path.exists():
            raise FileExistsError(f"{path} exists, not overwritten")
        series = truth[VARIABLE].isel(Station=station_index(locations, name)).values
        if args.experiment == "buoy":
            point_times, values = times, series
        else:
            point_time = datetime.strptime(name.split("_")[1], "%Y%m%d%H%M%S")
            nearest = int(np.abs(times - pd.Timestamp(point_time)).argmin())
            point_times, values = (
                times[nearest : nearest + 1],
                series[nearest : nearest + 1],
            )
        write_noos(path, name, lon, lat, point_times, perturb(values, rng))
    print(f"{len(points)} files written to {args.output_dir}")


if __name__ == "__main__":
    main()
