from pathlib import Path
import json
import pandas as pd
from P302_politica_desde_evidencia_y_restricciones.src.main import assess

ROOT = Path(__file__).resolve().parents[1]


def test_given_allocation_below_floor_when_assessed_then_reject():
    options = pd.read_csv(ROOT / "data/policy_options.csv")
    options.loc[0, "grade_1_slots"] = 7
    options.loc[1, "grade_2_slots"] = 25
    result = assess(options)
    assert not result.iloc[0]["feasible"]
    assert not result.iloc[1]["feasible"]
    assert result.iloc[2]["feasible"]


def test_given_policy_recommendation_when_reading_contract_then_respect_capacity_and_floors():
    contract = json.loads((ROOT / "submission/policy_contract.json").read_text())
    assert contract["policy_id"] == "P1"
    assert (
        sum(contract["allocation"].values())
        <= contract["capacity_constraint"]["maximum_slots"]
    )
    assert (
        min(contract["allocation"].values())
        >= contract["exposure_safeguard"]["minimum_slots_per_grade"]
    )
    assert contract["source_type"] == "derived_pedagogical_case"
