"""Orthographic map panels of the model domain.

Layer 4 of the package: generic map primitives (projection, features, border,
colorbars, markers, wind and wave direction) shared by the figure types and scripts.
"""

import cartopy
import cartopy.crs as ccrs
import colorcet as cc
import matplotlib.path as mpath
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import numpy as np
from matplotlib.colors import ListedColormap
from matplotlib.image import AxesImage
from matplotlib.patches import PathPatch

from thesis_ch2 import palette

# Longitude offset (deg) of the orthographic projection, centred on 4 deg east.
LONGITUDE_OFFSET = -4
# Size (inch) of a single map figure: 73 mm by 62 mm.
SINGLE_MAP_SIZE = (73 / 25.4, 62 / 25.4)

# Positions (projection coordinates, m) separating the outer gridline labels
# that are shown from those that are hidden.
_LEFT_LABEL_LIMIT = -285984.45115649886
_BOTTOM_LABEL_LIMIT = -583774.9898344912


def create_projection():
    """Plate carree and orthographic projection centred on the domain.

    Returns
    -------
    tuple
        (``PlateCarree`` of the data, ``Orthographic`` of the map).
    """
    plate_carree = ccrs.PlateCarree(central_longitude=4)
    orthographic = ccrs.Orthographic(central_longitude=4, central_latitude=56)
    orthographic._threshold = orthographic._threshold / 40.0  # finer curves
    return plate_carree, orthographic


def _label_formatter(step):
    """Tick label formatter: degrees on every `step`-th value, empty otherwise.

    Parameters
    ----------
    step : int
        Spacing of the labelled gridlines (deg).

    Returns
    -------
    callable
        Formatter for ``matplotlib.ticker.FuncFormatter``.
    """

    def _format(x, pos=None):
        if x % step != 0:
            return ""
        return rf"-{abs(x)}$^\circ$" if x < 0 else rf"{x}$^\circ$"

    return _format


def add_features(ax, label_steps=(2, 2)):
    """Add land, borders, coastlines and labelled gridlines to a map axes.

    Parameters
    ----------
    ax : cartopy.mpl.geoaxes.GeoAxes
        Map axes.
    label_steps : tuple of int, optional
        Spacing (deg) of the labelled longitudes and latitudes.

    Returns
    -------
    tuple
        The axes and its gridliner.
    """
    beige = palette.LAND
    land = cartopy.feature.NaturalEarthFeature(
        "physical", "land", scale="10m", zorder=10, edgecolor=beige
    )
    borders = cartopy.feature.NaturalEarthFeature(
        "cultural",
        "admin_0_boundary_lines_land",
        "10m",
        edgecolor="grey",
        facecolor="none",
    )
    gl = ax.gridlines(draw_labels=True, linewidth=0.3, zorder=10)
    gl.xformatter = mticker.FuncFormatter(_label_formatter(label_steps[0]))
    gl.yformatter = mticker.FuncFormatter(_label_formatter(label_steps[1]))
    gl.xlabel_style = {"size": 7}
    gl.ylabel_style = {"size": 7}
    ax.add_feature(land, zorder=3, color=beige, edgecolor=beige)
    ax.add_feature(borders, zorder=4, lw=0.3)
    gl.xlocator = mticker.FixedLocator(np.arange(-10, 20, 1))
    gl.ylocator = mticker.FixedLocator(np.arange(48, 66, 1))
    ax.coastlines(
        resolution="10m",
        linewidth=0.2,
        zorder=5,
        edgecolor=beige,
        facecolor="none",
    )
    return ax, gl


def plot_zebra_border(ax, plate_carree, orthographic):
    """Cut the map to the model domain and draw its border.

    Parameters
    ----------
    ax : cartopy.mpl.geoaxes.GeoAxes
        Map axes.
    plate_carree, orthographic : cartopy.crs.Projection
        Projections from `create_projection`.

    Returns
    -------
    matplotlib.path.Path
        Boundary of the map in projection coordinates.
    """
    x_corners = np.array([-5.0, 13, 13, -5.0]) + LONGITUDE_OFFSET
    y_corners = np.array([50, 50, 62, 62])
    t = np.linspace(0, 1, 100)
    x = np.interp(t, np.linspace(0, 1, len(x_corners)), x_corners)
    y = np.interp(t, np.linspace(0, 1, len(y_corners)), y_corners)
    x = np.append(x, x[0])
    y = np.append(y, y[0])

    [line] = ax.plot(x, y, color="black", linewidth=0.5, transform=plate_carree)
    path, _ = line._get_transformed_path().get_transformed_path_and_affine()
    boundary = mpath.Path(path.vertices, closed=True)
    ax.set_boundary(boundary)
    for artist in ax.get_children():
        if isinstance(artist, AxesImage):
            artist.set_clip_path(
                PathPatch(boundary, transform=orthographic._as_mpl_transform(ax))
            )
    return boundary


