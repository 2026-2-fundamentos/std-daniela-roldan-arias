# La unión recupera las métricas de cada registro antes de sumar por categoría.
from ._data import read_table


def pregunta_13():
    """
    Combine las tablas `data/tbl0.tsv` y `data/tbl2.tsv` usando la columna
    `c0`, que ambas comparten. Luego, sume los valores de la columna `c5b`
    para cada categoría de la columna `c1`. Retorne una Serie de Pandas cuyo
    índice son las categorías, en orden alfabético, y cuyos valores son las
    sumas.

    Ejemplo del formato de la respuesta:

        c1
        A    146
        B    134
        C     81
        ...
    """

    # Cada fila de tbl2 aporta una métrica al registro que comparte su c0.
    combined = read_table("tbl0.tsv").merge(
        read_table("tbl2.tsv"), on="c0", validate="one_to_many"
    )
    return combined.groupby("c1")["c5b"].sum()
