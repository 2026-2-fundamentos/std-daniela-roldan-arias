# Las tres tablas comparten la misma carpeta de datos.
from pathlib import Path
import pandas as pd


def read_table(name):
    return pd.read_csv(Path(__file__).resolve().parents[1] / "data" / name, sep="\t")
