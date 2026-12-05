"""Segmenta intereses; reserva edad, género y cohorte para descripciones posteriores."""

from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.cluster import MiniBatchKMeans
from sklearn.metrics import silhouette_score
from sklearn.preprocessing import StandardScaler
from threadpoolctl import threadpool_limits

ACTIVITY_DIR = Path(__file__).resolve().parents[1]
SEED = 42
MIN_CLUSTER_SHARE = 0.01


def main():
    raw = pd.read_csv(ACTIVITY_DIR / "data/snsdata.csv")
    interests = list(raw.columns[4:])
    if raw[interests].isna().any().any() or raw[interests].lt(0).any().any():
        raise ValueError("Interests must be nonnegative counts without missing values")
    # Log dampens extreme counts; demographics are not used to form clusters.
    features = StandardScaler().fit_transform(np.log1p(raw[interests]))
    candidates = []
    models = {}
    with threadpool_limits(limits=1):
        for clusters in range(2, 7):
            model = MiniBatchKMeans(
                n_clusters=clusters, n_init=10, batch_size=1024, random_state=SEED
            )
            labels = model.fit_predict(features)
            counts = np.bincount(labels, minlength=clusters)
            score = silhouette_score(
                features, labels, sample_size=min(1500, len(raw)), random_state=SEED
            )
            candidates.append(
                {
                    "clusters": clusters,
                    "silhouette": score,
                    "minimum_cluster_share": counts.min() / len(raw),
                }
            )
            models[clusters] = model
    selection = pd.DataFrame(candidates)
    eligible = selection[selection["minimum_cluster_share"].ge(MIN_CLUSTER_SHARE)]
    if eligible.empty:
        raise ValueError(
            "No candidate meets minimum cluster size; revise segmentation assumptions"
        )
    chosen = int(eligible.loc[eligible["silhouette"].idxmax(), "clusters"])
    selection["selected"] = selection["clusters"].eq(chosen)
    segmented = raw.copy()
    segmented["record_id"] = np.arange(len(raw))
    segmented["cluster"] = models[chosen].labels_
    segmented["gender"] = segmented["gender"].fillna("Unknown")
    # Invalid ages are left missing; do not fabricate ages for these records.
    segmented["age"] = segmented["age"].where(segmented["age"].between(13, 25))
    groups = segmented.groupby("cluster")
    sizes = groups.size().rename("rows").reset_index()
    sizes["share"] = sizes["rows"] / len(segmented)
    profiles = groups[interests + ["age", "friends"]].mean()
    profiles["known_age_rows"] = groups["age"].count()
    overall = raw[interests].mean()
    lift = profiles[interests].div(overall.replace(0, np.nan), axis=1)
    top = []
    for cluster in profiles.index:
        for rank, interest in enumerate(lift.loc[cluster].nlargest(5).index, start=1):
            top.append(
                {
                    "cluster": cluster,
                    "rank": rank,
                    "interest": interest,
                    "mean_count": profiles.loc[cluster, interest],
                    "lift_vs_population": lift.loc[cluster, interest],
                }
            )
    submission = ACTIVITY_DIR / "submission"
    submission.mkdir(exist_ok=True)
    segmented.to_csv(submission / "segmented.csv", index=False)
    profiles.to_csv(submission / "cluster_profiles.csv")
    sizes.to_csv(submission / "cluster_sizes.csv", index=False)
    for column, filename in [
        ("gender", "gender_profiles.csv"),
        ("gradyear", "gradyear_profiles.csv"),
    ]:
        table = (
            segmented.groupby(["cluster", column]).size().rename("rows").reset_index()
        )
        table["share_within_cluster"] = table["rows"] / table.groupby("cluster")[
            "rows"
        ].transform("sum")
        table.to_csv(submission / filename, index=False)
    pd.DataFrame(top).to_csv(submission / "top_interests.csv", index=False)
    selection.to_csv(submission / "cluster_selection.csv", index=False)
    return sizes


if __name__ == "__main__":
    main()
