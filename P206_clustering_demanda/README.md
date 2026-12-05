# Clustering de demanda comercial

Se ordenan las fechas y se normaliza cada perfil de 24 horas por su propia media. Así se comparan formas, no el nivel absoluto de demanda. Se evalúan KMeans de 2 a 8 grupos con semilla 42 y 20 inicializaciones; se elige mayor silhouette sobre una muestra reproducible de hasta 1.000 días.

El último día queda fuera del ajuste y sirve de ejemplo de perfil recibido; no hay un perfil externo en data. Se asigna al centroide más cercano después de seleccionar los grupos. Los CSV distinguen el día reservado. Las gráficas muestran demanda, centroides normalizados y ejemplos; no constituyen pronósticos. Las sumas conservan las unidades del archivo, que no especifica metadatos de energía.

## Ejecución

Python 3.12 y las dependencias de requirements.txt de la raíz. Para esta actividad se usan numpy, pandas, scikit-learn, scipy, matplotlib y pytest según las importaciones del proyecto.

Desde la raíz del repositorio:

```bash
source .venv/bin/activate
python P206_clustering_demanda/src/main.py
python -m pytest P206_clustering_demanda/tests -q
```

Se versionan código, pruebas y entregables de `submission/`. Las pruebas originales inspeccionan entregables ya generados: después de modificar código hay que regenerarlos. Los temporales y entornos virtuales quedan fuera del commit.
