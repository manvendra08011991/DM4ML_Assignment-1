from pathlib import Path
import pandas as pd
from typing import Optional
from ..config import settings
from ..utils.io import read_parquet, write_parquet, ensure_dir
import logging

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)


class SimpleFeatureStore:
    """A tiny local feature store that saves features as parquet files under features/"""

    def __init__(self, base_path: Optional[str] = None):
        self.base = Path(base_path) if base_path else Path(settings.paths.features)
        ensure_dir(self.base)

    def persist(self, df: pd.DataFrame, name: str):
        path = self.base / f"{name}.parquet"
        write_parquet(df, path, index=False)
        logger.info(f"Persisted feature {name} -> {path}")
        return str(path)

    def load(self, name: str) -> pd.DataFrame:
        path = self.base / f"{name}.parquet"
        return read_parquet(path)


if __name__ == "__main__":
    logging.basicConfig()
    store = SimpleFeatureStore()
    # Demo: load user features if present
    try:
        df = store.load("user_features")
        print(df.head())
    except Exception as e:
        print("No features found yet", e)
