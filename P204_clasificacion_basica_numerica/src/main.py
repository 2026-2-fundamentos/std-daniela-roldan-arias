"""Compara clasificación lineal y flexible excluyendo identificadores del modelo."""

from pathlib import Path
import json
import pickle
import pandas as pd
from sklearn.base import clone
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, f1_score, roc_auc_score, confusion_matrix
from sklearn.model_selection import StratifiedKFold, cross_val_score, train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC

ACTIVITY_DIR = Path(__file__).resolve().parents[1]
SEED = 42


def main():
    data = pd.read_csv(ACTIVITY_DIR / "data/wisc_bc_data.csv")
    features = data.drop(columns=["id", "diagnosis"])
    target = data["diagnosis"].eq("M").astype(int)
    train_x, test_x, train_y, test_y = train_test_split(
        features, target, stratify=target, test_size=0.25, random_state=SEED
    )
    models = {
        "base": make_pipeline(
            SimpleImputer(strategy="median"),
            StandardScaler(),
            LogisticRegression(max_iter=1000, random_state=SEED),
        ),
        "flexible": make_pipeline(
            SimpleImputer(strategy="median"),
            StandardScaler(),
            SVC(C=2, probability=True, random_state=SEED),
        ),
    }
    submission = ACTIVITY_DIR / "submission"
    submission.mkdir(exist_ok=True)
    rows = []
    details = {}
    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=SEED)
    for name, model in models.items():
        cv_auc = cross_val_score(
            clone(model), train_x, train_y, scoring="roc_auc", cv=cv
        ).mean()
        model.fit(train_x, train_y)
        prediction = model.predict(test_x)
        probability = model.predict_proba(test_x)[:, 1]
        rows.append(
            {
                "model": name,
                "cv_roc_auc": cv_auc,
                "test_accuracy": accuracy_score(test_y, prediction),
                "test_f1": f1_score(test_y, prediction),
                "test_roc_auc": roc_auc_score(test_y, probability),
            }
        )
        details[name] = {
            "confusion_matrix": confusion_matrix(test_y, prediction).tolist()
        }
        with (submission / f"{name}_estimator.pkl").open("wb") as stream:
            pickle.dump(model, stream)
    comparison = pd.DataFrame(rows)
    comparison["selected_by_cv"] = comparison["cv_roc_auc"].eq(
        comparison["cv_roc_auc"].max()
    )
    comparison.to_csv(submission / "model_comparison.csv", index=False)
    metrics = {
        "random_state": SEED,
        "train_rows": len(train_y),
        "test_rows": len(test_y),
        "positive_class": "M",
        "excluded_features": ["id", "diagnosis"],
        "features": features.columns.tolist(),
        "comparison": comparison.to_dict("records"),
        "details": details,
        "use": "Educational benchmark; not a clinical decision tool",
    }
    (submission / "metrics.json").write_text(
        json.dumps(metrics, indent=2), encoding="utf-8"
    )
    return comparison


if __name__ == "__main__":
    main()
