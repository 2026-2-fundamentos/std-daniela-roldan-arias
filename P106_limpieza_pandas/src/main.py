"""Limpia ventas sin imputar importes faltantes ni descartar anomalías."""

from pathlib import Path
import sys

import pandas as pd

ACTIVITY_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ACTIVITY_DIR.parent))
from P106_limpieza_pandas.src import sales


def main():
    raw = pd.read_csv(
        ACTIVITY_DIR / "data/ventas.csv",
        dtype=str,
        keep_default_na=False,
        encoding="utf-8-sig",
    )
    raw.columns = sales.COLUMNS
    cleaned = raw.copy()
    transforms = {
        "supplier_id": sales.text,
        "supplier": sales.supplier,
        "country": sales.country,
        "city": sales.city,
        "purchase_date": sales.purchase_date,
        "amount": sales.money,
        "discount": sales.discount,
        "weight": sales.weight,
        "units": sales.units,
        "unit_price": sales.money,
        "contact_email": sales.email,
    }
    for column, transform in transforms.items():
        cleaned[column] = raw[column].map(transform)
    cleaned = cleaned.drop_duplicates().reset_index(drop=True)
    submission = ACTIVITY_DIR / "submission"
    submission.mkdir(parents=True, exist_ok=True)
    cleaned.to_csv(submission / "ventas.csv", index=False)
    # Conservar los valores sospechosos para revisión en vez de inventar correcciones.
    issues = cleaned.loc[
        (cleaned["unit_price"] < 0)
        | cleaned["amount"].isna()
        | cleaned["units"].isna()
        | cleaned["contact_email"].isna()
    ].copy()
    issues.to_csv(submission / "review_required.csv", index=False)
    return cleaned


if __name__ == "__main__":
    main()
