# Clasificación de imágenes de dígitos

El directorio data está vacío y no se especifica un conjunto de imágenes. Se usa sklearn.datasets.load_digits, disponible localmente: 1.797 imágenes 8×8, diez clases y 64 intensidades por fila. Esta elección es explícita y puede reemplazarse si el docente proporciona otro dataset.

Se usa separación estratificada 75/25, semilla 42, StandardScaler y SVC. El estimador serializado recibe una matriz de 64 características, no rutas de imágenes. metrics.json registra dataset, dimensiones, partición, accuracy, F1 macro y matriz de confusión.

## Ejecución

Python 3.12 y las dependencias de requirements.txt de la raíz. Para esta actividad se usan numpy, pandas, scikit-learn, scipy, matplotlib y pytest según las importaciones del proyecto.

Desde la raíz del repositorio:

```bash
source .venv/bin/activate
python P201_clasificacion_basica_imagenes/src/main.py
python -m pytest P201_clasificacion_basica_imagenes/tests -q
```

Se versionan código, pruebas y entregables de `submission/`. Las pruebas originales inspeccionan entregables ya generados: después de modificar código hay que regenerarlos. Los temporales y entornos virtuales quedan fuera del commit.

Los modelos se generaron con scikit-learn 1.5.2, numpy 1.26.4 y scipy 1.13.1. Para reproducir la inferencia use esas versiones; al cambiar versiones regenere los modelos y métricas.
