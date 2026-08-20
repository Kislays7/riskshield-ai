"""Reusable preprocessing pipeline shared by model training and prediction."""

import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import FunctionTransformer, OneHotEncoder, StandardScaler

NUMERICAL_FEATURES = ["amount", "amount_to_average_ratio", "account_age", "failed_attempts", "transactions_last_10min", "transactions_last_hour", "average_transaction_amount", "distance_from_normal_location", "previous_chargebacks", "transaction_hour", "transaction_weekday"]
CATEGORICAL_FEATURES = ["merchant_category", "payment_method", "location"]
BOOLEAN_FEATURES = ["device_change", "location_change", "unusual_transaction_time", "new_account_indicator"]
TARGET_COLUMN = "fraud_label"


def engineer_features(dataframe: pd.DataFrame) -> pd.DataFrame:
    """Derive time features in the persisted pipeline so inference stays identical."""
    data = dataframe.copy()
    timestamp = pd.to_datetime(data["timestamp"], utc=True, errors="coerce")
    data["transaction_hour"] = timestamp.dt.hour
    data["transaction_weekday"] = timestamp.dt.dayofweek
    data["amount_to_average_ratio"] = data["amount"] / data["average_transaction_amount"].replace(0, 1)
    data["unusual_transaction_time"] = data.get("unusual_transaction_time", (timestamp.dt.hour < 5) | (timestamp.dt.hour > 23))
    data["new_account_indicator"] = data.get("new_account_indicator", data["account_age"] < 21)
    data["transactions_last_hour"] = data.get("transactions_last_hour", data["transactions_last_10min"])
    data["distance_from_normal_location"] = data.get("distance_from_normal_location", 0)
    return data


def cast_boolean_features(dataframe: pd.DataFrame) -> pd.DataFrame:
    return dataframe.astype("float64")


def build_preprocessor() -> Pipeline:
    numerical = Pipeline([("imputer", SimpleImputer(strategy="median")), ("scaler", StandardScaler())])
    categorical = Pipeline([("imputer", SimpleImputer(strategy="most_frequent")), ("encoder", OneHotEncoder(handle_unknown="ignore", sparse_output=False))])
    boolean = Pipeline([
        ("cast", FunctionTransformer(cast_boolean_features, validate=False, feature_names_out="one-to-one")),
        ("imputer", SimpleImputer(strategy="most_frequent")),
    ])
    transformer = ColumnTransformer([
        ("numerical", numerical, NUMERICAL_FEATURES),
        ("categorical", categorical, CATEGORICAL_FEATURES),
        ("boolean", boolean, BOOLEAN_FEATURES),
    ], sparse_threshold=0)
    return Pipeline([("feature_engineering", FunctionTransformer(engineer_features, validate=False)), ("columns", transformer)])
