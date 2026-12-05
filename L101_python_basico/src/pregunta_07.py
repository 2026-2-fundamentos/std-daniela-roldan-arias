# Aquí se conservan las letras repetidas, tal como aparecen en los datos.
from collections import defaultdict
from ._data import read_rows


def pregunta_07():
    """
    Para cada valor distinto de la segunda columna (`value`), construya la
    lista de letras de la primera columna (`letter`) que aparecen con ese
    valor. Conserve las letras repetidas y el orden en que aparecen en el
    archivo. Retorne una lista de tuplas `(valor, letras)` ordenada por el
    valor.

    Ejemplo del formato de la respuesta:

        [(0, ["C"]), (1, ["E", "B", "E"]), (2, ["A", "E"]), ...]
    """

    letters = defaultdict(list)
    # Append conserva tanto las repeticiones como el orden del archivo.
    for row in read_rows():
        letters[int(row["value"])].append(row["letter"])
    return sorted(letters.items())
