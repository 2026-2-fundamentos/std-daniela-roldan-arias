from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]


def test_given_segments_when_aggregating_sizes_then_preserve_all_customers():
    segmented = pd.read_csv(ROOT / "submission/segmented.csv")
    sizes = pd.read_csv(ROOT / "submission/cluster_sizes.csv")
    assert len(segmented) == sizes["rows"].sum() == 30000
    assert segmented["record_id"].is_unique
    assert (
        segmented.groupby("cluster").size().to_dict()
        == sizes.set_index("cluster")["rows"].to_dict()
    )
    assert np.isclose(sizes["share"].sum(), 1)
    assert segmented["age"].dropna().between(13, 25).all()
    for filename in ["gender_profiles.csv", "gradyear_profiles.csv"]:
        profiles = pd.read_csv(ROOT / "submission" / filename)
        assert np.allclose(profiles.groupby("cluster")["share_within_cluster"].sum(), 1)
        assert profiles["rows"].sum() == len(segmented)


def test_given_top_interests_when_describing_clusters_then_report_five_per_cluster():
    top = pd.read_csv(ROOT / "submission/top_interests.csv")
    sizes = pd.read_csv(ROOT / "submission/cluster_sizes.csv")
    assert set(top["cluster"]) == set(sizes["cluster"])
    assert top.groupby("cluster").size().eq(5).all()
    assert top["lift_vs_population"].gt(0).all()
