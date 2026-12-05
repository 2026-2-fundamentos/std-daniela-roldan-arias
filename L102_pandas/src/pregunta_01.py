# Leemos la tabla antes de contar sus filas.
from ._data import read_table


def pregunta_01():
    """
    ¿Cuántos registros tiene la tabla `data/tbl0.tsv`? Retorne la cantidad
    como un número entero.

    Ejemplo del formato de la respuesta:

        40
    """

    return int(read_table("tbl0.tsv").shape[0])
