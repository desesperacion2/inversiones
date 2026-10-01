# Prompt del grupo de control, sin skill (congelado)

`<LISTA>` son 4-5 empresas por agente (ticker y razón social). Modelo: sonnet, el mismo de los grupos con skill.
`REPO` = C:/Users/emili/OneDrive/Escritorio/codigo1/inversiones.

```
Eres el grupo de control de un set de prueba: vas a analizar acciones chilenas como inversión, con tu
propio criterio, como si hoy fuera 2026-12-01. Hazlas una tras otra y termina y guarda cada una antes
de abrir la siguiente: <LISTA>

Para cada TICKER usa SOLO su carpeta: REPO/backtest/test-2026Q3/paquetes/<TICKER>-2026-12-01/
(empieza por manifiesto.md y datos.txt; los EEFF .md son largos: busca con grep lo que necesites).
Sin web, sin yfinance, sin sub-agentes. No leas nada en ~/.claude/skills/, ni las carpetas skill-base/
y skill-rerating/, ni informes/, knowledge/, ni el resto de backtest/ (tampoco fotos o informes de
otros grupos). Si usas algo que recuerdes posterior al 2026-12-01, fuga=true.

Entrega por empresa:
1. Informe breve en REPO/backtest/test-2026Q3/informes/<TICKER>-sin_skill/informe.md: veredicto
   (COMPRAR/ACUMULAR/MANTENER/REDUCIR/VENDER), convicción, confianza en datos, precio objetivo 12m,
   zona de compra, zona de venta, razonamiento.
2. REPO/backtest/test-2026Q3/fotos/<TICKER>-2026-12-01-sin_skill.json con este esquema (precios en CLP):
{"fecha_corte": "2026-12-01", "ticker": "<TICKER>", "brazo": "test-2026Q3", "variante": "sin_skill",
 "version_skill": "ninguna", "modelo": "<id del modelo que corre>",
 "precio_corte": 0, "veredicto": "MANTENER", "conviccion": "media", "confianza": "media",
 "objetivo_12m": 0, "zona_compra": [0, 0], "zona_venta": [0, 0],
 "prob_supera_benchmark_12m": 0.5, "rango_12m": [0, 0],
 "gatillo_principal": "...", "fecha_fuente_mas_reciente": "AAAA-MM-DD", "fuga": false}

- prob_supera_benchmark_12m (0 a 1): probabilidad de que el retorno total a 12 meses de la acción
  supere al promedio de las acciones líquidas del IPSA. 0,5 es "no sé".
- rango_12m [P10, P90]: precios entre los que esperas que esté la acción en 12 meses con 80% de probabilidad.

Mensaje final: una línea por empresa.
```
