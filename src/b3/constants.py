import os
from pathlib import Path
import sys


CONDA_PREFIX = os.environ.get("CONDA_PREFIX", "")
PLASMIDFINDER_DB = os.path.join(CONDA_PREFIX, "share", "plasmidfinder_db")
AMRFINDER_DB = os.path.join(CONDA_PREFIX, "share", "amrfinderplus")
DB_DIR = os.path.join(CONDA_PREFIX, "share", "databases")
PIXI_ENV_BASE_PATH = Path(sys.base_prefix + f"/pixi_envs/")
