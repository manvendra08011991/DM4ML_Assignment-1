import pandera as pa
from pandera import Column, DataFrameSchema, Check
import pandas as pd
from ..config import settings
from ..utils.io import read_parquet, read_csv
import logging

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)


user_schema = DataFrameSchema({
    "user_id": Column(int, Check.greater_than_or_equal_to(1)),
    "signup_date": Column(pa.DateTime, nullable=False),
    "age": Column(float, nullable=True),
    "gender": Column(str, nullable=True),
})

item_schema = DataFrameSchema({
    "item_id": Column(int, Check.greater_than_or_equal_to(1)),
    "title": Column(str),
    "category": Column(str),
    "price": Column(float, Check.ge(0.0)),
})

interactions_schema = DataFrameSchema({
    "event_id": Column(str),
    "user_id": Column(int),
    "item_id": Column(int),
    "event_type": Column(str, Check.isin(["view", "cart", "purchase", "rating"])),
    "rating": Column(float, nullable=True),
    "timestamp": Column(pa.DateTime),
})


def load_raw_data():
    # Try parquet first, fall back to CSV sample
    raw_dir = settings.paths.raw_data
    try:
        users = read_parquet(f"{raw_dir}/users.parquet")
    except Exception:
        users = read_csv(settings.paths.sample_data + "/users.csv")
    try:
        items = read_parquet(f"{raw_dir}/items.parquet")
    except Exception:
        items = read_csv(settings.paths.sample_data + "/items.csv")
    try:
        interactions = read_parquet(f"{raw_dir}/interactions.parquet")
    except Exception:
        interactions = read_csv(settings.paths.sample_data + "/interactions.csv")

    # parse dates
    users["signup_date"] = pd.to_datetime(users["signup_date"], errors="coerce")
    interactions["timestamp"] = pd.to_datetime(interactions["timestamp"], errors="coerce")

    # Ensure timestamp column is timezone-naive (pandas may parse with UTC tz from 'Z' suffix).
    # Pandera expects datetime64[ns] (naive); convert tz-aware series to naive UTC.
    try:
        from pandas.api.types import is_datetime64tz_dtype

        if is_datetime64tz_dtype(interactions["timestamp"]):
            # convert to UTC then drop timezone information
            interactions["timestamp"] = interactions["timestamp"].dt.tz_convert("UTC").dt.tz_localize(None)
    except Exception:
        # Fallback: cast to naive datetime64[ns] which will drop tz info if present
        try:
            interactions["timestamp"] = interactions["timestamp"].astype("datetime64[ns]")
        except Exception:
            # leave as-is if conversion fails; validation will catch it
            pass

    return users, items, interactions


def validate_all():
    users, items, interactions = load_raw_data()
    report = {}
    try:
        user_schema.validate(users)
        report["users"] = "ok"
    except pa.errors.SchemaError as e:
        logger.exception("User schema validation failed")
        report["users"] = str(e)

    try:
        item_schema.validate(items)
        report["items"] = "ok"
    except pa.errors.SchemaError as e:
        logger.exception("Item schema validation failed")
        report["items"] = str(e)

    try:
        interactions_schema.validate(interactions)
        report["interactions"] = "ok"
    except pa.errors.SchemaError as e:
        logger.exception("Interactions schema validation failed")
        report["interactions"] = str(e)

    # additional checks
    duplicates = interactions[interactions.duplicated(subset=["event_id"])].shape[0]
    report["duplicate_event_ids"] = int(duplicates)

    missing_user_fk = interactions[~interactions["user_id"].isin(users["user_id"])].shape[0]
    missing_item_fk = interactions[~interactions["item_id"].isin(items["item_id"])].shape[0]
    report["missing_user_fk"] = int(missing_user_fk)
    report["missing_item_fk"] = int(missing_item_fk)

    logger.info(f"Validation report: {report}")
    return report


if __name__ == "__main__":
    logging.basicConfig()
    print(validate_all())
