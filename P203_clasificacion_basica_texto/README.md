# Clasificación de sentimiento en texto

Se predice target (negative, neutral, positive) desde phrase. Se eliminan frases idénticas antes de separar entrenamiento y test; etiquetas contradictorias provocan un error. No se filtran frases usando el resultado del modelo.

Separación estratificada 75/25 y semilla 42. El vocabulario TF-IDF de unigramas y bigramas se aprende únicamente con entrenamiento. Se entrena regresión logística con pesos balanceados. Para inferir: vectorizer.transform(frases), seguido de clf.predict(matriz). metrics.json compara accuracy con el clasificador de clase mayoritaria y reporta F1 macro.

## Ejecución

Python 3.12 y las dependencias de requirements.txt de la raíz. Para esta actividad se usan numpy, pandas, scikit-learn, scipy, matplotlib y pytest según las importaciones del proyecto.

Desde la raíz del repositorio:

```bash
source .venv/bin/activate
python P203_clasificacion_basica_texto/src/main.py
python -m pytest P203_clasificacion_basica_texto/tests -q
```

Se versionan código, pruebas y entregables de `submission/`. Las pruebas originales inspeccionan entregables ya generados: después de modificar código hay que regenerarlos. Los temporales y entornos virtuales quedan fuera del commit.

Los modelos se generaron con scikit-learn 1.5.2, numpy 1.26.4 y scipy 1.13.1. Para reproducir la inferencia use esas versiones; al cambiar versiones regenere los modelos y métricas.
