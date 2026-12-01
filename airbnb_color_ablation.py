"""Compare whether a listing colour feature improves held-out price predictions."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestRegressor
from sklearn.impute import SimpleImputer
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_absolute_error, mean_squared_error
from sklearn.model_selection import GroupShuffleSplit, train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

NUMERIC = ["bedrooms", "bathrooms", "accommodates"]
CATEGORICAL = ["room_type", "neighbourhood"]
COLOUR = "dominant_color"
SEED = 3011


def simulated_listings(n=1000):
    rng = np.random.default_rng(SEED)
    bedrooms = rng.integers(1, 5, n)
    bathrooms = rng.integers(1, 4, n)
    accommodates = bedrooms * 2 + rng.integers(0, 3, n)
    entire = rng.random(n) < 0.65
    central = rng.random(n) < 0.45
    warm = rng.random(n) < np.where(central, 0.70, 0.30)
    price = (35 + 24 * bedrooms + 13 * bathrooms + 35 * entire + 27 * central
             + 3 * warm * entire + rng.normal(0, 24, n))
    return pd.DataFrame({
        "price": price.clip(min=10),
        "bedrooms": bedrooms,
        "bathrooms": bathrooms,
        "accommodates": accommodates,
        "room_type": np.where(entire, "entire", "private"),
        "neighbourhood": np.where(central, "central", "outer"),
        COLOUR: np.where(warm, "warm", "cool"),
    })


def prepare(frame):
    required = ["price", *NUMERIC, *CATEGORICAL, COLOUR]
    missing = set(required) - set(frame.columns)
    if missing:
        raise ValueError(f"Missing columns: {', '.join(sorted(missing))}")
    frame = frame.copy()
    for column in ["price", *NUMERIC]:
        frame[column] = pd.to_numeric(frame[column], errors="coerce")
    frame = frame[frame["price"].gt(0) & np.isfinite(frame["price"])].reset_index(drop=True)
    if len(frame) < 20:
        raise ValueError("Expected at least 20 listings with valid positive prices.")
    return frame


def split(frame):
    if "host_id" in frame and frame["host_id"].notna().all() and frame["host_id"].nunique() > 1:
        splitter = GroupShuffleSplit(n_splits=1, test_size=0.25, random_state=SEED)
        train, holdout = next(splitter.split(frame, groups=frame["host_id"]))
        return train, holdout, "host-grouped holdout"
    train, holdout = train_test_split(np.arange(len(frame)), test_size=0.25, random_state=SEED)
    return train, holdout, "row-level holdout"


def model_pipeline(model, categories):
    numeric = Pipeline([
        ("impute", SimpleImputer(strategy="median")),
        ("scale", StandardScaler()),
    ])
    categorical = Pipeline([
        ("impute", SimpleImputer(strategy="most_frequent")),
        ("encode", OneHotEncoder(handle_unknown="ignore")),
    ])
    return Pipeline([
        ("prepare", ColumnTransformer([
            ("numeric", numeric, NUMERIC),
            ("categorical", categorical, categories),
        ])),
        ("model", model),
    ])


def evaluate(frame):
    train, holdout, split_label = split(frame)
    print(f"{len(train)} training listings; {len(holdout)} test listings ({split_label})")
    y = frame["price"]
    rows = []
    models = {
        "Ridge": lambda: Ridge(alpha=1),
        "Random forest": lambda: RandomForestRegressor(
            n_estimators=150, min_samples_leaf=8, random_state=SEED
        ),
    }
    for name, make_model in models.items():
        metrics = []
        for categories in (CATEGORICAL, [*CATEGORICAL, COLOUR]):
            pipe = model_pipeline(make_model(), categories)
            x = frame[[*NUMERIC, *categories]]
            pipe.fit(x.iloc[train], y.iloc[train])
            prediction = pipe.predict(x.iloc[holdout])
            metrics.append(np.array([
                mean_absolute_error(y.iloc[holdout], prediction),
                np.sqrt(mean_squared_error(y.iloc[holdout], prediction)),
            ]))
        for features, values in zip(("baseline", "with colour", "change"), [*metrics, metrics[1]-metrics[0]]):
            rows.append((name, features, *values))
    return pd.DataFrame(rows, columns=["model", "features", "MAE", "RMSE"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--csv", type=Path)
    args = parser.parse_args()
    print("Input:", "supplied CSV" if args.csv else "simulated listings")
    data = pd.read_csv(args.csv) if args.csv else simulated_listings()
    print(evaluate(prepare(data)).to_string(index=False, float_format=lambda x: f"{x:.3f}"))
