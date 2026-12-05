# Priorización y auditoría de probabilidades

Se usan las probabilidades ya presentes en risk_predictions.csv; no se reentrena ni recalibra un modelo con los resultados observados. Se calcula Brier score y calibración por deciles, y se muestran carga de revisión, precisión, recall y falsos positivos para umbrales de 0 a 1.

El umbral 0,30 es un ejemplo pedagógico, no una recomendación de aprobación o rechazo. Los códigos sex se preservan sin inventar su significado. Se usan para auditoría descriptiva, no para establecer umbrales distintos. Las diferencias observadas no prueban causalidad ni discriminación. No se suministran costes, capacidad ni procedencia de la validación original.

## Ejecución

Python 3.12 y las dependencias de requirements.txt de la raíz. Para esta actividad se usan numpy, pandas, scikit-learn, scipy, matplotlib y pytest según las importaciones del proyecto.

Desde la raíz del repositorio:

```bash
source .venv/bin/activate
python P205_priorizacion_con_probabilidades/src/main.py
python -m pytest P205_priorizacion_con_probabilidades/tests -q
```

Se versionan código, pruebas y entregables de `submission/`. Las pruebas originales inspeccionan entregables ya generados: después de modificar código hay que regenerarlos. Los temporales y entornos virtuales quedan fuera del commit.
