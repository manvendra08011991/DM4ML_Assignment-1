import pandas as pd
from sklearn.model_selection import train_test_split
import lightgbm as lgb
import joblib
from ..config import settings
from ..utils.io import read_parquet, ensure_dir, write_parquet
from ..store.feature_store import SimpleFeatureStore
import logging
import time

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)


def train_simple_ranking(interactions_path: str = None, model_name: str = None):
    """Train a simple LightGBM ranking/regression model using the interaction matrix.

    interactions_path: path to interaction matrix parquet
    returns: model_path, metrics dict
    """
    if interactions_path is None:
        interactions_path = f"{settings.paths.processed_data}/interaction_matrix.parquet"
    df = read_parquet(interactions_path)

    # create simple features from user/item IDs (toy example: one-hot or id mapping)
    # For small demo, we'll compute user mean weight and item mean weight as features
    user_mean = df.groupby('user_id')['weight'].mean().rename('user_mean').reset_index()
    item_mean = df.groupby('item_id')['weight'].mean().rename('item_mean').reset_index()

    df = df.merge(user_mean, on='user_id', how='left').merge(item_mean, on='item_id', how='left')

    X = df[['user_mean', 'item_mean']]
    y = df['weight']

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=settings.model.test_size, random_state=settings.model.random_seed)

    train_data = lgb.Dataset(X_train, label=y_train)
    valid_data = lgb.Dataset(X_test, label=y_test, reference=train_data)

    params = {
        'objective': 'regression',
        'metric': 'rmse',
        'verbosity': -1,
        'seed': settings.model.random_seed
    }

    # Use callbacks for early stopping and to suppress verbose evaluation output.
    # This is compatible across LightGBM versions where the `early_stopping_rounds`
    # keyword may not be supported on `lgb.train`.
    bst = lgb.train(
        params,
        train_data,
        num_boost_round=100,
        valid_sets=[valid_data],
        callbacks=[
            lgb.early_stopping(10),
            lgb.log_evaluation(period=0),
        ],
    )

    # evaluate
    preds = bst.predict(X_test)
    rmse = ((preds - y_test) ** 2).mean() ** 0.5

    # persist model
    ensure_dir(settings.paths.artifacts)
    model_name = model_name or f"lgb_model_{int(time.time())}.pkl"
    model_path = f"{settings.paths.artifacts}/{model_name}"
    joblib.dump(bst, model_path)

    metrics = {"rmse": float(rmse)}
    logger.info(f"Trained model saved to {model_path} with metrics {metrics}")

    # record run metadata
    run_meta = {"model_path": model_path, "metrics": metrics}
    return model_path, run_meta


if __name__ == "__main__":
    logging.basicConfig()
    print(train_simple_ranking())
