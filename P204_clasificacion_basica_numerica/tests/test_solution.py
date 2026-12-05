from pathlib import Path
import pickle
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]


def test_given_numeric_classifiers_when_predicting_then_exclude_id_and_diagnosis():
    features = (
        pd.read_csv(ROOT / "data/wisc_bc_data.csv")
        .drop(columns=["id", "diagnosis"])
        .iloc[:3]
    )
    for name in ["base", "flexible"]:
        with (ROOT / "submission" / f"{name}_estimator.pkl").open("rb") as stream:
            model = pickle.load(stream)
        assert set(model.feature_names_in_) == set(features.columns)
        probability = model.predict_proba(features)
        assert probability.shape == (3, 2)
        assert np.allclose(probability.sum(axis=1), 1)
        assert np.isfinite(probability).all()


def test_given_comparison_when_selecting_then_choose_highest_cross_validation_auc():
    comparison = pd.read_csv(ROOT / "submission/model_comparison.csv")
    assert comparison["selected_by_cv"].sum() == 1
    assert (
        comparison.loc[comparison["selected_by_cv"], "cv_roc_auc"].iloc[0]
        == comparison["cv_roc_auc"].max()
    )
    assert comparison["test_roc_auc"].between(0.9, 1).all()