def new_map_axes(axes, plate_carree, orthographic, label_steps=(2, 2)):
    """Prepare map axes: features, border and the gridline labels on the left and bottom only.

    Parameters
    ----------
    axes : cartopy.mpl.geoaxes.GeoAxes
        Map axes.
    plate_carree, orthographic : cartopy.crs.Projection
        Projections from `create_projection`.

    Returns
    -------
    cartopy.mpl.gridliner.Gridliner
        Gridliner of the axes.
    """
    axes, gl = add_features(axes, label_steps)
    plot_zebra_border(axes, plate_carree, orthographic)
    axes.figure.canvas.draw()
    hide_outer_labels(gl)
    return gl


def hide_outer_labels(gl) -> None:
    """Show the gridline labels on the left and bottom edge, hide the others."""
    for label in gl.ylabel_artists:
        label.set_visible(not label.get_position()[0] > _LEFT_LABEL_LIMIT)
    for label in gl.xlabel_artists:
        label.set_visible(not label.get_position()[1] > _BOTTOM_LABEL_LIMIT)


def truncate_colormap(cmap, minval, maxval, n):
    """Discrete colormap of `n` colours from the interval [minval, maxval] of `cmap`."""
    return ListedColormap(cmap(np.linspace(minval, maxval, n)))


def plot_wind_barbs(ax, longitude, latitude, wind_x, wind_y, stride, transform):
    """Draw wind barbs on every `stride`-th point of a regular grid.

    Parameters
    ----------
    ax : cartopy.mpl.geoaxes.GeoAxes
        Map axes.
    longitude, latitude : xarray.DataArray
        Coordinates of the grid (1-D, deg).
    wind_x, wind_y : xarray.DataArray
        Eastward and northward wind (m/s), dimensions (latitude, longitude).
    stride : int
        Step in grid points.
    transform : cartopy.crs.Projection
        Projection of the coordinates.
    """
    longitude = longitude.to_numpy()
    latitude = latitude.to_numpy()
    lon_grid, lat_grid = np.meshgrid(longitude[::stride], latitude[::stride])
    ax.barbs(
        lon_grid,
        lat_grid,
        wind_x.to_numpy()[::stride, ::stride],
        wind_y.to_numpy()[::stride, ::stride],
        pivot="middle",
        color="black",
        length=3,
        linewidth=0.3,
        sizes=dict(spacing=0.2, height=0.4),
        barb_increments=dict(half=2.5, full=5, flag=25),
        zorder=2,
        transform=transform,
    )


def plot_wave_direction(ax, longitude, latitude, direction, stride, transform):
    """Draw arrows in the direction the waves travel to.

    Parameters
    ----------
    ax : cartopy.mpl.geoaxes.GeoAxes
        Map axes.
    longitude, latitude : xarray.DataArray
        Coordinates of the grid (1-D, deg).
    direction : xarray.DataArray
        Mean wave direction (deg, nautical, coming from), dimensions (latitude, longitude).
    stride : int
        Step in grid points.
    transform : cartopy.crs.Projection
        Projection of the coordinates.
    """
    angle = np.radians(direction.to_numpy()[::stride, ::stride])
    lon_grid, lat_grid = np.meshgrid(
        longitude.to_numpy()[::stride] + LONGITUDE_OFFSET,
        latitude.to_numpy()[::stride],
    )
    ax.quiver(
        lon_grid,
        lat_grid,
        -np.sin(angle),
        -np.cos(angle),
        pivot="middle",
        color="black",
        zorder=10,
        transform=transform,
        scale=20,
    )


def add_colorbar(contours, ax, ticks, label, shrink=0.9):
    """Colorbar with a label next to a map panel.

    Parameters
    ----------
    contours : matplotlib.contour.QuadContourSet
        Filled contours of the panel.
    ax : cartopy.mpl.geoaxes.GeoAxes
        Map axes.
    ticks : array_like
        Tick positions.
    label : str
        Label of the colorbar.
    shrink : float, optional
        Length of the colorbar relative to the axes.

    Returns
    -------
    matplotlib.colorbar.Colorbar
        The colorbar.
    """
    colorbar = ax.figure.colorbar(contours, ax=ax, shrink=shrink, ticks=ticks)
    colorbar.set_label(label)
    return colorbar


def new_map_figure(figsize=SINGLE_MAP_SIZE, label_steps=(2, 2)):
    """Figure with one map axes with features and border.

    Parameters
    ----------
    figsize : tuple of float, optional
        Figure size (inch), the printed size of a single map by default.

    Returns
    -------
    tuple
        Figure, map axes, its gridliner and the ``PlateCarree`` projection of the data.
    """
    plate_carree, orthographic = create_projection()
    fig = plt.figure(figsize=figsize)
    ax = fig.add_subplot(1, 1, 1, projection=orthographic)
    ax, gl = add_features(ax, label_steps)
    plot_zebra_border(ax, plate_carree, orthographic)
    return fig, ax, gl, plate_carree


