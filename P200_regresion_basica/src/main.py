"""Regresión reproducible de MPG con preprocesamiento ajustado solo al entrenamiento."""

from pathlib import Path
import pickle
import numpy as np
import pandas as pd
from sklearn.base import clone
from sklearn.compose import ColumnTransformer, TransformedTargetRegressor
from sklearn.impute import SimpleImputer
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import KFold, cross_val_score, train_test_split
from sklearn.neural_network import MLPRegressor
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, PolynomialFeatures, StandardScaler

ACTIVITY_DIR = Path(__file__).resolve().parents[1]
SEED = 42


def preprocessor(columns, degree=1):
    numeric = Pipeline(
        [
            ("impute", SimpleImputer(strategy="median")),
            ("polynomial", PolynomialFeatures(degree=degree, include_bias=False)),
            ("scale", StandardScaler()),
        ]
    )
    return ColumnTransformer(
        [
            ("numeric", numeric, columns),
            (
                "origin",
                OneHotEncoder(handle_unknown="ignore", sparse_output=False),
                ["Origin"],
            ),
        ]
    )


def main():
    data = pd.read_csv(ACTIVITY_DIR / "data/auto_mpg.csv")
    features = data.drop(columns="MPG")
    target = data["MPG"]
    train_x, test_x, train_y, test_y = train_test_split(
        features, target, test_size=0.25, random_state=SEED
    )
    numeric = [column for column in features if column != "Origin"]
    base = preprocessor(numeric)
    flexible = preprocessor(numeric, degree=2)
    candidates = {
        "linear": Pipeline(
            [("features", clone(base)), ("regressor", Ridge(alpha=1.0))]
        ),
        "linear_flexible": Pipeline(
            [("features", clone(flexible)), ("regressor", Ridge(alpha=10.0))]
        ),
        "mlp": TransformedTargetRegressor(
            regressor=Pipeline(
                [
                    ("features", clone(base)),
                    (
                        "regressor",
                        MLPRegressor(
                            hidden_layer_sizes=(32, 16),
                            max_iter=1500,
                            early_stopping=True,
                            n_iter_no_change=40,
                            random_state=SEED,
                        ),
                    ),
                ]
            ),
            transformer=StandardScaler(),
        ),
    }
    submission = ACTIVITY_DIR / "submission"
    submission.mkdir(exist_ok=True)
    rows = []
    cv = KFold(n_splits=5, shuffle=True, random_state=SEED)
    for name, model in candidates.items():
        cv_rmse = -cross_val_score(
            model, train_x, train_y, scoring="neg_root_mean_squared_error", cv=cv
        ).mean()
        model.fit(train_x, train_y)
        prediction = model.predict(test_x)
        rows.append(
            {
                "model": name,
                "cv_rmse": cv_rmse,
                "test_rmse": np.sqrt(mean_squared_error(test_y, prediction)),
                "test_mae": mean_absolute_error(test_y, prediction),
                "test_r2": r2_score(test_y, prediction),
                "train_rows": len(train_x),
                "test_rows": len(test_x),
            }
        )
    comparison = pd.DataFrame(rows)
    comparison["selected_by_cv"] = comparison["cv_rmse"].eq(comparison["cv_rmse"].min())
    comparison.to_csv(submission / "model_comparison.csv", index=False)
    artifacts = {
        "features_preprocessor.pkl": candidates["linear"].named_steps["features"],
        "flexible_features_preprocessor.pkl": candidates["linear_flexible"].named_steps[
            "features"
        ],
        "linear_flexible_model.pkl": candidates["linear_flexible"],
        "mlp.pkl": candidates["mlp"],
    }
    for filename, model in artifacts.items():
        with (submission / filename).open("wb") as stream:
            pickle.dump(model, stream)
    return comparison


if __name__ == "__main__":
    main()
