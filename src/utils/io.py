import pandas as pd
from pathlib import Path
from typing import Union
import os


def ensure_dir(path: Union[str, Path]):
    Path(path).mkdir(parents=True, exist_ok=True)


def read_csv(path: Union[str, Path], **kwargs) -> pd.DataFrame:
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"CSV not found: {path}")
    return pd.read_csv(path, **kwargs)


def write_parquet(df: pd.DataFrame, path: Union[str, Path], index: bool = False):
    ensure_dir(Path(path).parent)
    df.to_parquet(path, index=index)


def read_parquet(path: Union[str, Path]) -> pd.DataFrame:
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"Parquet not found: {path}")
    return pd.read_parquet(path)


def list_files(path: Union[str, Path]):
    p = Path(path)
    if not p.exists():
        return []
    return [str(x) for x in p.iterdir() if x.is_file()]


# Lightweight CSV ingestion helper that returns DataFrame and logs basic info
def ingest_csv_to_parquet(csv_path: Union[str, Path], parquet_path: Union[str, Path]):
    df = read_csv(csv_path)
    write_parquet(df, parquet_path)
    return df
