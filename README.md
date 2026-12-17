# thesis-ch2-code

Code for the figures of chapter 2 of the dissertation of C.W.E. de Korte
(Delft University of Technology). The chapter is based on

> de Korte et al. (2025), Ocean Modelling 197:102586, https://doi.org/10.1016/j.ocemod.2025.102586

The code for the figures of that article is in a separate repository,
paper1-code. This repository draws the same analysis in the layout and colours
of the dissertation.

Each figure of the chapter is drawn by one script in `figures/`. Figure 2.1 is
a schematic and has no code. The input is the output of the two identical-twin
experiments (buoy experiment, satellite experiment), the saved scores of the
sensitivity experiments and the altimeter data used for figure 2.8.

## Installation

The dissertation figures are drawn with the versions in `environment.yml`.
The same versions are pinned in `pyproject.toml`. Python 3.11 or 3.12 is
required.

```
conda env create -f environment.yml
conda activate thesis_ch2
pip install -e . --no-deps
cp config.example.toml config.toml   # then set the data locations and output_dir
```

## Data

- Model runs: `runs_dir` holds `daex12` (buoy experiment) and `daex19`
  (satellite experiment), each with the folders `truth`, `firstguess` and
  the EnKF run (`kalman_wind/hcs500`, `kalman_wind/pseudo_j3_s3_cfo_h2b_c2_al_spec`).
- Sensitivity scores `rmse_list_*.csv` of figure 2.7: `sensitivity_dir`.
- The model runs and the scores are in the dataset that accompanies the
  chapter: set `runs_dir` to the dataset folder and `sensitivity_dir` to its
  `sensitivity/` folder. The dataset holds the output of a rerun of the two
  experiments made in 2026, because the output of the original runs was lost.
  The rerun reproduces the results of the article.
- Altimeter significant wave height (Copernicus Marine Service,
  WAVE_GLO_PHY_SWH_L3_NRT_014_001, https://doi.org/10.48670/moi-00179),
  one subfolder per satellite: `altimetry_dir`. Used for figure 2.8.

## Layout

```
src/thesis_ch2/paths.py        configuration, experiment folders, fixed names of stations and experiments
src/thesis_ch2/io.py           readers of the model, score and altimeter files and their time conventions
src/thesis_ch2/altimetry.py    altimeter point names, pass hours and track labels
src/thesis_ch2/metrics.py      RMSE, scatter index, bias, correlation, point density and RMSE reduction
src/thesis_ch2/palette.py      colours and colour maps of the dissertation
src/thesis_ch2/style.py        page size, fonts, colours of the roles, legend and time axis
src/thesis_ch2/maps.py         projection, map features, colorbars, markers, wind barbs and wave direction
src/thesis_ch2/timeseries.py   time series at the output stations
src/thesis_ch2/spectra.py      one-dimensional spectra at an output station
src/thesis_ch2/performance.py  scatter plot and RMSE reduction map
figures/                       one script per figure: fig2_NN_<content>.py
pyproject.toml                 package, pinned dependencies, black and ruff settings
environment.yml                conda environment of the dissertation figures
```

Each module imports only modules listed before it. The last three do not import
each other.

Run a figure script from the repository root, e.g.
`python figures/fig2_05_scatter_buoy_experiment.py`. The PDF is written to
`output_dir`. Each script writes one PDF named like the script. Figure 2.3 has
four panels (Hs, Tm01, mean wave direction, wind speed) and figure 2.9 shows Hs
at Anasuria. Times and stations are selected by time stamp and by the names in
`locations.txt`.
