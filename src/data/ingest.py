from pathlib import Path
from typing import Tuple
import logging
from ..config import settings
from ..utils.io import read_csv, ensure_dir, ingest_csv_to_parquet
import time

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)


def ingest_samples() -> Tuple[str, str, str]:
    """Ingest sample CSVs from data/sample and persist to raw_data folder as parquet.

    Returns paths to the created parquet files: (users_pq, items_pq, interactions_pq)
    """
    sample_dir = Path(settings.paths.sample_data)
    raw_dir = Path(settings.paths.raw_data)
    ensure_dir(raw_dir)

    users_csv = sample_dir / "users.csv"
    items_csv = sample_dir / "items.csv"
    interactions_csv = sample_dir / "interactions.csv"

    users_pq = raw_dir / "users.parquet"
    items_pq = raw_dir / "items.parquet"
    interactions_pq = raw_dir / "interactions.parquet"

    for src, dst in [(users_csv, users_pq), (items_csv, items_pq), (interactions_csv, interactions_pq)]:
        attempts = 0
        while attempts < settings.ingestion.retry_attempts:
            try:
                logger.info(f"Ingesting {src} -> {dst}")
                ingest_csv_to_parquet(src, dst)
                logger.info(f"Ingested {src}")
                break
            except Exception as e:
                attempts += 1
                logger.exception(f"Error ingesting {src}: {e}")
                time.sleep(settings.ingestion.retry_delay_seconds)
                if attempts >= settings.ingestion.retry_attempts:
                    raise

    return str(users_pq), str(items_pq), str(interactions_pq)


if __name__ == "__main__":
    logging.basicConfig()
    ingest_samples()
