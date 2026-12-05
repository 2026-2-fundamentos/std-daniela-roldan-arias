# Cada celda trae varias métricas, así que primero hay que separar sus pares.
from collections import defaultdict
from ._data import read_rows


def pregunta_06():
    """
    La quinta columna (`metrics`) contiene pares `clave:valor` separados por
    comas. Para cada clave, encuentre el valor mínimo y el valor máximo que
    aparecen en todo el archivo. Retorne una lista de tuplas
    `(clave, mínimo, máximo)` ordenada alfabéticamente por la clave.

    Observe que el orden es mínimo y luego máximo, al contrario de la
    pregunta 5.

    Ejemplo del formato de la respuesta:

        [("aaa", 1, 9), ("bbb", 1, 9), ...]
    """

    values = defaultdict(list)
    for row in read_rows():
        for pair in row["metrics"].split(","):
            key, value = pair.split(":")
            values[key].append(int(value))
    return [(key, min(group), max(group)) for key, group in sorted(values.items())]
