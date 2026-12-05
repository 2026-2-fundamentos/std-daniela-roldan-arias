"""Asignación pedagógica de cupos con valoración explícita, capacidad y pisos por grado."""

from pathlib import Path
import json
import pandas as pd

ACTIVITY_DIR = Path(__file__).resolve().parents[1]
GRADES = [1, 2, 3]


def assess(options):
    assessment = options.copy()
    assessment["allocated_slots"] = sum(
        assessment[f"grade_{grade}_slots"] for grade in GRADES
    )
    assessment["expected_value"] = sum(
        assessment[f"grade_{grade}_slots"] * assessment[f"value_grade_{grade}"]
        for grade in GRADES
    )
    assessment["within_capacity"] = assessment["allocated_slots"].le(
        assessment["total_slots"]
    )
    assessment["respects_floor"] = pd.concat(
        [
            assessment[f"grade_{grade}_slots"].ge(assessment["min_slots_per_grade"])
            for grade in GRADES
        ],
        axis=1,
    ).all(axis=1)
    assessment["integer_nonnegative"] = pd.concat(
        [
            assessment[f"grade_{grade}_slots"].ge(0)
            & assessment[f"grade_{grade}_slots"].mod(1).eq(0)
            for grade in GRADES
        ],
        axis=1,
    ).all(axis=1)
    assessment["feasible"] = (
        assessment["within_capacity"]
        & assessment["respects_floor"]
        & assessment["integer_nonnegative"]
    )
    return assessment


def main():
    options = pd.read_csv(ACTIVITY_DIR / "data/policy_options.csv")
    source = json.loads((ACTIVITY_DIR / "data/source.json").read_text())
    assessment = assess(options)
    feasible = assessment[assessment["feasible"]].sort_values(
        ["expected_value", "policy_id"], ascending=[False, True]
    )
    if feasible.empty:
        raise ValueError("No feasible allocation")
    selected = feasible.iloc[0]
    recommendation = selected.to_frame().T
    recommendation["reason"] = (
        "Highest expected value among supplied policies subject to total capacity and per-grade floor"
    )
    recommendation["data_status"] = source["data_status"]
    recommendation["limitation"] = source["limitation"]
    contract = {
        "policy_id": selected["policy_id"],
        "decision_owner": "Education planning team (proposed classroom role)",
        "decision_cadence": "Before each allocation cohort",
        "execution_mode": "Human-approved pedagogical simulation",
        "objective": "Maximize sum of slots per grade times hypothetical value per grade",
        "capacity_constraint": {"maximum_slots": int(selected["total_slots"])},
        "allocation": {
            f"grade_{grade}": int(selected[f"grade_{grade}_slots"]) for grade in GRADES
        },
        "exposure_safeguard": {
            "minimum_slots_per_grade": int(selected["min_slots_per_grade"])
        },
        "exception_rule": "Stop if capacity, integrality or minimum allocation constraints fail",
        "review_trigger": "Recompute when values, capacity, minimum floors or evidence change",
        "outcome_metric": [
            "allocated_slots",
            "expected_value",
            "minimum_grade_allocation",
        ],
        "source_type": source["source_type"],
        "limitation": source["limitation"],
    }
    submission = ACTIVITY_DIR / "submission"
    submission.mkdir(exist_ok=True)
    assessment.to_csv(submission / "policy_assessment.csv", index=False)
    recommendation.to_csv(submission / "policy_recommendation.csv", index=False)
    (submission / "policy_contract.json").write_text(
        json.dumps(contract, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    return assessment


if __name__ == "__main__":
    main()
