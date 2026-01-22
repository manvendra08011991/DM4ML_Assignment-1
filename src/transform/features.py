import pandas as pd
from typing import Tuple
from ..data.validate import load_raw_data
from ..config import settings
from ..utils.io import write_parquet, ensure_dir
import numpy as np
import logging

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)


def build_basic_features() -> Tuple[pd.DataFrame, pd.DataFrame]:
    """Builds simple user and item level features from raw tables.

    Returns:
        user_features (DataFrame): user_id, activity_count, avg_rating
        item_features (DataFrame): item_id, popularity, avg_rating
    """
    users, items, interactions = load_raw_data()

    # user activity
    activity = interactions.groupby("user_id").size().rename("activity_count").reset_index()

    # user avg rating
    user_ratings = interactions[~interactions["rating"].isna()].groupby("user_id")["rating"].mean().rename("avg_rating").reset_index()

    user_features = users[["user_id", "signup_date", "age", "gender"]].merge(activity, on="user_id", how="left").merge(user_ratings, on="user_id", how="left")
    user_features["activity_count"] = user_features["activity_count"].fillna(0).astype(int)
    user_features["avg_rating"] = user_features["avg_rating"].fillna(user_features["avg_rating"].mean())

    # item popularity and avg rating
    popularity = interactions.groupby("item_id").size().rename("popularity").reset_index()
    item_ratings = interactions[~interactions["rating"].isna()].groupby("item_id")["rating"].mean().rename("avg_rating").reset_index()

    item_features = items[["item_id", "title", "category", "price"]].merge(popularity, on="item_id", how="left").merge(item_ratings, on="item_id", how="left")
    item_features["popularity"] = item_features["popularity"].fillna(0).astype(int)
    item_features["avg_rating"] = item_features["avg_rating"].fillna(item_features["avg_rating"].mean())

    logger.info(f"Built {len(user_features)} user features and {len(item_features)} item features")

    # persist features
    features_dir = settings.paths.features
    ensure_dir(features_dir)
    user_feat_path = f"{features_dir}/user_features.parquet"
    item_feat_path = f"{features_dir}/item_features.parquet"
    write_parquet(user_features, user_feat_path, index=False)
    write_parquet(item_features, item_feat_path, index=False)

    return user_features, item_features


def build_interaction_matrix(threshold_event_types=None):
    """Creates a simple user-item interaction matrix (implicit weights).

    Returns:
        interactions_df (DataFrame): columns user_id, item_id, weight
    """
    if threshold_event_types is None:
        # weight by event type: view=1, cart=3, purchase=5, rating=rating_value
        weights = {"view": 1.0, "cart": 3.0, "purchase": 5.0, "rating": None}
    else:
        weights = threshold_event_types

    users, items, interactions = load_raw_data()

    def map_weight(row):
        if row["event_type"] == "rating":
            return float(row["rating"]) if not pd.isna(row["rating"]) else 0.0
        return weights.get(row["event_type"], 0.0)

    interactions["weight"] = interactions.apply(map_weight, axis=1)
    # aggregate
    agg = interactions.groupby(["user_id", "item_id"])['weight'].sum().reset_index()
    # normalize weights (optional)
    agg['weight'] = agg['weight'] / (agg['weight'].max() if agg['weight'].max() > 0 else 1)

    # persist
    ensure_dir(settings.paths.processed_data)
    path = f"{settings.paths.processed_data}/interaction_matrix.parquet"
    write_parquet(agg, path, index=False)
    logger.info(f"Built interaction matrix with {len(agg)} rows")
    return agg


if __name__ == "__main__":
    logging.basicConfig()
    build_basic_features()
    build_interaction_matrix()
