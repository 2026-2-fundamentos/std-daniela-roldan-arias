# Encuadre de una decisión de contacto

Se compara valor esperado = contactos × (conversión esperada × valor neto por conversión − coste por contacto). Una alternativa es factible solo si respeta la capacidad y la proporción máxima de clientes con alto contacto. Se compara también con no contactar.

Con los parámetros suministrados gana P2, con valor esperado 17.700, apenas 60 por encima de P1. Es una diferencia pequeña y no hay incertidumbre ni estimación causal del efecto de contactar. El contrato propone un piloto con aprobación humana y revisión de supuestos; los roles son parte del caso pedagógico.

## Ejecución

Python 3.12 y las dependencias de requirements.txt de la raíz. Para esta actividad se usan pandas y pytest.

Desde la raíz del repositorio:

```bash
source .venv/bin/activate
python P300_encuadre_analitico_de_decisiones/src/main.py
python -m pytest P300_encuadre_analitico_de_decisiones/tests -q
```

Se versionan código, pruebas y entregables de `submission/`. Las pruebas originales inspeccionan entregables ya generados: después de modificar código hay que regenerarlos. Los temporales y entornos virtuales quedan fuera del commit.
