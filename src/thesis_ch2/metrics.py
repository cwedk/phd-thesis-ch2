"""Error statistics of the wave height fields.

Layer 3 of the package: numerical helpers without plotting. They take arrays or
data arrays, for example those of ``io.HsFields``, and return numbers or fields.
"""

import numpy as np
import xarray as xr
from scipy.stats import gaussian_kde


def error_scores(truth: np.ndarray, model: np.ndarray):
    """RMSE, scatter index, bias and correlation of a model against the truth.

    Parameters
    ----------
    truth, model : numpy.ndarray
        Values (m).

    Returns
    -------
    tuple of float
        RMSE (m), scatter index (RMSE over the mean of the truth), bias
        (mean of model minus truth, m) and Pearson correlation.
    """
    rmse = np.sqrt(np.mean((truth - model) ** 2))
    return (
        rmse,
        rmse / np.mean(truth),
        np.mean(model - truth),
        np.corrcoef(truth, model)[0, 1],
    )


def scatter_points(truth: xr.DataArray, model: xr.DataArray):
    """Pairs of truth and model values without missing values, with their density.

    Parameters
    ----------
    truth, model : xarray.DataArray
        Fields on the same grid.

    Returns
    -------
    tuple
        Truth values, model values and Gaussian kernel density of the pairs,
        sorted by density, and the scores of `error_scores`.
    """
    truth = truth.values.flatten()
    model = model.values.flatten()
    valid = ~np.isnan(truth) & ~np.isnan(model)
    truth, model = truth[valid], model[valid]
    scores = error_scores(truth, model)
    density = gaussian_kde(np.vstack([truth, model]))(np.vstack([truth, model]))
    order = density.argsort()
    return truth[order], model[order], density[order], scores


def rmse_reduction(
    truth: xr.DataArray, analysis: xr.DataArray, free_run: xr.DataArray
) -> xr.DataArray:
    """Reduction (%) of the RMSE over time by the analysis relative to the free run.

    Parameters
    ----------
    truth, analysis, free_run : xarray.DataArray
        Fields with the dimension ``time``, on the same grid.

    Returns
    -------
    xarray.DataArray
        Percentage reduction per grid point.
    """
    rmse = np.sqrt(((analysis - truth) ** 2).mean(dim=["time"]))
    rmse_free_run = np.sqrt(((free_run - truth) ** 2).mean(dim=["time"]))
    return (rmse_free_run - rmse) / rmse_free_run * 100
