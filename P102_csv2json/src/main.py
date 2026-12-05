"""Convierte los campos públicos de drivers.csv a JSON."""

import csv
import json
from pathlib import Path

ACTIVITY_DIR = Path(__file__).resolve().parents[1]
PUBLIC_FIELDS = ("driverId", "name", "certified", "wage-plan")


def main():
    with (ACTIVITY_DIR / "data/drivers.csv").open(
        encoding="utf-8-sig", newline=""
    ) as source:
        records = [
            {key: row[key] for key in PUBLIC_FIELDS} for row in csv.DictReader(source)
        ]
    target = ACTIVITY_DIR / "submission/drivers.json"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(
        json.dumps(records, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )


if __name__ == "__main__":
    main()
