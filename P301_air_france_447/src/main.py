"""Planificación discreta de búsqueda con actualización bayesiana tras una ronda sin hallazgo."""

from pathlib import Path
import numpy as np
import pandas as pd
from matplotlib.figure import Figure

ACTIVITY_DIR = Path(__file__).resolve().parents[1]


def choose_cells(cells, probabilities, budget, strategy="expected_detection"):
    ranked = cells.copy()
    ranked["probability"] = np.asarray(probabilities)
    ranked["expected_detection"] = (
        ranked["probability"] * ranked["detection_probability"]
    )
    column = "probability" if strategy == "highest_prior" else "expected_detection"
    if strategy == "cell_order":
        ranked = ranked.sort_values("cell_id")
    else:
        ranked = ranked.sort_values([column, "cell_id"], ascending=[False, True])
    return ranked.head(budget)


def update_after_failure(cells, probabilities, selected_ids):
    likelihood = np.where(
        cells["cell_id"].isin(selected_ids), 1 - cells["detection_probability"], 1.0
    )
    posterior = np.asarray(probabilities) * likelihood
    if posterior.sum() <= 0:
        raise ValueError("No posterior mass after the unsuccessful search")
    return posterior / posterior.sum()


def main():
    cells = pd.read_csv(ACTIVITY_DIR / "data/search_cells.csv")
    rounds = pd.read_csv(ACTIVITY_DIR / "data/search_rounds.csv")
    if (
        cells["cell_id"].duplicated().any()
        or not cells["detection_probability"].between(0, 1).all()
    ):
        raise ValueError("Invalid cell identifiers or detection probabilities")
    if cells["prior_probability"].lt(0).any() or cells["prior_probability"].sum() <= 0:
        raise ValueError("Invalid prior")
    if (
        rounds["budget_units"].le(0).any()
        or rounds["budget_units"].gt(len(cells)).any()
    ):
        raise ValueError("Budget must permit unique cells within each round")
    prior = cells["prior_probability"].to_numpy() / cells["prior_probability"].sum()
    beliefs = prior.copy()
    plans = []
    posterior_after_first = None
    for position, row in rounds.iterrows():
        chosen = choose_cells(cells, beliefs, int(row.budget_units))
        plan = chosen.copy()
        plan["round_id"] = row.round_id
        plan["priority"] = range(1, len(plan) + 1)
        plan["unit_cost"] = 1
        plan["observed_outcome"] = row.search_outcome
        plan["status"] = (
            "observed unsuccessful"
            if row.search_outcome == "unsuccessful"
            else "contingent plan, not executed"
        )
        plans.append(plan)
        if row.search_outcome == "unsuccessful":
            beliefs = update_after_failure(cells, beliefs, chosen["cell_id"])
            if position == 0:
                posterior_after_first = beliefs.copy()
        elif row.search_outcome != "not_executed":
            raise ValueError(
                "This protocol only supports unsuccessful or not_executed outcomes"
            )
        elif position < len(rounds) - 1:
            raise ValueError("Cannot update later rounds without an observed outcome")
    comparison = []
    first_budget, second_budget = rounds["budget_units"].astype(int).tolist()
    for strategy in ["expected_detection", "highest_prior", "cell_order"]:
        first = choose_cells(cells, prior, first_budget, strategy)
        gain_first = first["expected_detection"].sum()
        posterior = update_after_failure(cells, prior, first["cell_id"])
        second = choose_cells(cells, posterior, second_budget, strategy)
        gain_second = second["expected_detection"].sum()
        comparison.append(
            {
                "strategy": strategy,
                "first_round_detection": gain_first,
                "second_round_detection_conditional_on_failure": gain_second,
                "two_round_detection": gain_first + (1 - gain_first) * gain_second,
            }
        )
    boundary = pd.DataFrame(
        [
            {
                "decision_owner": "Search coordination team (classroom scenario)",
                "decision": "Choose cells for each search round maximizing immediate expected detection",
                "budget": "One budget unit per cell; no repeated cell within a round; revisits permitted in later rounds",
                "objective": "Sum of location probability times detection probability in selected cells",
                "update_rule": "After no detection: multiply searched-cell mass by (1 - detection_probability), then normalize all cells",
                "assumptions": "Fixed target within listed cells, constant detection, conditionally independent revisits, no travel cost",
                "contingency": "If no location or detection model is credible, pause and revise; stop planning on confirmed detection",
                "limitation": "Pedagogical grid, not a reconstruction of actual AF447 search operations; greedy per round, not global dynamic optimization",
            }
        ]
    )
    submission = ACTIVITY_DIR / "submission"
    submission.mkdir(exist_ok=True)
    pd.concat(plans, ignore_index=True).to_csv(
        submission / "search_plan.csv", index=False
    )
    pd.DataFrame(comparison).to_csv(submission / "plan_comparison.csv", index=False)
    boundary.to_csv(submission / "decision_boundary.csv", index=False)
    posterior_table = cells[["cell_id"]].copy()
    posterior_table["prior_probability"] = prior
    posterior_table["posterior_after_round_1"] = posterior_after_first
    posterior_table.to_csv(submission / "posterior_probabilities.csv", index=False)
    figure = Figure(figsize=(12, 5))
    axes = figure.subplots(1, 2)
    for axis, values, selected, title in zip(
        axes,
        [prior, posterior_after_first],
        plans,
        ["Prior y ronda 1", "Posterior sin hallazgo y plan de ronda 2"],
    ):
        plot = axis.scatter(
            cells.x_km,
            cells.y_km,
            c=values,
            s=350,
            cmap="viridis",
            vmin=0,
            vmax=max(prior.max(), posterior_after_first.max()),
        )
        axis.scatter(
            selected.x_km,
            selected.y_km,
            facecolors="none",
            edgecolors="red",
            s=520,
            linewidths=2,
        )
        for cell in cells.itertuples():
            axis.annotate(
                cell.cell_id,
                (cell.x_km, cell.y_km),
                xytext=(0, 13),
                textcoords="offset points",
                ha="center",
                fontsize=8,
            )
        axis.set(title=title, xlabel="x (km relativos)", ylabel="y (km relativos)")
        axis.set_aspect("equal")
        figure.colorbar(plot, ax=axis, label="Probabilidad de ubicación")
    figure.tight_layout()
    figure.savefig(submission / "search_planning_map.png", dpi=140)
    return pd.DataFrame(comparison)


if __name__ == "__main__":
    main()
