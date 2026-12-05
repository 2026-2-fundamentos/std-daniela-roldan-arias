"""Agrega horas y millas solo para conductores certificados, validando la unión."""

from pathlib import Path
import numpy as np
import pandas as pd

ACTIVITY_DIR = Path(__file__).resolve().parents[1]


def certified_driver_totals(drivers, timesheet):
    required_drivers = {"driverId", "name", "certified"}
    required_timesheet = {"driverId", "week", "hours-logged", "miles-logged"}
    if not required_drivers.issubset(drivers) or not required_timesheet.issubset(
        timesheet
    ):
        raise ValueError("Missing driver or timesheet columns")
    if (
        drivers[list(required_drivers)].isna().any().any()
        or timesheet[list(required_timesheet)].isna().any().any()
    ):
        raise ValueError("Missing required values")
    if (
        drivers["driverId"].duplicated().any()
        or timesheet.duplicated(["driverId", "week"]).any()
    ):
        raise ValueError("Duplicate driver or weekly log")
    if not drivers["certified"].isin(["Y", "N"]).all():
        raise ValueError("Unknown certification code")
    for column in ["hours-logged", "miles-logged"]:
        values = pd.to_numeric(timesheet[column], errors="coerce")
        if values.isna().any() or not np.isfinite(values).all() or values.lt(0).any():
            raise ValueError("Hours and miles must be nonnegative numbers")
    logs = timesheet.copy()
    for column in ["hours-logged", "miles-logged"]:
        logs[column] = pd.to_numeric(logs[column])
    joined = logs.merge(
        drivers[["driverId", "name", "certified"]],
        on="driverId",
        validate="many_to_one",
        how="left",
        indicator=True,
    )
    if joined["_merge"].ne("both").any():
        raise ValueError("Unknown driver in timesheet")
    return (
        joined.loc[joined["certified"].eq("Y")]
        .groupby(["driverId", "name"], as_index=False)[["hours-logged", "miles-logged"]]
        .sum()
        .sort_values("driverId")
        .reset_index(drop=True)
    )


def main():
    drivers = pd.read_csv(ACTIVITY_DIR / "data/drivers.csv")
    timesheet = pd.read_csv(ACTIVITY_DIR / "data/timesheet.csv")
    totals = certified_driver_totals(drivers, timesheet)
    submission = ACTIVITY_DIR / "submission"
    submission.mkdir(exist_ok=True)
    totals.to_csv(submission / "certified_driver_totals.csv", index=False)
    return totals


if __name__ == "__main__":
    main()
