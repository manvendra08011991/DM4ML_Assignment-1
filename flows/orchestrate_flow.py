from prefect import flow, task
import logging
from src.data.ingest import ingest_samples
from src.data.validate import validate_all
from src.transform.features import build_basic_features, build_interaction_matrix
from src.store.feature_store import SimpleFeatureStore
from src.models.train import train_simple_ranking

logger = logging.getLogger(__name__)
logging.basicConfig()


@task(retries=2, retry_delay_seconds=10)
def task_ingest():
    return ingest_samples()


@task()
def task_validate():
    return validate_all()


@task()
def task_features():
    u, i = build_basic_features()
    im = build_interaction_matrix()
    return True


@task()
def task_train():
    model_path, meta = train_simple_ranking()
    return model_path, meta


@flow(name="recomart_pipeline")
def recomart_flow():
    logger.info("Starting RecoMart flow")
    task_ingest()
    task_validate()
    task_features()
    out = task_train()
    logger.info(f"Flow completed. Model: {out}")


if __name__ == "__main__":
    recomart_flow()
