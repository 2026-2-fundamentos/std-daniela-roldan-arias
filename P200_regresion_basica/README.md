# Regresión de consumo de combustible

Se predice MPG con las siete variables explicativas de Auto MPG. Origin se trata como categoría; Horsepower faltante se imputa con la mediana del entrenamiento. Se comparan Ridge lineal, Ridge con interacciones cuadráticas y una red MLP con objetivo estandarizado.

Partición 75/25 con semilla 42; la selección usa RMSE de validación cruzada de cinco pliegues dentro del entrenamiento. El test reservado solo informa desempeño. Los archivos linear_flexible_model.pkl y mlp.pkl aceptan el DataFrame original sin MPG; incluyen su preprocesamiento. Los otros dos pickle contienen exclusivamente transformadores ajustados. No se vuelve a ajustar sobre el test.

## Ejecución

Python 3.12 y las dependencias de requirements.txt de la raíz. Para esta actividad se usan numpy, pandas, scikit-learn, scipy, matplotlib y pytest según las importaciones del proyecto.

Desde la raíz del repositorio:

```bash
source .venv/bin/activate
python P200_regresion_basica/src/main.py
python -m pytest P200_regresion_basica/tests -q
```

Se versionan código, pruebas y entregables de `submission/`. Las pruebas originales inspeccionan entregables ya generados: después de modificar código hay que regenerarlos. Los temporales y entornos virtuales quedan fuera del commit.

Los modelos se generaron con scikit-learn 1.5.2, numpy 1.26.4 y scipy 1.13.1. Para reproducir la inferencia use esas versiones; al cambiar versiones regenere los modelos y métricas.
