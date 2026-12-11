"""Project paths — import this first in apps so src modules resolve."""

from __future__ import annotations

import os
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_ROOT = PROJECT_ROOT / "src"
DATA_DIR = PROJECT_ROOT / "data"
INPUT_DIR = DATA_DIR / "input"
FINAL_DIR = DATA_DIR / "final"
TRAINING_DIR = DATA_DIR / "training"
MODELS_DIR = PROJECT_ROOT / "models"

for _path in (INPUT_DIR, FINAL_DIR, TRAINING_DIR, MODELS_DIR):
    _path.mkdir(parents=True, exist_ok=True)


def setup_path() -> Path:
    """Add src/ to sys.path so `from digitization import ...` works."""
    root = str(SRC_ROOT)
    if root not in sys.path:
        sys.path.insert(0, root)
    return PROJECT_ROOT


def stemi_model_path() -> Path:
    """CNN-LSTM model: env var > models/ folder > legacy Downloads path."""
    env = os.environ.get("STEMI_MODEL_PATH")
    if env:
        return Path(env)
    local = MODELS_DIR / "stemi_model.h5"
    if local.is_file():
        return local
    legacy = Path.home() / "Downloads" / "BACKUPfinal_cnn_lstm_stemi_model.h5"
    return legacy


def load_env(path: Path | None = None) -> None:
    """Load KEY=VALUE lines from the project's .env into os.environ (no overrides)."""
    env_file = path or PROJECT_ROOT / ".env"
    if not env_file.is_file():
        return
    for line in env_file.read_text().splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


def require_env(name: str) -> str:
    """Return an environment variable, or fail with a clear message."""
    value = os.environ.get(name)
    if not value:
        raise RuntimeError(f"{name} is not set. Add it to .env (see .env.example).")
    return value


setup_path()
load_env()
