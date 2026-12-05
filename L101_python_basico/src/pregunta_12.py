# Primero sumamos las métricas de la fila y después acumulamos por letra.
from collections import defaultdict
from ._data import read_rows


def pregunta_12():
    """
    Para cada letra de la primera columna (`letter`), sume todos los valores
    numéricos de los pares `clave:valor` de la quinta columna (`metrics`).
    Retorne un diccionario `{letra: suma}` con las letras en orden alfabético.

    Ejemplo del formato de la respuesta:

        {"A": 177, "B": 187, "C": 114, ...}
    """

    totals = defaultdict(int)
    for row in read_rows():
        totals[row["letter"]] += sum(
            int(pair.split(":")[1]) for pair in row["metrics"].split(",")
        )
    return dict(sorted(totals.items()))
