"""Compara valor esperado y factibilidad de las políticas del caso pedagógico."""

from pathlib import Path
import pandas as pd

ACTIVITY_DIR = Path(__file__).resolve().parents[1]


def assess(options):
    assessed = options.copy()
    assessed["expected_conversions"] = (
        assessed["contacts"] * assessed["expected_conversion"]
    )
    assessed["expected_net_value"] = (
        assessed["expected_conversions"] * assessed["net_value_per_conversion"]
        - assessed["contacts"] * assessed["contact_cost"]
    )
    assessed["within_capacity"] = assessed["contacts"].le(assessed["capacity_limit"])
    assessed["within_exposure"] = assessed["high_contact_share"].le(
        assessed["max_high_contact_share"]
    )
    assessed["feasible"] = assessed["within_capacity"] & assessed["within_exposure"]
    return assessed


def main():
    options = pd.read_csv(ACTIVITY_DIR / "data/policy_options.csv")
    assessment = assess(options)
    feasible = assessment[assessment["feasible"]].sort_values(
        ["expected_net_value", "contacts"], ascending=[False, True]
    )
    if feasible.empty:
        raise ValueError("No feasible policy")
    selected = feasible.iloc[0]
    brief = selected.to_frame().T
    brief["decision"] = (
        "Pilot the highest expected net value policy within both constraints"
    )
    brief["value_gap_to_next_feasible"] = (
        selected["expected_net_value"] - feasible.iloc[1]["expected_net_value"]
        if len(feasible) > 1
        else None
    )
    brief["limitation"] = (
        "Expected conversion is a scenario parameter; no causal uplift or uncertainty estimate is supplied"
    )
    contract = pd.DataFrame(
        [
            {
                "policy_id": selected["policy_id"],
                "decision_owner": "Campaign operations lead (proposed classroom role)",
                "decision_cadence": "Per campaign batch",
                "execution_mode": "Human-approved pilot",
                "objective": "Maximize expected net value = contacts * (conversion * value - contact cost)",
                "capacity_constraint": f"contacts <= {int(selected['capacity_limit'])}",
                "exposure_safeguard": f"high_contact_share <= {selected['max_high_contact_share']}",
                "exception_rule": "Do not execute when either constraint fails or input estimates are missing",
                "review_trigger": "Recalculate after a pilot; reassess if capacity, exposure or expected conversion changes",
                "outcome_metric": "Observed net value, conversions, contact count and high-contact share",
            }
        ]
    )
    submission = ACTIVITY_DIR / "submission"
    submission.mkdir(exist_ok=True)
    assessment.to_csv(submission / "policy_assessment.csv", index=False)
    brief.to_csv(submission / "decision_brief.csv", index=False)
    contract.to_csv(submission / "policy_contract.csv", index=False)
    return assessment


if __name__ == "__main__":
    main()
