from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]


def test_given_threshold_tradeoff_when_threshold_increases_then_workload_never_increases():
    data = pd.read_csv(ROOT / "data/risk_predictions.csv")
    tradeoff = pd.read_csv(ROOT / "submission/threshold_tradeoff.csv")
    assert tradeoff["review_count"].diff().dropna().le(0).all()
    assert tradeoff.iloc[0]["review_count"] == len(data)
    confusion = [
        "true_positives",
        "false_positives",
        "true_negatives",
        "false_negatives",
    ]
    assert tradeoff[confusion].sum(axis=1).eq(len(data)).all()
    assert (
        (tradeoff["true_positives"] + tradeoff["false_negatives"])
        .eq(data["observed_default"].sum())
        .all()
    )


def test_given_calibration_and_group_audits_when_weighting_then_preserve_population_totals():
    data = pd.read_csv(ROOT / "data/risk_predictions.csv")
    calibration = pd.read_csv(ROOT / "submission/calibration_summary.csv")
    groups = pd.read_csv(ROOT / "submission/group_review.csv")
    assert calibration["rows"].sum() == groups["rows"].sum() == len(data)
    expected = np.mean((data["default_probability"] - data["observed_default"]) ** 2)
    assert np.isclose(calibration.iloc[0]["overall_brier_score"], expected)
    assert np.isclose(
        np.average(groups["observed_default_rate"], weights=groups["rows"]),
        data["observed_default"].mean(),
    )
