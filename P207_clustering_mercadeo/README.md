# Segmentación exploratoria por intereses

Se agrupan los 30.000 registros usando únicamente las 36 columnas de intereses. Se aplica log1p y StandardScaler para reducir dominancia de conteos extremos. Género, cohorte, edad y amigos quedan fuera de la formación de grupos.

Se comparan MiniBatchKMeans de 2 a 6 grupos con semilla 42. Se elige mayor silhouette entre candidatos cuyos grupos contienen al menos 1% de registros. Edades fuera de 13–25 quedan vacías para descripción; género faltante se etiqueta Unknown. Los cinco intereses principales por grupo se ordenan por lift respecto a la media poblacional. Los segmentos son exploratorios; sus números no son categorías estables ni atributos de personas.

## Ejecución

Python 3.12 y las dependencias de requirements.txt de la raíz. Para esta actividad se usan numpy, pandas, scikit-learn, scipy, matplotlib y pytest según las importaciones del proyecto.

Desde la raíz del repositorio:

```bash
source .venv/bin/activate
python P207_clustering_mercadeo/src/main.py
python -m pytest P207_clustering_mercadeo/tests -q
```

Se versionan código, pruebas y entregables de `submission/`. Las pruebas originales inspeccionan entregables ya generados: después de modificar código hay que regenerarlos. Los temporales y entornos virtuales quedan fuera del commit.
