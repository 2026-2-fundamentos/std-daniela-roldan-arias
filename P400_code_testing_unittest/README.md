# Pruebas de agregación con unittest

Se suman las unidades producidas por fábrica a partir de las operaciones de cada máquina. Se validan columnas, identificadores positivos, producción no negativa y unicidad de fábrica/máquina. La implementación usa la biblioteca estándar.

tests/test_solution.py contiene unittest.TestCase para suma, entrada vacía, duplicados y producción negativa. pytest puede ejecutar también esos tests. factory_totals.csv contiene las sumas por fábrica; no se generan datos de ejemplo para reemplazar la fuente.

## Ejecución

Python 3.12 y las dependencias de requirements.txt de la raíz. Para esta actividad se usan solo módulos de la biblioteca estándar; pytest permite correr la suite conjunta.

Desde la raíz del repositorio:

```bash
source .venv/bin/activate
python P400_code_testing_unittest/src/main.py
python -m pytest P400_code_testing_unittest/tests -q
```

Para ejecutar únicamente las pruebas nativas de unittest:

```bash
python -m unittest P400_code_testing_unittest.tests.test_solution -v
```

Se versionan código, pruebas y entregables de `submission/`. Las pruebas originales inspeccionan entregables ya generados: después de modificar código hay que regenerarlos. Los temporales y entornos virtuales quedan fuera del commit.
