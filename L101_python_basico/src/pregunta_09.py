# Contamos las claves de las métricas, sin usar sus valores numéricos.
from collections import Counter
from ._data import read_rows


def pregunta_09():
    """
    Cuente cuántas veces aparece cada clave en la quinta columna (`metrics`)
    de todo el archivo. Retorne un diccionario `{clave: cantidad}` con las
    claves en orden alfabético.

    Ejemplo del formato de la respuesta:

        {"aaa": 13, "bbb": 16, "ccc": 23, ...}
    """

    counts = Counter(
        pair.split(":")[0] for row in read_rows() for pair in row["metrics"].split(",")
    )
    return dict(sorted(counts.items()))
