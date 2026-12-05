from pathlib import Path
import pandas as pd
from P300_encuadre_analitico_de_decisiones.src.main import assess

ROOT = Path(__file__).resolve().parents[1]


def test_given_more_profitable_but_infeasible_policy_when_comparing_then_exclude_it():
    options = pd.read_csv(ROOT / "data/policy_options.csv")
    options.loc[options["policy_id"].eq("P3"), "expected_conversion"] = 1.0
    assessed = assess(options).set_index("policy_id")
    assert not assessed.loc["P3", "feasible"]
    assert assessed.loc["P2", "feasible"]


def test_given_supplied_case_when_recommending_then_choose_feasible_p2():
    brief = pd.read_csv(ROOT / "submission/decision_brief.csv")
    assert brief.iloc[0]["policy_id"] == "P2"
    assert brief.iloc[0]["expected_net_value"] == 17700
    assert brief.iloc[0]["value_gap_to_next_feasible"] == 60
