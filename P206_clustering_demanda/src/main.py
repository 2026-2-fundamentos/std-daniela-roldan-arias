"""Agrupa perfiles horarios normalizados y asigna el último día como ejemplo reservado."""

from pathlib import Path
import numpy as np
import pandas as pd
from matplotlib.figure import Figure
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score
from threadpoolctl import threadpool_limits

ACTIVITY_DIR = Path(__file__).resolve().parents[1]
SEED = 42
HOURS = [f"H{hour:02d}" for hour in range(1, 25)]


def save_plot(submission, filename, draw):
    figure = Figure(figsize=(11, 6))
    axis = figure.subplots()
    draw(axis)
    figure.tight_layout()
    figure.savefig(submission / filename, dpi=130)


def main():
    raw = pd.read_csv(ACTIVITY_DIR / "data/demanda_comercial.csv.gz")
    raw["Fecha"] = pd.to_datetime(raw["Fecha"], format="%Y-%m-%d")
    raw = raw.sort_values("Fecha").reset_index(drop=True)
    if (
        raw["Fecha"].duplicated().any()
        or raw[HOURS].isna().any().any()
        or raw[HOURS].le(0).any().any()
    ):
        raise ValueError("Expected unique dates and strictly positive hourly demand")
    normalized = raw[HOURS].div(raw[HOURS].mean(axis=1), axis=0)
    train = normalized.iloc[:-1]
    candidates = []
    fitted = {}
    with threadpool_limits(limits=1):
        for clusters in range(2, 9):
            model = KMeans(n_clusters=clusters, n_init=20, random_state=SEED).fit(train)
            score = silhouette_score(
                train,
                model.labels_,
                sample_size=min(1000, len(train)),
                random_state=SEED,
            )
            candidates.append(
                {"clusters": clusters, "silhouette": score, "inertia": model.inertia_}
            )
            fitted[clusters] = model
        selection = pd.DataFrame(candidates)
        chosen = int(selection.loc[selection["silhouette"].idxmax(), "clusters"])
        model = fitted[chosen]
        labels = model.predict(normalized)
        received_distances = model.transform(normalized.iloc[[-1]])[0]
    selection["selected"] = selection["clusters"].eq(chosen)
    submission = ACTIVITY_DIR / "submission"
    submission.mkdir(exist_ok=True)
    selection.to_csv(submission / "cluster-selection.csv", index=False)
    labeled = raw.copy()
    labeled["cluster"] = labels
    labeled["reserved_example"] = labeled.index == len(labeled) - 1
    labeled.to_csv(submission / "demanda-comercial-clusters.csv", index=False)
    daily = pd.DataFrame(
        {
            "Fecha": raw["Fecha"],
            "daily_total": raw[HOURS].sum(axis=1),
            "daily_mean": raw[HOURS].mean(axis=1),
            "peak_demand": raw[HOURS].max(axis=1),
            "peak_hour": raw[HOURS].idxmax(axis=1),
            "weekday": raw["Fecha"].dt.dayofweek,
            "cluster": labels,
            "reserved_example": labeled["reserved_example"],
        }
    )
    daily.to_csv(submission / "demanda-comercial-dias.csv", index=False)
    received = normalized.iloc[[-1]].copy()
    received.insert(0, "Fecha", raw["Fecha"].iloc[-1])
    received["cluster"] = labels[-1]
    received["distance_to_centroid"] = received_distances[labels[-1]]
    received["source"] = (
        "Last observed day reserved from fitting; not an external forecast"
    )
    received.to_csv(submission / "perfil-recibido.csv", index=False)

    def demand_plot(axis):
        axis.plot(raw["Fecha"], daily["daily_total"], linewidth=0.8)
        axis.set(
            xlabel="Fecha",
            ylabel="Suma de demanda horaria (unidades originales)",
            title="Demanda comercial diaria",
        )

    def centers_plot(axis):
        for cluster, center in enumerate(model.cluster_centers_):
            axis.plot(range(1, 25), center, label=f"Cluster {cluster}")
        axis.set(
            xlabel="Hora",
            ylabel="Demanda / media diaria",
            title="Centroides de perfiles horarios",
        )
        axis.legend()

    def examples_plot(axis):
        for cluster in range(chosen):
            positions = np.flatnonzero(model.labels_ == cluster)[:2]
            for index in positions:
                axis.plot(
                    range(1, 25),
                    train.iloc[index],
                    alpha=0.6,
                    label=f"C{cluster}: {raw.Fecha.iloc[index].date()}",
                )
        axis.set(
            xlabel="Hora",
            ylabel="Demanda / media diaria",
            title="Días de ejemplo por cluster",
        )
        axis.legend(fontsize="small")

    save_plot(submission, "demanda-comercial.png", demand_plot)
    save_plot(submission, "demanda-comercial-perfiles.png", centers_plot)
    save_plot(submission, "demanda-comercial-patrones-ejemplo.png", examples_plot)
    return selection


if __name__ == "__main__":
    main()
