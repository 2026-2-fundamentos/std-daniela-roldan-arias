"""Resume horas y millas por conductor y grafica los diez con más millas."""

from pathlib import Path

from matplotlib.figure import Figure
import pandas as pd
import sqlite3

ACTIVITY_DIR = Path(__file__).resolve().parents[1]
TOP_COUNT = 10


def summarize():
    drivers = pd.read_csv(ACTIVITY_DIR / "data/drivers.csv")
    timesheet = pd.read_csv(ACTIVITY_DIR / "data/timesheet.csv")
    with sqlite3.connect(":memory:") as connection:
        drivers.to_sql("drivers", connection, index=False)
        timesheet.to_sql("timesheet", connection, index=False)
        return pd.read_sql_query(
            """SELECT t.driverId AS driver_id,
                      SUM(t."hours-logged") AS hours_logged,
                      SUM(t."miles-logged") AS miles_logged, d.name
               FROM timesheet AS t JOIN drivers AS d ON t.driverId = d.driverId
               GROUP BY t.driverId, d.name ORDER BY t.driverId""",
            connection,
        )


def main():
    summary = summarize()
    submission = ACTIVITY_DIR / "submission"
    submission.mkdir(parents=True, exist_ok=True)
    summary.to_csv(submission / "summary.csv", index=False)
    top = summary.sort_values(["miles_logged", "name"], ascending=[False, True]).head(
        TOP_COUNT
    )
    figure = Figure(figsize=(10, 6))
    axis = figure.subplots()
    axis.barh(top["name"], top["miles_logged"])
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
