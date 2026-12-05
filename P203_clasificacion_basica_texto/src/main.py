"""Sentimiento financiero con TF-IDF ajustado solo sobre entrenamiento."""

from pathlib import Path
import json
import pickle
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score,
)
from sklearn.model_selection import train_test_split

ACTIVITY_DIR = Path(__file__).resolve().parents[1]
SEED = 42


def main():
    data = pd.read_csv(ACTIVITY_DIR / "data/sentences.csv.gz")
    data["phrase"] = data["phrase"].str.strip()
    conflicts = data.groupby("phrase")["target"].nunique()
    if conflicts.gt(1).any():
        raise ValueError("Conflicting labels for identical phrases")
    data = data.drop_duplicates("phrase")
    train_x, test_x, train_y, test_y = train_test_split(
        data["phrase"],
        data["target"],
        test_size=0.25,
        stratify=data["target"],
        random_state=SEED,
    )
    vectorizer = TfidfVectorizer(
        ngram_range=(1, 2), min_df=2, sublinear_tf=True, strip_accents="unicode"
    )
    train_matrix = vectorizer.fit_transform(train_x)
    model = LogisticRegression(
        max_iter=1000, class_weight="balanced", random_state=SEED
    )
    model.fit(train_matrix, train_y)
    predicted = model.predict(vectorizer.transform(test_x))
    metrics = {
        "random_state": SEED,
        "train_rows": len(train_y),
        "test_rows": len(test_y),
        "vocabulary_size": len(vectorizer.vocabulary_),
        "labels": model.classes_.tolist(),
        "accuracy": accuracy_score(test_y, predicted),
        "macro_f1": f1_score(test_y, predicted, average="macro"),
        "majority_baseline_accuracy": float(test_y.eq(train_y.mode().iloc[0]).mean()),
        "confusion_matrix": confusion_matrix(
            test_y, predicted, labels=model.classes_
        ).tolist(),
        "classification_report": classification_report(
            test_y, predicted, output_dict=True, zero_division=0
        ),
    }
    submission = ACTIVITY_DIR / "submission"
    submission.mkdir(exist_ok=True)
    for filename, artifact in [("clf.pkl", model), ("vectorizer.pkl", vectorizer)]:
        with (submission / filename).open("wb") as stream:
            pickle.dump(artifact, stream)
    (submission / "metrics.json").write_text(
        json.dumps(metrics, indent=2), encoding="utf-8"
    )
    return metrics


if __name__ == "__main__":
    main()
