"""Altimeter output points: selection, pass hours and track labels.

Layer 3 of the package: name parsing and geometry without file access or plotting.

The output points of the satellite experiment named ``<satellite>_<yyyymmddHHMMSS>_p<n>``
are the altimeter observations, the other points are stations.
"""

import math
import re
from collections import defaultdict
from datetime import datetime, timedelta

_ALTIMETER_NAME = re.compile(r"[a-z0-9]+_\d{14}_p\d+")


def altimeter_indices(locations) -> list[int]:
    """Positions of the altimeter points among the output points.

    Parameters
    ----------
    locations : list of tuple
        Output points (longitude, latitude, name).

    Returns
    -------
    list of int
        Positions of the points named ``<satellite>_<yyyymmddHHMMSS>_p<n>``.
    """
    return [
        index
        for index, location in enumerate(locations)
        if _ALTIMETER_NAME.fullmatch(location[2])
    ]


def altimeter_points(locations) -> list[tuple[float, float, str]]:
    """Altimeter points among the output points, in file order."""
    return [locations[index] for index in altimeter_indices(locations)]


def pass_hour(name: str) -> datetime:
    """Hour of an altimeter point, rounded to the nearest full hour.

    Parameters
    ----------
    name : str
        Output point name ``<satellite>_<yyyymmddHHMMSS>_p<n>``.

    Returns
    -------
    datetime.datetime
        Time of the point rounded to the hour.
    """
    time = datetime.strptime(name.split("_")[1], "%Y%m%d%H%M%S")
    if time.minute >= 30:
        time = time + timedelta(hours=1)
    return time.replace(minute=0, second=0, microsecond=0)


def unique_pass_hours(locations) -> list[datetime]:
    """Sorted distinct hours of the altimeter points in `locations`."""
    return sorted({pass_hour(location[2]) for location in locations})


def satellite_id(name: str) -> str:
    """Satellite prefix of an output point name."""
    if name.startswith(("cfo", "s3a", "s3b", "h2b")):
        return name[:3]
    return name[:2]


def track_angle(p1, p2) -> float:
    """Angle (deg) of the line from point `p1` to `p2` in (longitude, latitude)."""
    return math.degrees(math.atan2(p2[1] - p1[1], p2[0] - p1[0]))


def track_labels(selected: list[tuple[float, float, str]]) -> dict:
    """Middle point and angle of the altimeter track of each satellite.

    Parameters
    ----------
    selected : list of tuple
        (longitude, latitude, name) of the points of one analysis time.

    Returns
    -------
    dict
        Per satellite prefix: middle point (by longitude) and track angle (deg).
    """
    points_by_id = defaultdict(list)
    for lon, lat, name in selected:
        points_by_id[satellite_id(name)].append((lon, lat))
    labels = {}
    for satellite, points in points_by_id.items():
        if len(points) > 1:
            points.sort(key=lambda x: x[0])
            middle_point = points[len(points) // 2]
        else:
            middle_point = (points[0][0] + 0.5, points[0][1])
        labels[satellite] = {
            "middle_point": middle_point,
            "angle": track_angle(points[0], points[-1]),
        }
    return labels
