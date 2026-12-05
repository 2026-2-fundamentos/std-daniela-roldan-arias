"""Generaliza y suprime campos mediante una proyección SQL y tablas de referencia."""

from pathlib import Path
import sqlite3
import sys

import pandas as pd

ACTIVITY_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ACTIVITY_DIR.parent))
from P109_anonimizacion_sql.src.privacy import REGIONS, OCCUPATIONS, customer_ids


def main():
    raw = pd.read_csv(ACTIVITY_DIR / "data/raw.csv", dtype={"loyalty_card_number": str})
    raw["customer_id"] = customer_ids(len(raw))
    with sqlite3.connect(":memory:") as connection:
        raw.to_sql("customers", connection, index=False)
        pd.DataFrame(REGIONS.items(), columns=["city", "region"]).to_sql(
            "regions", connection, index=False
        )
        pd.DataFrame(
            OCCUPATIONS.items(), columns=["occupation", "occupation_group"]
        ).to_sql("occupations", connection, index=False)
        anonymized = pd.read_sql_query(
            """
            SELECT '********' || SUBSTR('000000000000' || c.loyalty_card_number, -4) AS loyalty_card_number,
                   c.annual_spend, c.customer_id,
                   CAST((c.age / 10) * 10 AS TEXT) || '-' || CAST((c.age / 10) * 10 + 9 AS TEXT) AS age_group,
                   r.region, o.occupation_group
            FROM customers AS c
            LEFT JOIN regions AS r ON c.city = r.city
            LEFT JOIN occupations AS o ON c.occupation = o.occupation
            ORDER BY c.rowid
        """,
            connection,
        )
    if anonymized.isna().any().any():
        raise ValueError("Missing generalization for an input value")
    submission = ACTIVITY_DIR / "submission"
    submission.mkdir(parents=True, exist_ok=True)
    anonymized.to_csv(submission / "anonymized.csv", index=False)
    return anonymized


if __name__ == "__main__":
    main()
