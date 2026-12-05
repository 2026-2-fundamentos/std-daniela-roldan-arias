"""Suprime identificadores y generaliza cuasi-identificadores con pandas."""

from pathlib import Path
import sys

import pandas as pd

ACTIVITY_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ACTIVITY_DIR.parent))
from P108_anonimizacion_pandas.src.privacy import (
    REGIONS,
    OCCUPATIONS,
    OUTPUT_COLUMNS,
    customer_ids,
)


def main():
    raw = pd.read_csv(ACTIVITY_DIR / "data/raw.csv", dtype={"loyalty_card_number": str})
    decade = raw["age"] // 10 * 10
    anonymized = pd.DataFrame(
        {
            "loyalty_card_number": "********"
            + raw["loyalty_card_number"].str.zfill(12).str[-4:],
            "annual_spend": raw["annual_spend"],
            "customer_id": customer_ids(len(raw)),
            "age_group": decade.astype(str) + "-" + (decade + 9).astype(str),
            "region": raw["city"].map(REGIONS),
            "occupation_group": raw["occupation"].map(OCCUPATIONS),
        }
    )[OUTPUT_COLUMNS]
    if anonymized.isna().any().any():
        raise ValueError("Missing generalization for an input value")
    submission = ACTIVITY_DIR / "submission"
    submission.mkdir(parents=True, exist_ok=True)
    anonymized.to_csv(submission / "anonymized.csv", index=False)
    return anonymized


if __name__ == "__main__":
    main()
