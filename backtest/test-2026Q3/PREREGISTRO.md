# Pre-registro — set de prueba 2026Q3 de analista-acciones

Escrito el 2026-09-30, **antes** de que existan los datos de prueba. Nada de este archivo ni de
las carpetas congeladas se cambia después; lo único que crece es `resultados/`.

## Qué se prueba

1. ¿La skill aporta sobre el mismo modelo sin skill? (`skill-base` y `skill-rerating` vs `sin_skill`)
2. ¿El cambio "opción 3 = piso + escenario con re-rating" mejora o empeora? (`skill-rerating` vs `skill-base`)

Las dos copias de la skill difieren solo en ese párrafo del Paso 5 (`diff -r skill-base skill-rerating`).

## Diseño

- **Fecha de corte:** 2026-12-01. El último EEFF disponible es el del 3T26 (30-sep-2026).
- **Modelo:** sonnet en los tres grupos, el mismo en todos. Debe tener fecha de conocimiento anterior
  al 2026-12-01; el id del modelo se anota en cada foto. Si no se cumple, la tanda se anula.
- **Universo (20):** el de `universo.txt`. Si al corte alguno no está en el S&P IPSA o no transó en
  los 5 días previos, se reemplaza por la primera reserva disponible, en este orden:
  QUINENCO, SMU, BICE, RIPLEY. El reemplazo se anota en `resultados/`.
- **Insumo:** un paquete point-in-time por empresa (`ARMAR_PAQUETE.md`, `datos.py --hasta 2026-12-01`
  de la copia congelada). Los tres grupos analizan el mismo paquete, sin web, sin sub-agentes, sin yfinance.
- **Prompts:** `prompt_skill.md` y `prompt_sin_skill.md`, sin cambios.
- **Una foto con `fuga: true` se excluye** de las métricas primarias y se cuenta aparte.

## Métricas (evaluador congelado: `evaluar.py --carpeta backtest/test-2026Q3`)

Benchmark: retorno total equiponderado del universo en la misma ventana.

Primarias, a 12 meses (2027-12-01). A 3 meses (2027-03-02) y 6 meses (2027-06-01) son informativas.

1. **IC**: correlación de Spearman entre `prob_supera_benchmark_12m` y el retorno en exceso.
2. **Brier** de `prob_supera_benchmark_12m` contra "superó al benchmark" (0,250 = no saber nada).
3. **Cobertura** del `rango_12m` [P10, P90] sobre el precio a 12 meses (ideal 80%; gana el más cercano a 80%).

Secundarias: error absoluto del objetivo, dirección del objetivo, vender en zona de venta vs
mantener, IC del momentum 12m (rival tonto).

## Reglas de decisión (a 12 meses)

- `skill-rerating` reemplaza a `skill-base` en la skill en vivo si gana en al menos 2 de las 3
  primarias. Si no, el párrafo del escenario con re-rating se revierte.
- La skill "aporta" si la mejor de sus dos versiones le gana a `sin_skill` en al menos 2 de las 3.
- Con n=20 y una sola fecha el resultado es diagnóstico. Ninguna regla de método cambia por esta
  tanda sola si la diferencia es marginal (IC < 0,10 de diferencia y Brier < 0,01): se espera la tanda 2027Q3.

## Qué está congelado y cómo se comprueba

`hashes.sha256` cubre `PREREGISTRO.md`, `skill-base/`, `skill-rerating/`, `evaluar.py`,
`ARMAR_PAQUETE.md`, `universo.txt` y los dos prompts (tag git `test-2026Q3-prereg`).
En diciembre se agrega `hashes-fotos.sha256` con `paquetes/`, `fotos/` e `informes/` (tag `test-2026Q3-fotos`).

```bash
cd backtest/test-2026Q3 && sha256sum -c hashes.sha256
```

La skill en vivo (`~/.claude/skills/analista-acciones`) puede seguir usándose y cambiando: no se
usa en esta prueba ni lee esta carpeta.
