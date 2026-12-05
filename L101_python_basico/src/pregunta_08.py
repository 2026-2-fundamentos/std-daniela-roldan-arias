# En esta pregunta sí eliminamos las repeticiones de cada grupo.
from collections import defaultdict
from ._data import read_rows


def pregunta_08():
    """
    Repita la pregunta 7, pero ahora cada lista de letras debe contener cada
    letra una sola vez y estar ordenada alfabéticamente. Retorne una lista de
    tuplas `(valor, letras)` ordenada por el valor.

    Ejemplo del formato de la respuesta:

        [(0, ["C"]), (1, ["B", "E"]), (2, ["A", "E"]), ...]
    """

    letters = defaultdict(set)
    for row in read_rows():
        letters[int(row["value"])].add(row["letter"])
    return [(value, sorted(group)) for value, group in sorted(letters.items())]
