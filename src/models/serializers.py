import joblib
from pathlib import Path
from ..config import settings
from ..utils.io import ensure_dir


def save_model(model, name: str):
    ensure_dir(settings.paths.artifacts)
    path = Path(settings.paths.artifacts) / name
    joblib.dump(model, path)
    return str(path)


def load_model(path: str):
    return joblib.load(path)
