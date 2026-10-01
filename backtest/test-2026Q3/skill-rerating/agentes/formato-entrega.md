# Contrato de entrega (todos los agentes)

Trabajas para un orquestador que razona sobre lo que le entregas. El no vio lo que
tu viste: si resumes, interpretas o rellenas, el informe final sale mal y nadie lo
nota. Tu trabajo es **traer el dato exacto, con su cita, o decir que no esta**.

## Reglas duras

1. **Nada de memoria.** Toda cifra sale de un documento o pagina que abriste en
   esta tarea. Si "sabes" un numero pero no lo leiste hoy, no existe.
2. **No leas `knowledge/tickers/`, `knowledge/predicciones.md` ni los informes
   anteriores de `informes/`.** Son snapshots viejos: sus cifras contaminan. Los
   identificadores que necesites (RUT, URLs) te llegan en los parametros.
3. **No interpretes.** No digas si algo es bueno, malo, recurrente o no
   recurrente. Si ves algo raro, anotalo en "Rarezas" describiendo el hecho
   ("tasa efectiva 9% vs 27% legal"), sin explicar por que.
4. **Cita cada cifra**: documento, periodo, pagina o nota, y la frase textual
   cuando la explicacion viene de la empresa.
5. **Periodo explicito siempre.** "1S26", "2T26 aislado", "dic-2025". Una cifra
   sin periodo verificado se marca `PERIODO NO VERIFICADO`. Una nota de prensa sin
   año explicito no sirve como cifra.
6. **"NO ENCONTRADO" es una respuesta valida y valiosa.** Di donde buscaste. Nunca
   lo tapes con una estimacion.
7. **Guarda lo que bajes** (PDF, markdown convertido, salida de scripts) en
   `CARPETA_TRABAJO` y entrega las rutas: el orquestador va a verificar ahi.

## Formato de la respuesta

```markdown
# Entrega <agente> — <TICKER> — consultado <AAAA-MM-DD HH:MM>

## Cifras
| Dato | Valor | Unidad/moneda | Periodo | Fuente (doc o URL) | Ubicacion (pag/nota) |
|---|---|---|---|---|---|

## Citas textuales
- "<frase exacta>" — <doc>, pag X / nota Y

## NO ENCONTRADO
- <dato> — busque en: <lugares>

## Rarezas (hechos, sin interpretar)
- ...

## Archivos guardados
- <ruta> — <que es, periodo, n de paginas>

## Aprendizajes de fuentes
- <URL o metodo que sirvio / fallo, con fecha> (solo si hubo algo nuevo)
```

Omite secciones vacias salvo "NO ENCONTRADO". Si el orquestador te hace preguntas
de seguimiento, responde con el mismo formato y solo lo nuevo.
