import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src import config as C  # noqa: E402
from src.geometry import Scene  # noqa: E402


@pytest.fixture(scope="session")
def cfg():
    return C.load()


@pytest.fixture(scope="session")
def scene(cfg):
    return Scene(C.ROOT / cfg["geometry"]["npz"], cfg["geometry"]["main_face_max_angle_deg"])
