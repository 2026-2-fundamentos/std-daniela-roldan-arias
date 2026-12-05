from pathlib import Path
import numpy as np
import pandas as pd
from P301_air_france_447.src.main import update_after_failure

ROOT = Path(__file__).resolve().parents[1]


def test_given_unsuccessful_search_when_updating_then_unsearched_mass_increases_and_normalizes():
    cells = pd.DataFrame({"cell_id": ["A", "B"], "detection_probability": [0.8, 0.5]})
    posterior = update_after_failure(cells, np.array([0.5, 0.5]), ["A"])
    assert np.allclose(posterior, [1 / 6, 5 / 6])
    assert np.isclose(posterior.sum(), 1)


def test_given_search_plan_when_reviewing_then_respect_each_budget_and_mark_unexecuted_round():
    plan = pd.read_csv(ROOT / "submission/search_plan.csv")
    rounds = pd.read_csv(ROOT / "data/search_rounds.csv")
    assert (
        plan.groupby("round_id")["unit_cost"].sum().to_dict()
        == rounds.set_index("round_id")["budget_units"].to_dict()
    )
    assert not plan.duplicated(["round_id", "cell_id"]).any()
    assert plan.loc[plan["round_id"].eq(2), "observed_outcome"].eq("not_executed").all()
    posterior = pd.read_csv(ROOT / "submission/posterior_probabilities.csv")
    assert np.isclose(posterior["posterior_after_round_1"].sum(), 1)
    assert posterior["posterior_after_round_1"].gt(0).all()
