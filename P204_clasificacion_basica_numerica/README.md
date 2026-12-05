# Clasificación numérica de un benchmark

Se clasifica diagnosis, con M como clase positiva, usando las 30 mediciones numéricas. id y diagnosis nunca se incluyen entre las características. Los datos faltantes se imputan y el escalado se ajusta dentro de cada pipeline.

La regresión logística es la base; SVC con kernel RBF es la alternativa flexible. La selección utiliza AUC de cinco pliegues sobre entrenamiento; el test estratificado de 25% se reserva para la evaluación final. Ambos pickle aceptan DataFrames sin id ni diagnosis. Es un ejercicio de aprendizaje automático, no una herramienta clínica.

## Ejecución

Python 3.12 y las dependencias de requirements.txt de la raíz. Para esta actividad se usan numpy, pandas, scikit-learn, scipy, matplotlib y pytest según las importaciones del proyecto.

Desde la raíz del repositorio:

```bash
source .venv/bin/activate
python P204_clasificacion_basica_numerica/src/main.py
python -m pytest P204_clasificacion_basica_numerica/tests -q
```

Se versionan código, pruebas y entregables de `submission/`. Las pruebas originales inspeccionan entregables ya generados: después de modificar código hay que regenerarlos. Los temporales y entornos virtuales quedan fuera del commit.

Los modelos se generaron con scikit-learn 1.5.2, numpy 1.26.4 y scipy 1.13.1. Para reproducir la inferencia use esas versiones; al cambiar versiones regenere los modelos y métricas.
