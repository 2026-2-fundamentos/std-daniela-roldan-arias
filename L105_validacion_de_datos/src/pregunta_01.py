from pathlib import Path
import json
import re
import pandas as pd


def main():
    """
    Antes de limpiar o analizar un conjunto de datos, un analista debe
    documentar qué problemas tiene. En este laboratorio usted no va a limpiar
    `data/ventas.csv.gz`: va a construir un reporte de calidad que deje evidencia
    de sus problemas, tal como están en el archivo.

    Lea `data/ventas.csv.gz` sin modificar sus valores. Para trabajar con los
    encabezados, normalícelos: páselos a minúsculas, elimine los espacios al
    inicio y al final (y cualquier marca BOM) y reemplace los espacios
    internos por `_`. Las columnas requeridas son `supplier_id`, `supplier`,
    `country`, `city`, `purchase_date`, `amount`, `discount`, `weight`,
    `units`, `unit_price` y `contact_email`.

    Escriba el reporte en `submission/data_quality_report.json` con estas
    claves:

    - `row_count`: cantidad de filas de datos.
    - `column_count`: cantidad de columnas.
    - `missing_required_columns`: lista ordenada de columnas requeridas que no
      están en el archivo.
    - `unexpected_columns`: lista ordenada de columnas del archivo que no son
      requeridas.
    - `duplicate_row_count`: cantidad de filas idénticas a una fila anterior.
    - `duplicate_supplier_id_row_count`: cantidad de filas cuyo `supplier_id`
      aparece más de una vez (cuente todas esas filas, no solo las
      repetidas).
    - `missing_value_count_by_column`: diccionario con la cantidad de valores
      faltantes de cada columna. Considere faltantes las celdas vacías y las
      que contienen `N/A`.
    - `invalid_email_count`: cantidad de valores de `contact_email` que no
      tienen la forma `usuario@dominio.extension`.
    - `invalid_unit_count`: cantidad de valores numéricos de `units` que no son
      enteros positivos. Los valores faltantes no se cuentan aquí.
    - `country_values`: lista ordenada de los valores distintos de `country`,
      escritos exactamente como aparecen en el archivo.

    La función también debe retornar el reporte como un diccionario.

    Ejemplo del formato del reporte:

        {
          "row_count": 103,
          "column_count": 11,
          "missing_required_columns": [],
          ...
          "country_values": [" Colombia ", "CO", ...]
        }
    """

    activity = Path(__file__).resolve().parents[1]
    # Se mantienen las celdas como texto: aquí interesa reportar la suciedad, no corregirla.
    data = pd.read_csv(
        activity / "data/ventas.csv.gz",
        dtype=str,
        keep_default_na=False,
        encoding="utf-8-sig",
    )
    data.columns = [
        re.sub(r"\s+", "_", name.replace("\ufeff", "").strip().lower())
        for name in data.columns
    ]
    required = {
        "supplier_id",
        "supplier",
        "country",
        "city",
        "purchase_date",
        "amount",
        "discount",
        "weight",
        "units",
        "unit_price",
        "contact_email",
    }
    missing = data.apply(lambda column: column.isin(["", "N/A"]))
    units = pd.to_numeric(data["units"], errors="coerce")
    invalid_units = units.notna() & (units.le(0) | units.mod(1).ne(0))
    report = {
        "row_count": len(data),
        "column_count": len(data.columns),
        "missing_required_columns": sorted(required - set(data.columns)),
        "unexpected_columns": sorted(set(data.columns) - required),
        "duplicate_row_count": int(data.duplicated().sum()),
        "duplicate_supplier_id_row_count": int(
            data["supplier_id"].duplicated(keep=False).sum()
        ),
        "missing_value_count_by_column": {
            name: int(count) for name, count in missing.sum().items()
        },
        "invalid_email_count": int(
            (~data["contact_email"].str.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+")).sum()
        ),
        "invalid_unit_count": int(invalid_units.sum()),
        "country_values": sorted(data["country"].unique().tolist()),
    }
    submission = activity / "submission"
    submission.mkdir(exist_ok=True)
    (submission / "data_quality_report.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    return report
