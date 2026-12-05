# Pruebas del contrato de datos con pandas

Se valida el esquema exacto, presencia de datos, identificadores enteros positivos, producción entera no negativa, fechas ISO reales y clave compuesta fábrica/máquina/fecha. Se informa qué controles fallan sin corregir ni borrar filas.

El export principal debe ser válido; los cuatro fixtures invalid_* deben rechazarse. validation_report.json conserva valid como resultado real y expected_valid como expectativa de cada fixture: detectar errores en un fixture inválido es un test correcto. Hay pruebas adicionales para infinito, fracciones, fecha imposible, nulos, entrada vacía y ausencia de mutación.

## Ejecución

Python 3.12 y las dependencias de requirements.txt de la raíz. Para esta actividad se usan pandas y pytest, numpy.

Desde la raíz del repositorio:

```bash
source .venv/bin/activate
python P402_data_testing_pytest_pandas/src/main.py
python -m pytest P402_data_testing_pytest_pandas/tests -q
```

Se versionan código, pruebas y entregables de `submission/`. Las pruebas originales inspeccionan entregables ya generados: después de modificar código hay que regenerarlos. Los temporales y entornos virtuales quedan fuera del commit.
