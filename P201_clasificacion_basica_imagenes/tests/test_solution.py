from pathlib import Path
import json
import pickle
import numpy as np
from sklearn.datasets import load_digits
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score

ROOT = Path(__file__).resolve().parents[1]


def test_given_saved_digits_classifier_when_evaluating_holdout_then_metrics_match():
    digits = load_digits()
    _, test_x, _, test_y = train_test_split(
        digits.data,
        digits.target,
        test_size=0.25,
        stratify=digits.target,
        random_state=42,
    )
    with (ROOT / "submission/estimator.pkl").open("rb") as stream:
        model = pickle.load(stream)
    metrics = json.loads((ROOT / "submission/metrics.json").read_text())
    assert accuracy_score(test_y, model.predict(test_x)) == metrics["accuracy"]
    assert metrics["accuracy"] > 0.9
    assert np.array(metrics["confusion_matrix"]).sum() == len(test_y)
    assert model.n_features_in_ == 64
