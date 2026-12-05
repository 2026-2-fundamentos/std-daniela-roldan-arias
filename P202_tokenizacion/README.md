# Tokenización y matriz documento-término

Se procesan los 405 resúmenes Scopus en el orden del CSV. Se convierten a minúsculas, se normalizan acentos y se retiran stopwords de inglés. Solo se conservan tokens alfabéticos de al menos dos caracteres; no se aplica stemming ni lematización.

La matriz CSR contiene frecuencias enteras, no TF-IDF. document_index define las filas; term_index define las columnas. Las listas de tokens se almacenan como JSON dentro de tokenized_abstracts.csv. vocabulary.csv incluye frecuencias de corpus y documento. Los tests reconstruyen una fila y comprueban totales y alineación.

## Ejecución

Python 3.12 y las dependencias de requirements.txt de la raíz. Para esta actividad se usan numpy, pandas, scikit-learn, scipy, matplotlib y pytest según las importaciones del proyecto.

Desde la raíz del repositorio:

```bash
source .venv/bin/activate
python P202_tokenizacion/src/main.py
python -m pytest P202_tokenizacion/tests -q
```

Se versionan código, pruebas y entregables de `submission/`. Las pruebas originales inspeccionan entregables ya generados: después de modificar código hay que regenerarlos. Los temporales y entornos virtuales quedan fuera del commit.
