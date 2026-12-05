"""Clasifica imágenes 8x8 usando digits, incluido en scikit-learn, sin descargas."""

from pathlib import Path
import json
import pickle
from sklearn.datasets import load_digits
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score,
)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC

ACTIVITY_DIR = Path(__file__).resolve().parents[1]
SEED = 42


def main():
    digits = load_digits()
    train_x, test_x, train_y, test_y = train_test_split(
        digits.data,
        digits.target,
        test_size=0.25,
        stratify=digits.target,
        random_state=SEED,
    )
    model = make_pipeline(StandardScaler(), SVC(C=10, gamma="scale", probability=False))
    model.fit(train_x, train_y)
    predicted = model.predict(test_x)
    metrics = {
        "dataset": "sklearn.datasets.load_digits",
        "image_shape": [8, 8],
        "input_features": 64,
        "random_state": SEED,
        "train_rows": len(train_y),
        "test_rows": len(test_y),
        "accuracy": accuracy_score(test_y, predicted),
        "macro_f1": f1_score(test_y, predicted, average="macro"),
        "confusion_matrix": confusion_matrix(test_y, predicted).tolist(),
        "classification_report": classification_report(
            test_y, predicted, output_dict=True, zero_division=0
        ),
    }
    submission = ACTIVITY_DIR / "submission"
    submission.mkdir(exist_ok=True)
    with (submission / "estimator.pkl").open("wb") as stream:
        pickle.dump(model, stream)
    (submission / "metrics.json").write_text(
        json.dumps(metrics, indent=2), encoding="utf-8"
    )
    return metrics


if __name__ == "__main__":
    main()
