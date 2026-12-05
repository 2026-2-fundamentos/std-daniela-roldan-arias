# La ruta sale de este archivo para poder ejecutar las preguntas desde cualquier carpeta.
import csv
import gzip
from pathlib import Path


def read_rows():
    path = Path(__file__).resolve().parents[1] / "data/data.csv.gz"
    with gzip.open(path, "rt", encoding="utf-8", newline="") as stream:
        return list(
            csv.DictReader(
                stream,
                fieldnames=["letter", "value", "date", "codes", "metrics"],
                delimiter="\t",
            )
        )
