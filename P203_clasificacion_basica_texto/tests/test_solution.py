from pathlib import Path
import json
import pickle
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score

ROOT = Path(__file__).resolve().parents[1]


def test_given_serialized_text_components_when_scoring_holdout_then_match_reported_accuracy():
    data = pd.read_csv(ROOT / "data/sentences.csv.gz")
    data["phrase"] = data["phrase"].str.strip()
    data = data.drop_duplicates("phrase")
    _, test_x, _, test_y = train_test_split(
        data["phrase"],
        data["target"],
        test_size=0.25,
        stratify=data["target"],
        random_state=42,
    )
    with (ROOT / "submission/vectorizer.pkl").open("rb") as stream:
        vectorizer = pickle.load(stream)
    with (ROOT / "submission/clf.pkl").open("rb") as stream:
        model = pickle.load(stream)
    metrics = json.loads((ROOT / "submission/metrics.json").read_text())
    prediction = model.predict(vectorizer.transform(test_x))
    assert accuracy_score(test_y, prediction) == metrics["accuracy"]
    assert set(prediction) <= set(data["target"])
    assert (
        vectorizer.transform(["wordneverobservedzzzz"]).shape[1] == model.n_features_in_
    )
    assert model.n_features_in_ == metrics["vocabulary_size"]
