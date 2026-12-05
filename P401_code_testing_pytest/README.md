# Pruebas de conductores con pytest

Se unen registros semanales con conductores mediante una unión muchos-a-uno validada y se suman horas y millas solo de conductores certificados Y. Se comprueban valores requeridos, códigos, duplicados de conductor/semana, conductores desconocidos y registros negativos.

Las fixtures de pytest usan ejemplos pequeños con totales comprobables. La entrega excluye SSN y direcciones. No se inventan tarifas ni salarios: los CSV no proporcionan una tarifa para calcular pagos.

## Ejecución

Python 3.12 y las dependencias de requirements.txt de la raíz. Para esta actividad se usan numpy, pandas y pytest.

Desde la raíz del repositorio:

```bash
source .venv/bin/activate
python P401_code_testing_pytest/src/main.py
python -m pytest P401_code_testing_pytest/tests -q
```

Se versionan código, pruebas y entregables de `submission/`. Las pruebas originales inspeccionan entregables ya generados: después de modificar código hay que regenerarlos. Los temporales y entornos virtuales quedan fuera del commit.
