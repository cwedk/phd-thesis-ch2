"""Figure style of the dissertation (17 x 24 cm page, 126 mm text width).

Every figure is drawn at its printed size and included at 100 %: 8 pt for
titles and axis labels, 7 pt for tick labels and legends, and at least 6 pt
for annotations. Colours are the roles of the dissertation palette.

Layer 4 of the package: generic plotting primitives shared by all figure types.
"""

import struct
from io import BytesIO

import matplotlib as mpl
import matplotlib.dates as mdates
import matplotlib.patches as mpatches
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.backends import backend_pdf
from matplotlib.lines import Line2D

from thesis_ch2 import palette
from thesis_ch2.paths import ENSEMBLE_SIZE, FONT_FILE

MM = 1 / 25.4
TEXT_WIDTH_MM = 126
LABEL_PT, TICK_PT, MIN_PT = 8, 7, 6

COLORS = {
    "ensemble": palette.MIST,
    "analysis": palette.ANALYSIS_LINE,
    "truth": palette.INK,
    "free_run": palette.FIRSTGUESS_LINE,
    "background": palette.BACKGROUND_LINE,
}


def _write_png_8bit(self, img):
    """Write palette images into the PDF at 8 bits per pixel.

    Notes
    -----
    For rasterized layers with few colours (e.g. land) Pillow writes the
    palette at 1-4 bits. matplotlib 3.7 puts that depth in the image
    dictionary but not in the PNG predictor parameters, so PDF viewers decode
    the image with the wrong row length and the layer is lost. At 8 bits both
    agree; the image content is unchanged.
    """
    buffer = BytesIO()
    img.save(buffer, format="png", **({"bits": 8} if img.mode == "P" else {}))
    buffer.seek(8)
    png_data, bit_depth, png_palette = b"", None, None
    while True:
        length, kind = struct.unpack(b"!L4s", buffer.read(8))
        if kind in (b"IHDR", b"PLTE", b"IDAT"):
            data = buffer.read(length)
            if kind == b"IHDR":
                bit_depth = int(data[8])
            elif kind == b"PLTE":
                png_palette = data
            else:
                png_data += data
        elif kind == b"IEND":
            break
        else:
            buffer.seek(length, 1)
        buffer.seek(4, 1)
    return png_data, bit_depth, png_palette


def use_thesis_style() -> None:
    """Set the matplotlib defaults of the dissertation figures.

    The font is Helvetica if ``font_file`` is set in ``config.toml``.
    """
    backend_pdf.PdfFile._writePng = _write_png_8bit
    font = {}
    if FONT_FILE:
        font_manager.fontManager.addfont(FONT_FILE)
        name = font_manager.FontProperties(fname=FONT_FILE).get_name()
        font = {
            "font.family": name,
            "font.sans-serif": [name],
            "mathtext.fontset": "custom",
            "mathtext.rm": name,
            "mathtext.it": f"{name}:italic",
            "mathtext.bf": f"{name}:bold",
        }
    mpl.rcParams.update(
        {
            **font,
            "font.size": LABEL_PT,
            "axes.titlesize": LABEL_PT,
            "axes.labelsize": LABEL_PT,
            "xtick.labelsize": TICK_PT,
            "ytick.labelsize": TICK_PT,
            "legend.fontsize": TICK_PT,
            "figure.dpi": 300,
            "savefig.dpi": 300,
            "savefig.bbox": "standard",
            "pdf.fonttype": 42,
            "axes.linewidth": 0.5,
            "xtick.major.width": 0.5,
            "ytick.major.width": 0.5,
            "xtick.minor.width": 0.4,
            "ytick.minor.width": 0.4,
            "xtick.major.size": 2.5,
            "ytick.major.size": 2.5,
            "xtick.minor.size": 1.5,
            "ytick.minor.size": 1.5,
            "xtick.major.pad": 1.5,
            "ytick.major.pad": 1.5,
            "axes.titlepad": 3,
            "axes.labelpad": 2,
            "legend.frameon": False,
        }
    )


def figure_size(width_mm: float, height_mm: float) -> tuple[float, float]:
    """Figure size in inches for a printed size in millimetres.

    Parameters
    ----------
    width_mm, height_mm : float
        Printed width and height (mm).

    Returns
    -------
    tuple of float
        Width and height (inch).
    """
    return width_mm * MM, height_mm * MM


def legend_handles(satellite_passovers: bool = False) -> list:
    """Legend entries of the ensemble, EnKF, truth and model curves.

    Parameters
    ----------
    satellite_passovers : bool, optional
        Add the entry of the altimeter pass-over lines.

    Returns
    -------
    list
        Matplotlib legend handles.
    """
    handles = [
        mpatches.Patch(
            color=COLORS["ensemble"],
            label=f"Ensemble size ({ENSEMBLE_SIZE})",
            alpha=0.9,
        ),
        mpatches.Patch(color=COLORS["analysis"], label="Analysis (EnKF)", alpha=1),
        mpatches.Patch(color=COLORS["truth"], label="Truth", alpha=1),
        mpatches.Patch(color=COLORS["free_run"], label="Model", alpha=1),
        mpatches.Patch(color=COLORS["background"], label="Background (EnKF)", alpha=1),
    ]
    if satellite_passovers:
        handles.append(
            Line2D(
                [],
                [],
                color="gray",
                linestyle="--",
                label="Satellite Passover",
                linewidth=0.5,
            )
        )
    return handles


def format_time_ticks(ax) -> None:
    """Dates as major and six-hourly times as minor ticks of a time axis."""
    ax.xaxis.set_major_locator(mdates.DayLocator())
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y-%m-%d"))
    ax.xaxis.set_minor_locator(mdates.HourLocator(byhour=range(0, 24, 6)))
    ax.xaxis.set_minor_formatter(mdates.DateFormatter("%H:%M"))
    plt.setp(ax.xaxis.get_majorticklabels(), rotation=45, ha="right")
    plt.setp(ax.xaxis.get_minorticklabels(), rotation=45, ha="right")