def contour_panel(
    ax,
    longitude,
    latitude,
    field,
    levels,
    cmap,
    vmin,
    vmax,
    ticks,
    label,
    transform,
    shrink=0.9,
    zorder=None,
):
    """Draw filled contours of a field on a map panel, with a colorbar.

    Parameters
    ----------
    ax : cartopy.mpl.geoaxes.GeoAxes
        Map axes.
    longitude, latitude : xarray.DataArray
        Coordinates of the grid (1-D, deg). The longitude offset of the
        projection is added here.
    field : xarray.DataArray
        Values, dimensions (latitude, longitude).
    levels : array_like
        Contour levels.
    cmap : matplotlib.colors.Colormap
        Colormap.
    vmin, vmax : float
        Limits of the colour scale.
    ticks : array_like
        Colorbar tick positions.
    label : str
        Colorbar label.
    transform : cartopy.crs.Projection
        Projection of the coordinates.
    shrink : float, optional
        Length of the colorbar relative to the axes.
    zorder : float, optional
        Drawing order of the contours.

    Returns
    -------
    matplotlib.contour.QuadContourSet
        The filled contours.
    """
    contours = ax.contourf(
        longitude + LONGITUDE_OFFSET,
        latitude,
        field,
        levels=levels,
        cmap=cmap,
        vmin=vmin,
        vmax=vmax,
        extend="both",
        zorder=zorder,
        transform=transform,
    )
    add_colorbar(contours, ax, ticks, label, shrink=shrink)
    return contours


def wind_speed_panel(ax, longitude, latitude, speed, transform, shrink=0.9):
    """Map panel of the wind speed (m/s) from 0 to 30 m/s with a colorbar.

    Parameters
    ----------
    ax : cartopy.mpl.geoaxes.GeoAxes
        Map axes.
    longitude, latitude : xarray.DataArray
        Coordinates of the grid (1-D, deg).
    speed : xarray.DataArray
        Wind speed, dimensions (latitude, longitude).
    transform : cartopy.crs.Projection
        Projection of the coordinates.
    shrink : float, optional
        Length of the colorbar relative to the axes.

    Returns
    -------
    matplotlib.contour.QuadContourSet
        The filled contours.
    """
    return contour_panel(
        ax,
        longitude,
        latitude,
        speed,
        np.arange(0, 30, 1),
        truncate_colormap(cc.cm.CET_C2s.reversed(), minval=0, maxval=0.8, n=30),
        0,
        30,
        np.linspace(0, 30, 7),
        "[m/s]",
        transform,
        shrink=shrink,
        zorder=1,
    )


def scatter_values(ax, lons, lats, values, cmap, vmin, vmax, label=None):
    """Draw point values as small diamonds on the colour scale of a map panel.

    Parameters
    ----------
    ax : cartopy.mpl.geoaxes.GeoAxes
        Map axes.
    lons, lats : list of float
        Positions (deg).
    values : list
        Values to colour the points with.
    cmap : matplotlib.colors.Colormap
        Colormap.
    vmin, vmax : float
        Limits of the colour scale.
    label : str, optional
        Legend label.

    Returns
    -------
    matplotlib.collections.PathCollection
        The markers.
    """
    return ax.scatter(
        lons,
        lats,
        c=values,
        cmap=cmap,
        vmin=vmin,
        vmax=vmax,
        marker="D",
        label=label,
        s=5,
        edgecolors="black",
        transform=ccrs.Geodetic(),
        linewidth=0.2,
        zorder=1,
    )


def station_marker(ax, lon, lat, marker, color, zorder):
    """Draw a station marker with a black edge."""
    ax.plot(
        lon,
        lat,
        marker,
        markersize=4,
        transform=ccrs.Geodetic(),
        zorder=zorder,
        markeredgecolor="black",
        markerfacecolor=color,
        markeredgewidth=0.2,
    )


def marker_proxy(ax, marker, color, label, transform, zorder):
    """Empty marker series that only provides a legend entry of the station markers."""
    (handle,) = ax.plot(
        [],
        marker,
        markersize=4,
        transform=transform,
        label=label,
        zorder=zorder,
        markeredgecolor="black",
        markerfacecolor=color,
        markeredgewidth=0.2,
    )
    return handle


def mark_anasuria(ax, lon, lat, size=5, zorder=1):
    """Mark Anasuria with a diamond of the validation colour and return the marker."""
    return ax.scatter(
        lon,
        lat,
        c=palette.VALIDATION,
        marker="D",
        s=size,
        label="Anasuria",
        edgecolors="black",
        transform=ccrs.Geodetic(),
        linewidth=0.2,
        zorder=zorder,
    )
