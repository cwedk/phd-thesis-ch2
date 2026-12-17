"""Locations of the model runs, the sensitivity scores, the altimetry and the output.

Layer 1 of the package: configuration, folder layout and the fixed names of the
experiments and stations. It reads no data.

The locations are read from ``config.toml`` in the repository root (see
``config.example.toml``). Below ``runs_dir`` the layout is that of the runs:
``<experiment>/truth``, ``<experiment>/firstguess`` and
``<experiment>/<analysis>`` with the ensemble output in ``stochModel/ens<i>``.
"""

import tomllib
from dataclasses import dataclass
from pathlib import Path

REPOSITORY = Path(__file__).resolve().parents[2]

_CONFIG_FILE = REPOSITORY / "config.toml"
if not _CONFIG_FILE.is_file():
    raise FileNotFoundError(
        f"{_CONFIG_FILE} is missing: copy config.example.toml to config.toml "
        "and set the data locations"
    )
with open(_CONFIG_FILE, "rb") as f:
    _config = tomllib.load(f)

RUNS_DIR = Path(_config["runs_dir"]).expanduser()
SENSITIVITY_DIR = Path(_config["sensitivity_dir"]).expanduser()
ALTIMETRY_DIR = Path(_config["altimetry_dir"]).expanduser()
OUTPUT_DIR = Path(_config.get("output_dir", REPOSITORY / "output")).expanduser()
FONT_FILE = _config.get("font_file")

ENSEMBLE_SIZE = 64


@dataclass(frozen=True)
class Experiment:
    """Folders of one identical-twin experiment.

    Parameters
    ----------
    root : Path
        Experiment folder, containing ``truth``, ``firstguess`` and the analysis run.
    analysis : str
        Folder of the EnKF run below ``root``.
    """

    root: Path
    analysis: str

    @property
    def ensemble_dir(self) -> Path:
        """Folder ``stochModel`` of the EnKF run, with the members ``ens<i>``."""
        return self.root / self.analysis / "stochModel"

    @property
    def enkf(self) -> Path:
        """Output of the ensemble mean (analysis and background)."""
        return self.ensemble_dir / "ens0"

    @property
    def truth(self) -> Path:
        """Output of the truth run."""
        return self.root / "truth" / "stochModel" / "ens0"

    @property
    def free_run(self) -> Path:
        """Output of the free model run (first guess)."""
        return self.root / "firstguess" / "stochModel" / "ens0"

    @property
    def locations(self) -> Path:
        """SWAN output locations."""
        return self.enkf / "locations.txt"


# Output points by name in ``locations.txt``: the validation station of the buoy
# experiment (a model grid point) and the platform Anasuria.
BUOY_VALIDATION_STATION = "col3row4"
ANASURIA = "anasuria"

BUOY_EXPERIMENT = Experiment(RUNS_DIR / "daex12", "kalman_wind/hcs500")
SATELLITE_EXPERIMENT = Experiment(
    RUNS_DIR / "daex19", "kalman_wind/pseudo_j3_s3_cfo_h2b_c2_al_spec"
)
