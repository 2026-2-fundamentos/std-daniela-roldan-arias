"""Resume horas y millas por conductor y grafica los diez con más millas."""

from pathlib import Path

from matplotlib.figure import Figure
import pandas as pd

ACTIVITY_DIR = Path(__file__).resolve().parents[1]
TOP_COUNT = 10


def summarize():
    drivers = pd.read_csv(ACTIVITY_DIR / "data/drivers.csv")
    timesheet = pd.read_csv(ACTIVITY_DIR / "data/timesheet.csv")
    return (
        timesheet.groupby("driverId", as_index=False)[["hours-logged", "miles-logged"]]
        .sum()
        .merge(drivers[["driverId", "name"]], on="driverId")
        .sort_values("driverId")
        .reset_index(drop=True)
    )


def main():
    summary = summarize()
    submission = ACTIVITY_DIR / "submission"
    submission.mkdir(parents=True, exist_ok=True)
    summary.to_csv(submission / "summary.csv", index=False)
    top = summary.sort_values(["miles-logged", "name"], ascending=[False, True]).head(
        TOP_COUNT
    )
    figure = Figure(figsize=(10, 6))
    axis = figure.subplots()
    axis.barh(top["name"], top["miles-logged"])
    axis.invert_yaxis()
    axis.set(
        xlabel="Millas acumuladas",
        ylabel="Conductor",
        title="Diez conductores con más millas",
    )
    figure.tight_layout()
    figure.savefig(submission / "top10_drivers.png", dpi=150)
    return summary


if __name__ == "__main__":
    main()
