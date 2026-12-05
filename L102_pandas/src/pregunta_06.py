# Normalizamos las letras antes de eliminar repetidas y ordenar.
from ._data import read_table


def pregunta_06():
    """
    Usando `data/tbl1.tsv`, obtenga los valores distintos de la columna `c4`,
    conviértalos a mayúsculas y retórnelos como una lista ordenada
    alfabéticamente.

    Ejemplo del formato de la respuesta:

        ["A", "B", "C", "D", "E", "F", "G"]
    """

    return sorted(read_table("tbl1.tsv")["c4"].str.upper().unique().tolist())
