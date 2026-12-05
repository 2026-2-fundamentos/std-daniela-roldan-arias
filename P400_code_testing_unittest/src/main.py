"""Agrega producción por fábrica usando únicamente la biblioteca estándar."""

from pathlib import Path
import csv
import re

ACTIVITY_DIR = Path(__file__).resolve().parents[1]
FIELDS = ["factory_id", "machine_id", "daily_units_produced"]


def factory_totals(records):
    totals = {}
    seen = set()
    for record in records:
        if set(record) != set(FIELDS):
            raise ValueError("Unexpected operation schema")
        if any(
            not re.fullmatch(r"[+-]?\d+", str(record[field]).strip())
            for field in FIELDS
        ):
            raise ValueError("Operation values must be integers")
        values = {field: int(record[field]) for field in FIELDS}
        if (
            values["factory_id"] <= 0
            or values["machine_id"] <= 0
            or values["daily_units_produced"] < 0
        ):
            raise ValueError("Identifiers must be positive and production nonnegative")
        key = (values["factory_id"], values["machine_id"])
        if key in seen:
            raise ValueError("Duplicate factory/machine operation")
        seen.add(key)
        factory = values["factory_id"]
        totals[factory] = totals.get(factory, 0) + values["daily_units_produced"]
    return [
        {"factory_id": factory, "daily_units_produced": totals[factory]}
        for factory in sorted(totals)
    ]


def main():
    with (ACTIVITY_DIR / "data/daily_operations.csv").open(
        newline="", encoding="utf-8"
    ) as stream:
        totals = factory_totals(csv.DictReader(stream))
    submission = ACTIVITY_DIR / "submission"
    submission.mkdir(exist_ok=True)
    with (submission / "factory_totals.csv").open(
        "w", newline="", encoding="utf-8"
    ) as stream:
        writer = csv.DictWriter(
            stream,
            fieldnames=["factory_id", "daily_units_produced"],
            lineterminator="\n",
        )
        writer.writeheader()
        writer.writerows(totals)
    return totals


if __name__ == "__main__":
    main()
