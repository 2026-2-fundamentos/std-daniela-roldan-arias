from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.image as mpimg

ROOT = Path(__file__).resolve().parents[1]


def test_given_cluster_deliverables_when_joined_then_preserve_every_day_and_reserved_example():
    raw = pd.read_csv(ROOT / "data/demanda_comercial.csv.gz")
    labeled = pd.read_csv(ROOT / "submission/demanda-comercial-clusters.csv")
    days = pd.read_csv(ROOT / "submission/demanda-comercial-dias.csv")
    assert len(labeled) == len(days) == len(raw)
    assert set(labeled["Fecha"]) == set(raw["Fecha"])
    assert labeled["Fecha"].is_unique
    assert labeled["reserved_example"].sum() == 1
    assert (
        labeled.loc[labeled["reserved_example"], "Fecha"].iloc[0] == raw["Fecha"].max()
    )
    hours = [f"H{hour:02d}" for hour in range(1, 25)]
    assert np.allclose(days["daily_total"], labeled[hours].sum(axis=1))


def test_given_reserved_profile_when_normalized_then_average_one_and_chosen_cluster_exists():
    profile = pd.read_csv(ROOT / "submission/perfil-recibido.csv")
    selection = pd.read_csv(ROOT / "submission/cluster-selection.csv")
    chosen = selection.loc[selection["selected"]].iloc[0]
    assert chosen["silhouette"] == selection["silhouette"].max()
    assert np.isclose(
        profile[[f"H{hour:02d}" for hour in range(1, 25)]].to_numpy().mean(), 1
    )
    assert 0 <= profile.iloc[0]["cluster"] < chosen["clusters"]
    assert (
        mpimg.imread(ROOT / "submission/demanda-comercial-perfiles.png").shape[0] > 100
    )
