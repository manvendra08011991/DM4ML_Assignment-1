from pydantic import BaseModel
from typing import Any, Dict
import yaml
from pathlib import Path


class PathsConfig(BaseModel):
    raw_data: str
    sample_data: str
    processed_data: str
    features: str
    artifacts: str
    runs: str


class IngestionConfig(BaseModel):
    batch_interval_days: int
    retry_attempts: int
    retry_delay_seconds: int


class ModelConfig(BaseModel):
    random_seed: int
    n_epochs: int
    test_size: float


class PrefectConfig(BaseModel):
    schedule: str


class Settings(BaseModel):
    paths: PathsConfig
    ingestion: IngestionConfig
    model: ModelConfig
    prefect: PrefectConfig


def load_config(path: str = "config/config.yml") -> Settings:
    with open(path, "r", encoding="utf-8") as f:
        raw = yaml.safe_load(f)
    return Settings(**raw)


# convenience
settings = load_config()
