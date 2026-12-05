"""Limpieza en SQLite con funciones para interpretar formatos heterogéneos."""

from pathlib import Path
import sqlite3
import sys

import pandas as pd

ACTIVITY_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ACTIVITY_DIR.parent))
from P107_limpieza_sql.src import sales


def main():
    raw = pd.read_csv(
        ACTIVITY_DIR / "data/ventas.csv",
        dtype=str,
        keep_default_na=False,
        encoding="utf-8-sig",
    )
    raw.columns = sales.COLUMNS
    with sqlite3.connect(":memory:") as connection:
        raw.to_sql("raw_sales", connection, index=False)
        functions = {
            "clean_text": sales.text,
            "supplier": sales.supplier,
            "country": sales.country,
            "city": sales.city,
            "purchase_date": sales.purchase_date,
            "money": sales.money,
            "discount": sales.discount,
            "weight": sales.weight,
            "units": sales.units,
            "email": sales.email,
        }
        for name, function in functions.items():
            connection.create_function(name, 1, function)
        connection.execute(
            """CREATE TABLE clean_sales AS
            SELECT DISTINCT clean_text(supplier_id) AS supplier_id, supplier(supplier) AS supplier,
                country(country) AS country, city(city) AS city,
                purchase_date(purchase_date) AS purchase_date, money(amount) AS amount,
                discount(discount) AS discount, weight(weight) AS weight, units(units) AS units,
                money(unit_price) AS unit_price, email(contact_email) AS contact_email
            FROM raw_sales"""
        )
        cleaned = pd.read_sql_query(
            "SELECT * FROM clean_sales ORDER BY rowid", connection
        )
        issues = pd.read_sql_query(
            """SELECT * FROM clean_sales WHERE unit_price < 0
            OR amount IS NULL OR units IS NULL OR contact_email IS NULL""",
            connection,
        )
    submission = ACTIVITY_DIR / "submission"
    submission.mkdir(parents=True, exist_ok=True)
    cleaned.to_csv(submission / "ventas.csv", index=False)
    issues.to_csv(submission / "review_required.csv", index=False)
    return cleaned


if __name__ == "__main__":
    main()
