"""Colour palette of the dissertation figures.

Six core colours (navy, steelblue, teal, terracotta, sand, mist) serve as line
colours and as anchors of the colour maps. The data-assimilation roles have
fixed colours: free run teal, background terracotta, analysis steelblue,
truth black, ensemble mist.

Sequential and diverging maps are built in the CAM02-UCS colour space with the
lightness spaced evenly along the map, so that every step of the map is the
same perceived colour difference and the order stays readable in greyscale
and for colour-blind readers.
"""

import numpy as np
from colorspacious import cspace_convert
from matplotlib.colors import ListedColormap, to_rgb

NAVY = "#0b2f4f"
STEELBLUE = "#036ea3"
TEAL = "#2fb38f"
TERRACOTTA = "#c8502e"
SAND = "#f7b768"
MIST = "#c9cfdc"
LAVENDER = "#7c53ac"

INK = "#1a1a1a"
LAND = "#efe0c0"

# Darker variants of the role colours for 1 pt lines
FIRSTGUESS_LINE = "#00a17b"
BACKGROUND_LINE = "#be4422"
ANALYSIS_LINE = "#005d95"

# Colours of the station markers and of the time spans
ASSIMILATION = TEAL
VALIDATION = SAND
BOUNDARY = TERRACOTTA
SNAPSHOT_SPAN = SAND


def _jab(color):
    return cspace_convert(np.array(to_rgb(color)), "sRGB1", "CAM02-UCS")


def _lightness_ramp(anchors, j_start, j_end, n=256):
    """Return `n` sRGB colours along the anchors, evenly spaced in CAM02-UCS.

    Parameters
    ----------
    anchors : list of str
        Anchor colours, ordered by lightness J'.
    j_start, j_end : float
        Lightness J' of the first and last colour.
    n : int
        Number of colours.

    Returns
    -------
    numpy.ndarray
        Array (n, 3) of sRGB values in [0, 1].
    """
    pts = np.array([_jab(c) for c in anchors])
    order = np.argsort(pts[:, 0])
    j_dense = np.linspace(j_start, j_end, 8192)
    path = np.stack(
        [
            j_dense,
            np.interp(j_dense, pts[order, 0], pts[order, 1]),
            np.interp(j_dense, pts[order, 0], pts[order, 2]),
        ],
        axis=-1,
    )
    # Clipped to sRGB before the spacing is measured, so that it holds for the
    # colours that are printed.
    path = cspace_convert(
        np.clip(cspace_convert(path, "CAM02-UCS", "sRGB1"), 0, 1), "sRGB1", "CAM02-UCS"
    )
    arc = np.r_[0, np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))]
    target = np.linspace(0, arc[-1], n)
    even = np.stack([np.interp(target, arc, path[:, k]) for k in range(3)], axis=-1)
    return np.clip(cspace_convert(even, "CAM02-UCS", "sRGB1"), 0, 1)


def _sequential(anchors, name, n=256):
    """Return a map through `anchors`, lightness from the first to the last anchor."""
    return ListedColormap(
        _lightness_ramp(anchors, _jab(anchors[0])[0], _jab(anchors[-1])[0], n),
        name=name,
    )


def _diverging(negative, positive, name, n=256):
    """Return a map with a white centre and both arms ending at the same lightness."""
    j_end = max(_jab(negative[-1])[0], _jab(positive[-1])[0])
    left = _lightness_ramp(["#ffffff"] + negative, 100, j_end, n // 2)[::-1]
    right = _lightness_ramp(["#ffffff"] + positive, 100, j_end, n // 2)
    return ListedColormap(np.vstack([left, right]), name=name)


# Magnitudes (wave height, period, spectral density, point density): dark blue
# to white
SEA = _sequential(
    ["#14306e", STEELBLUE, TEAL, "#a0b25e", SAND, "#ffffff"], "thesis_sea"
)
# Errors of a magnitude (RMSE, spread): white to dark brown
ERROR = _sequential(["#ffffff", SAND, TERRACOTTA, "#4a1a0c"], "thesis_error")
# Differences and updates: negative terracotta, positive steelblue
DIFF = _diverging([TERRACOTTA, "#5c1f12"], [STEELBLUE, NAVY], "thesis_diff")
# Second quantity in the same figure (wind next to Hs): negative sand, positive
# lavender
DIFF_2 = _diverging([SAND, "#8a5a12"], [LAVENDER, "#3d1f66"], "thesis_diff_2")
# Scorecard: better green, worse red
SCORE = _diverging(["#1f9e89", "#0b4a40"], ["#d55e00", "#5c2400"], "thesis_score")
# Point density of a scatter plot
DENSITY = SEA
