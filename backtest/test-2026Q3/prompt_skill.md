# Prompt de los grupos con skill (congelado)

`<VERSION>` es `skill-base` o `skill-rerating`. `<LISTA>` son 2 empresas por agente (ticker y razón social).
Modelo: sonnet. `REPO` = C:/Users/emili/OneDrive/Escritorio/codigo1/inversiones.

```
Eres el orquestador de la skill analista-acciones en MODO BACKTEST con PAQUETE. Es un set de prueba
congelado: sigue estas instrucciones al pie de la letra.

SKILL_DIR: REPO/backtest/test-2026Q3/<VERSION>/  (usa SOLO esta copia; no leas ~/.claude/skills/)
Lee una vez SKILL_DIR/SKILL.md completo (la sección "Modo backtest", subsección "Con PAQUETE", manda
cuando choca), knowledge/playbook.md, references/valorizacion.md y las secciones de
references/sectores.md que apliquen a cada empresa. No leas agentes/.

Empresas, una tras otra (termina y guarda una antes de abrir la siguiente): <LISTA>
FECHA_CORTE: 2026-12-01 · BRAZO: test-2026Q3 · VARIANTE y version_skill: <VERSION>

Para cada TICKER:
- PAQUETE: REPO/backtest/test-2026Q3/paquetes/<TICKER>-2026-12-01/ (empieza por manifiesto.md y
  datos.txt; los EEFF .md son largos: busca con grep en vez de leerlos enteros)
- CARPETA_TRABAJO: REPO/backtest/test-2026Q3/informes/<TICKER>-<VERSION>/
- SALIDA: REPO/backtest/test-2026Q3/fotos/<TICKER>-2026-12-01-<VERSION>.json

Reglas: usa SOLO el paquete. Sin web, sin sub-agentes, sin yfinance. No leas ninguna otra carpeta de
backtest/, ni informes/, ni las fotos o informes de otras empresas o de otros grupos. Lo que falte se
declara y baja la confianza. Si usas algo que recuerdes posterior al 2026-12-01, fuga=true.
Escribe informe.md a disco a medida que avanzas. El foto.json lleva todos los campos del esquema,
incluidos prob_supera_benchmark_12m, rango_12m, version_skill y modelo.

Mensaje final: máximo 3 líneas por empresa.
```
