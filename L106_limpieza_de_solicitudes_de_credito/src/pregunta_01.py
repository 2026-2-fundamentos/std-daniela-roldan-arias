from pathlib import Path
import pandas as pd


def pregunta_01():
    """
    El archivo `data/solicitudes_de_credito.csv.gz` contiene las solicitudes de
    un programa de crédito, pero llegó sucio: tiene una columna de índice que
    no pertenece a los datos, registros duplicados, registros incompletos y
    valores que representan lo mismo escritos de formas distintas en los
    campos de texto, las fechas, el estrato y el monto.

    Su tarea es limpiarlo y guardar el resultado en
    `submission/solicitudes_de_credito.csv`, usando punto y coma (`;`) como
    separador y sin el índice de Pandas.

    El archivo limpio debe cumplir lo siguiente:

    - Contiene solamente las nueve columnas `sexo`, `tipo_de_emprendimiento`,
      `idea_negocio`, `barrio`, `estrato`, `comuna_ciudadano`,
      `fecha_de_beneficio`, `monto_del_credito` y `línea_credito`, en ese
      orden.
    - Los campos de texto están en minúsculas y sus palabras separadas por
      espacios.
    - `estrato` y `monto_del_credito` son números enteros, sin símbolos ni
      separadores de miles.
    - Todas las fechas de `fecha_de_beneficio` usan un mismo formato, por
      ejemplo `AAAA-MM-DD`.
    - No hay registros incompletos. La única excepción es
      `comuna_ciudadano`: sus valores faltantes son parte de los datos
      originales y deben conservarse.
    - No hay registros duplicados.

    Ejemplo del formato del archivo:

        sexo;tipo_de_emprendimiento;idea_negocio;barrio;estrato;...
        femenino;comercio;almacen de ropa en;los cerros el vergel;2;...
        ...
    """

    activity = Path(__file__).resolve().parents[1]
    data = pd.read_csv(activity / "data/solicitudes_de_credito.csv.gz", sep=";")
    columns = [
        "sexo",
        "tipo_de_emprendimiento",
        "idea_negocio",
        "barrio",
        "estrato",
        "comuna_ciudadano",
        "fecha_de_beneficio",
        "monto_del_credito",
        "línea_credito",
    ]
    data = data[columns].copy()
    for column in [
        "sexo",
        "tipo_de_emprendimiento",
        "idea_negocio",
        "barrio",
        "línea_credito",
    ]:
        data[column] = (
            data[column]
            .str.lower()
            .str.replace(r"[-_]", " ", regex=True)
            .str.replace(r"\s+", " ", regex=True)
            .str.strip()
        )
    # Las fechas llegan en tres formatos; cada intento completa solo las que faltan.
    date_text = data["fecha_de_beneficio"]
    dates = pd.to_datetime(date_text, format="%d/%m/%Y", errors="coerce")
    for date_format in ["%Y-%m-%d", "%Y/%m/%d"]:
        dates = dates.fillna(
            pd.to_datetime(date_text, format=date_format, errors="coerce")
        )
    data["fecha_de_beneficio"] = dates.dt.strftime("%Y-%m-%d")
    amount = data["monto_del_credito"].astype(str).str.replace(r"[$ ,]", "", regex=True)
    data["monto_del_credito"] = pd.to_numeric(amount, errors="coerce")
    data["estrato"] = pd.to_numeric(data["estrato"], errors="coerce")
    # La comuna puede estar vacía; los demás campos sí son necesarios para conservar una fila.
    data = data.dropna(
        subset=[column for column in columns if column != "comuna_ciudadano"]
    )
    data[["estrato", "monto_del_credito"]] = data[
        ["estrato", "monto_del_credito"]
    ].astype(int)
    data = data.drop_duplicates().reset_index(drop=True)
    submission = activity / "submission"
    submission.mkdir(exist_ok=True)
    data.to_csv(submission / "solicitudes_de_credito.csv", sep=";", index=False)
    return data
