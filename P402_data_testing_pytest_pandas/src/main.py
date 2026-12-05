"""Valida contrato, fechas, claves y producción; informa sin reparar datos inválidos."""

from pathlib import Path
import json
import numpy as np
import pandas as pd

ACTIVITY_DIR = Path(__file__).resolve().parents[1]
COLUMNS = ["factory_id", "machine_id", "daily_units_produced", "factory_date"]
KEY = ["factory_id", "machine_id", "factory_date"]


def validate(data):
    checks = []

    def add(name, invalid):
        checks.append(
            {
                "check": name,
                "passed": not bool(invalid.any()),
                "invalid_rows": int(invalid.sum()),
            }
        )

    if set(data.columns) != set(COLUMNS) or len(data.columns) != len(COLUMNS):
        return {
            "valid": False,
            "rows": len(data),
            "checks": [
                {
                    "check": "schema",
                    "passed": False,
                    "missing_columns": sorted(set(COLUMNS) - set(data.columns)),
                    "unexpected_columns": sorted(set(data.columns) - set(COLUMNS)),
                }
            ],
        }
    checks.append({"check": "schema", "passed": True})
    checks.append({"check": "nonempty", "passed": not data.empty})
    add("required_values", data[COLUMNS].isna().any(axis=1))
    for column in ["factory_id", "machine_id", "daily_units_produced"]:
        numeric = pd.to_numeric(data[column], errors="coerce")
        invalid = numeric.isna() | ~np.isfinite(numeric) | numeric.mod(1).ne(0)
        invalid |= numeric.lt(0) if column == "daily_units_produced" else numeric.le(0)
        add(column + "_integer_range", invalid)
    date_text = data["factory_date"].astype("string")
    dates = pd.to_datetime(date_text, format="%Y-%m-%d", errors="coerce")
    add(
        "valid_iso_date",
        ~date_text.str.fullmatch(r"\d{4}-\d{2}-\d{2}", na=False) | dates.isna(),
    )
    add("unique_factory_machine_date", data.duplicated(KEY, keep=False))
    return {
        "valid": all(check["passed"] for check in checks),
        "rows": len(data),
        "checks": checks,
    }


def main():
    expected = {
        "machine_throughput_export.csv": True,
        "invalid_schema.csv": False,
        "invalid_date.csv": False,
        "invalid_duplicate_key.csv": False,
        "invalid_negative_production.csv": False,
    }
    reports = {}
    for filename, expected_valid in expected.items():
        result = validate(pd.read_csv(ACTIVITY_DIR / "data" / filename))
        result["expected_valid"] = expected_valid
        result["matches_expected"] = result["valid"] == expected_valid
        reports[filename] = result
    report = {
        "schema": COLUMNS,
        "primary_key": KEY,
        "files": reports,
        "all_expectations_met": all(
            result["matches_expected"] for result in reports.values()
        ),
    }
    submission = ACTIVITY_DIR / "submission"
    submission.mkdir(exist_ok=True)
    (submission / "validation_report.json").write_text(
        json.dumps(report, indent=2), encoding="utf-8"
    )
    if not report["all_expectations_met"]:
        raise ValueError(
            "Validation fixtures do not match their documented expectations"
        )
    return report


if __name__ == "__main__":
    main()
