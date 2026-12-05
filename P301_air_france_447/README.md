# Búsqueda por celdas y actualización de evidencia

Se usa exclusivamente la cuadrícula y las rondas suministradas. Cada celda cuesta una unidad y la prioridad de cada ronda es probabilidad de ubicación × probabilidad de detección. Después de una búsqueda sin hallazgo se reduce la masa de las celdas buscadas por (1 − detección) y se normaliza toda la cuadrícula.

Se planifican seis celdas por ronda, permitiendo revisitas entre rondas. La ronda 1 está registrada sin éxito; la ronda 2 permanece no ejecutada. Se comparan tres estrategias bajo su propio posterior de fracaso. La política es voraz por ronda y no afirma optimizar globalmente varias rondas. Se asume objetivo estático, independencia condicional de revisitas y ausencia de coste de desplazamiento. Es una simulación pedagógica; no reconstruye las operaciones históricas de AF447.

## Ejecución

Python 3.12 y las dependencias de requirements.txt de la raíz. Para esta actividad se usan numpy, pandas, matplotlib y pytest.

Desde la raíz del repositorio:

```bash
source .venv/bin/activate
python P301_air_france_447/src/main.py
python -m pytest P301_air_france_447/tests -q
```

Se versionan código, pruebas y entregables de `submission/`. Las pruebas originales inspeccionan entregables ya generados: después de modificar código hay que regenerarlos. Los temporales y entornos virtuales quedan fuera del commit.
