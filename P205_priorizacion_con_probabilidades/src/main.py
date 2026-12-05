"""Audita calibración, carga de revisión y diferencias por códigos de grupo."""

from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.metrics import brier_score_loss, confusion_matrix

ACTIVITY_DIR = Path(__file__).resolve().parents[1]
REVIEW_THRESHOLD = 0.30
BIN_COUNT = 10


def threshold_metrics(data, threshold):
    observed = data["observed_default"]
    flagged = data["default_probability"].ge(threshold)
    tn, fp, fn, tp = confusion_matrix(observed, flagged, labels=[0, 1]).ravel()
    return {
        "threshold": threshold,
        "rows": len(data),
        "review_count": int(flagged.sum()),
        "review_share": float(flagged.mean()),
        "true_positives": int(tp),
        "false_positives": int(fp),
        "true_negatives": int(tn),
        "false_negatives": int(fn),
        "precision": float(tp / (tp + fp)) if tp + fp else 0.0,
        "recall": float(tp / (tp + fn)) if tp + fn else 0.0,
        "false_positive_rate": float(fp / (fp + tn)) if fp + tn else 0.0,
    }


def main():
    data = pd.read_csv(ACTIVITY_DIR / "data/risk_predictions.csv")
    if data.isna().any().any() or data["application_id"].duplicated().any():
        raise ValueError("Missing values or duplicate application IDs")
    if (
        not data["default_probability"].between(0, 1).all()
        or not data["observed_default"].isin([0, 1]).all()
    ):
        raise ValueError("Invalid probabilities or outcomes")
    data["probability_bin"] = pd.qcut(
        data["default_probability"], BIN_COUNT, duplicates="drop"
    )
    calibration = (
        data.groupby("probability_bin", observed=True)
        .agg(
            rows=("application_id", "size"),
            mean_probability=("default_probability", "mean"),
            observed_default_rate=("observed_default", "mean"),
            min_probability=("default_probability", "min"),
            max_probability=("default_probability", "max"),
        )
        .reset_index()
    )
    calibration["calibration_gap"] = (
        calibration["mean_probability"] - calibration["observed_default_rate"]
    )
    calibration["overall_brier_score"] = brier_score_loss(
        data["observed_default"], data["default_probability"]
    )
    thresholds = np.unique(np.append(np.linspace(0, 1, 21), REVIEW_THRESHOLD))
    tradeoff = pd.DataFrame(
        [threshold_metrics(data, threshold) for threshold in thresholds]
    )
    tradeoff["example_operating_point"] = np.isclose(
        tradeoff["threshold"], REVIEW_THRESHOLD
    )
    groups = []
    for code, group in data.groupby("sex"):
        row = threshold_metrics(group, REVIEW_THRESHOLD)
        row.update(
            {
                "sex_code": int(code),
                "observed_default_rate": group["observed_default"].mean(),
                "mean_probability": group["default_probability"].mean(),
                "brier_score": brier_score_loss(
                    group["observed_default"], group["default_probability"]
                ),
            }
        )
        groups.append(row)
    submission = ACTIVITY_DIR / "submission"
    submission.mkdir(exist_ok=True)
    calibration.to_csv(submission / "calibration_summary.csv", index=False)
    tradeoff.to_csv(submission / "threshold_tradeoff.csv", index=False)
    pd.DataFrame(groups).to_csv(submission / "group_review.csv", index=False)
    return tradeoff


if __name__ == "__main__":
    main()
