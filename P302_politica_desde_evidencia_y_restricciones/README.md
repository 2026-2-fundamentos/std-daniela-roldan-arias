# Política desde evidencia y restricciones

Se valora cada alternativa como suma de cupos por grado × valor hipotético por grado. Se comprueban capacidad, cupos enteros no negativos y el piso mínimo en cada grado. Se escoge la alternativa factible de mayor valor entre las suministradas.

Gana P1, con asignación 8/24/8 y valor esperado 5.520. El contrato identifica capacidad, mínimos, responsable propuesto y reglas de revisión. source.json indica que se trata de un caso derivado inspirado en Project STAR con parámetros hipotéticos: no son estimaciones publicadas ni permiten inferir efectos reales. Se conserva esta limitación en la recomendación.

## Ejecución

Python 3.12 y las dependencias de requirements.txt de la raíz. Para esta actividad se usan pandas y pytest.

Desde la raíz del repositorio:

```bash
source .venv/bin/activate
python P302_politica_desde_evidencia_y_restricciones/src/main.py
python -m pytest P302_politica_desde_evidencia_y_restricciones/tests -q
```

Se versionan código, pruebas y entregables de `submission/`. Las pruebas originales inspeccionan entregables ya generados: después de modificar código hay que regenerarlos. Los temporales y entornos virtuales quedan fuera del commit.
