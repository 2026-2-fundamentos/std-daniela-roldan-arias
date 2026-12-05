from pathlib import Path
import pickle
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]


def test_given_saved_estimators_when_predicting_raw_features_then_return_finite_mpg():
    features = (
        pd.read_csv(ROOT / "data/auto_mpg.csv").drop(columns="MPG").iloc[:4].copy()
    )
    features.loc[0, "Horsepower"] = np.nan
    for filename in ["linear_flexible_model.pkl", "mlp.pkl"]:
        with (ROOT / "submission" / filename).open("rb") as stream:
            model = pickle.load(stream)
        predicted = model.predict(features)
        assert predicted.shape == (4,)
        assert np.isfinite(predicted).all()


def test_given_model_comparison_when_selecting_then_use_training_cv():
    comparison = pd.read_csv(ROOT / "submission/model_comparison.csv")
    assert len(comparison) == 3
    assert comparison["selected_by_cv"].sum() == 1
    assert (
        comparison.loc[comparison["selected_by_cv"], "cv_rmse"].iloc[0]
        == comparison["cv_rmse"].min()
    )
    assert (comparison["train_rows"] + comparison["test_rows"]).eq(398).all()
    assert comparison["test_rmse"].between(0, 20).all()
