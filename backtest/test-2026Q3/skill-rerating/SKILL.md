---
name: analista-acciones
description: Analiza una accion y entrega un veredicto de comprar/mantener/vender con gatillos concretos, combinando datos duros (precio verificado, liquidez, estados financieros, valorizacion), analisis tecnico y contexto de noticias y macro. Esta calibrada para la Bolsa de Santiago —donde los datos son escasos y muchas acciones son ilíquidas— y funciona igual para acciones extranjeras. Usala siempre que el usuario mencione una accion, un nemotecnico o ticker (CIC, SQM-B, FALABELLA, AAPL...), pregunte si comprar, vender o mantener un instrumento, pida evaluar una empresa como inversion, quiera revisar su cartera o watchlist, mencione el IPSA o la bolsa chilena, o comparta un grafico o estado financiero de una empresa listada. Usala tambien cuando la pregunta suene informal ("¿que te parece X?", "¿esta cara SQM?", "¿me conviene entrar a...?").
---

# Analista de acciones

Produce research de una accion: datos verificados, tesis, veredicto y gatillos.
Esta pensada para un inversionista retail chileno que quiere entender lo que
compra, no solo recibir una senal.

El valor de esta skill no esta en predecir el precio —nadie lo hace bien de forma
consistente— sino en procesar informacion que para las acciones chicas chilenas
literalmente nadie procesa, y en dejar registro de lo que se penso y por que.

## Lo que esta skill no hace

No es asesoria financiera personalizada. No dimensiona posiciones segun la
situacion patrimonial del usuario, no recomienda apalancamiento y no promete
retornos. Si el usuario pide "cuanto invierto" o "que porcentaje de mi cartera",
responde con el analisis del instrumento y sugiere que la decision de tamano la
converse con un asesor registrado. Cada informe cierra con el disclaimer del
final de este documento.

## Regla de frescura (antes que todo lo demas)

El modo de fallo que esta regla corta: un analisis nuevo que repite cifras de un
analisis anterior como si fueran de hoy.

1. **Ningun archivo de la skill es fuente de datos.** `references/` y
   `knowledge/playbook.md` enseñan metodo. Los numeros que aparezcan ahi son
   ilustrativos y no describen a ninguna empresa real.
2. **El dossier `knowledge/tickers/<TICKER>.md` es un snapshot historico.** Tiene
   dos usos permitidos: la `## Ficha` (identificadores, fuentes, trampas de datos
   de ese ticker) y el veredicto/tesis/gatillos anteriores para el contraste del
   Paso 4. **Sus precios, cifras, multiplos y estados de ciclo no entran al
   informe nuevo**; si necesitas uno, se vuelve a obtener de la fuente en este
   analisis.
3. **Orden obligatorio: datos frescos primero, historial despues.** Antes del Paso 4
   solo lees la `## Ficha` del dossier. Quien lee el numero viejo primero lo
   arrastra.
4. **A los agentes no se les pasa el dossier**, solo los identificadores de la ficha.
5. **Toda cifra del informe cita una fuente consultada en este analisis, con
   fecha.** La unica excepcion es la seccion de contraste, donde lo anterior se
   cita como "el <fecha> dijimos X".
6. `knowledge/predicciones.md` es un registro para revisar aciertos, no una fuente.

## Arquitectura: un orquestador que razona, agentes que buscan

Quien lee esta skill es el **orquestador** (el modelo mas capaz de la sesion). Lidera
y razona; el trabajo pesado de buscar, bajar, extraer y construir archivos lo hacen
agentes mas baratos.

La capa de datos (`scripts/datos.py`) la corres **tu mismo por Bash**, no por
sub-agente: es una llamada mecanica a un script que ya devuelve texto estructurado,
delegarla solo agrega el costo de un agente completo para transcribir lo que vas a
leer igual.

| Agente | Modelo | Encargo | Archivo |
|---|---|---|---|
| `precio` | haiku | Precio y fecha de ultima transaccion en 2+ fuentes que no sean Yahoo | `agentes/precio.md` |
| `lector-eeff` | sonnet | Baja razonado y EEFF del ultimo periodo; extrae cifras con cita de pagina y nota | `agentes/lector-eeff.md` |
| `contexto` | sonnet | IR, calendario, hechos esenciales, noticias, commodity, pares | `agentes/contexto.md` |
| `redactor` | haiku | Informe HTML, graficos y archivos de `knowledge/` con lo que tu le dictas | `agentes/redactor.md` |

**Tuyo y de nadie mas:** decidir que pedir, verificar las cifras que importan,
interpretar, normalizar, ejecutar el ajuste de sector, valorizar, contrastar con el
analisis anterior, el veredicto y **el texto del informe**. Delegar la lectura esta
bien; delegar el juicio reproduce el peor fallo de esta skill, que es opinar sobre
un resumen.

**Como lanzar un agente.** Herramienta `Agent` con `subagent_type: "general-purpose"`,
el `model` de la tabla y este prompt (no leas tu los archivos de `agentes/`: son
para ellos y leerlos gasta tu contexto):

```
Eres el agente <nombre> de la skill analista-acciones.
Lee <SKILL_DIR>/agentes/<nombre>.md y <SKILL_DIR>/agentes/formato-entrega.md y cumplelos.
Parametros:
- SKILL_DIR: <ruta de esta skill>
- TICKER: <nemo> (Yahoo: <ticker yahoo>) · EMPRESA: <nombre>
- FECHA_ANALISIS: <AAAA-MM-DD>
- CARPETA_TRABAJO: <dir del usuario>/informes/_trabajo/<TICKER>-<AAAA-MM-DD>/
- SECTOR: <sector o "por determinar">
- IDENTIFICADORES: <RUT, URL IR, patrones de URL; copiados de la Ficha, sin cifras>
- PEDIDOS_EXTRA: <lo especifico de este analisis>
```

**Reglas de delegacion:**

- Corre `python scripts/datos.py <TICKER> --anios 5` por Bash tu mismo (Paso 1), y en
  el mismo mensaje lanza la primera ola de agentes (`precio`, `lector-eeff`,
  `contexto`) **en paralelo**. Espera las tres entregas antes de razonar.
- Preguntas de seguimiento al **mismo** agente con `SendMessage` (conserva el PDF y
  el contexto). Si no se puede, agente nuevo apuntando a los archivos que ya quedaron
  en `CARPETA_TRABAJO`.
- **Toda cifra que mueva el veredicto la compruebas tu en el documento guardado**
  (`Read` del PDF en la pagina citada, o `Grep` sobre el `.md` convertido). Si no
  calza, gana el documento y lo anotas.
- "NO ENCONTRADO" no se rellena con memoria ni con el dossier: se pide de nuevo con
  otra pista o se declara en el informe con la confianza en datos rebajada.
- Los "Aprendizajes de fuentes" que traigan los agentes van a
  `knowledge/fuentes.md` (si son generales) o a la Ficha del ticker (si son de esa
  empresa), a traves del redactor.

**Sin herramienta `Agent`** (chat, Cowork, o si falla): haces tu cada encargo, en el
mismo orden, usando el archivo del agente como checklist y el mismo contrato de
entrega. El metodo no cambia; solo quien lo ejecuta.

## Si el entorno no tiene todo

La skill corre en Claude Code, en Cowork y en chat, pero no todos los entornos
tienen shell con Python ni permiso de escritura. Degrada asi, sin avisar del
problema tecnico mas de una linea:

**Sin Python o sin `yfinance`**: si `pip install yfinance pandas` no resuelve, arma
los datos desde la web (el agente `precio` y el `lector-eeff` ya lo hacen asi).
Pierdes los indicadores tecnicos calculados y la deteccion automatica de precio
fantasma, asi que **verifica a mano la fecha de la ultima transaccion** — sin eso no
hay informe honesto en una accion chilena. Baja la confianza en datos y di que
corriste sin la capa de datos.

**Sin poder escribir archivos**: entrega el informe en el chat y, al final, en un
bloque, la Ficha, la entrada de historial y la linea de prediccion, para que el
usuario los guarde. El ciclo de aprendizaje importa mas que el archivo.

## Flujo

### Paso 0 — Ubicarse

- Resuelve el nemotecnico ("Falabella", "la CIC" → nemo). Chilenas: sufijo `.SN`.
- Crea `CARPETA_TRABAJO`.
- Del dossier lee **solo** el aviso y la `## Ficha` (esta arriba; `Read` con
  `limit` hasta el encabezado `## Historial`). Si no existe dossier, es primer
  analisis.
- Sector preliminar, para parametrizar al `lector-eeff`. Si dudas, "por determinar".
  Si la empresa tiene filiales en industrias distintas es **holding** aunque la
  fuente la clasifique de otra forma.

### Paso 1 — Capa de datos y primera ola de agentes (en paralelo)

- **Tu mismo, por Bash**, desde `SKILL_DIR`: `python scripts/datos.py <TICKER>
  --anios 5`. Si sospechas fusion, split o aumento de capital, corre ademas
  `t.get_shares_full(start=...)` de yfinance (ver `knowledge/fuentes.md`). Si falla
  por falta de `yfinance`/`pandas`, un solo `pip install yfinance pandas` y
  reintenta; si sigue fallando, sigue el protocolo de "Si el entorno no tiene todo".
- En el mismo mensaje, lanza en paralelo:
  - `precio`: sin extras.
  - `lector-eeff`: `SECTOR` y los identificadores de la Ficha.
  - `contexto`: pide commodity y pares si aplica (celulosa → sus pares cotizados;
    banco → los otros bancos grandes; etc.). Macro solo si toca la tesis.

### Paso 2 — Liquidez y precio

Lee primero el bloque de **LIQUIDEZ** de tu propia corrida de `datos.py`: define
cuanto vale todo lo demas.

| Clasificacion | Que significa | Que hacer |
|---|---|---|
| `LIQUIDA` | Se transa a diario por montos relevantes | Analisis completo, tecnico operativo |
| `SEMI_LIQUIDA` | Se transa casi siempre, pero con montos modestos | Tecnico util con reservas; cuidado con el tamano de la orden |
| `ILIQUIDA` | Pasa dias o semanas sin transacciones | Tecnico solo referencial; el peso va en fundamentales |
| `DATOS_SOSPECHOSOS` | Historicamente liquida pero el feed dejo de registrar | **El precio esta malo, no la accion** |

La clasificacion esta calibrada para montos en CLP; en un ADR de NYSE no aplica.

**El precio de trabajo es el verificado por `precio`, no el del script.** El feed de
Yahoo para Santiago se congela por semanas repitiendo un cierre viejo con volumen
cero. Si `precio` y `datos.py` discrepan, manda la fuente con fecha mas reciente. Con
`DATOS_SOSPECHOSOS` el precio verificado reemplaza al del script en todo el
informe. Si no hay dos fuentes con fecha, dilo y baja la confianza.

El script audita sus propios multiplos: cruce de monedas (reporta en USD, cotiza en
CLP) y capitalizacion con precio implicito distinto al transado (por precio viejo o
por varias series). En ambos casos **recalculas a mano y lo dices**. Un aviso de
inconsistencia no dice cual de los dos datos esta malo: decide contra la fuente
externa.

### Paso 3 — Leer los estados financieros

**Requisito para el veredicto (no negociable):** el `lector-eeff` trajo el
**estado de resultados** (y, si existe, el **analisis razonado**) del ultimo periodo
desde el documento original, y tu verificaste en la pagina las cifras que mueven la
tesis. La tabla de `datos.py` agrega trimestres a su manera y se atrasa un periodo:
sirve para la trayectoria de varios años, no para el "ahora".

**El razonado y el EEFF con notas no son lo mismo, y la confianza no baja igual sin
cada uno:**

- **Sin razonado, pero con el EEFF consolidado completo (con notas) verificado por
  ti pagina por pagina:** dilo en la primera linea del informe, pero la confianza en
  datos puede quedar en **"media"**. El EEFF con notas es una fuente mas dura que el
  razonado para casi todo — estado de resultados, balance, flujos, deterioros,
  segmentos, covenants — y solo pierdes la narrativa de la gerencia (el "por que" en
  sus palabras, y las explicaciones que solo estan ahi). Dilo asi explicitamente:
  "no se consiguio el analisis razonado; se verifico el EEFF completo con notas".
- **Sin ninguno de los dos** (ni razonado ni EEFF con notas — solo la tabla de
  `datos.py` y/o prensa): ahi si, **confianza "baja"**, sin excepcion.

**Lee `knowledge/playbook.md` antes de interpretar cualquier cifra.** Si el sector
tiene reglas propias, lee su seccion en `references/sectores.md`.

**Leer la seccion del sector no basta: hay que ejecutar su ajuste.** Si falta un
dato, pideselo al `lector-eeff`; si no existe, dilo y baja la confianza.

| Sector | Ajuste que no se puede omitir |
|---|---|
| AFP (de cualquier pais) | **Aislar el encaje** y mostrar el resultado sin el |
| Bancos | Normalizar **tres** lineas: reajustes (UF), revalorizacion contable / diferencia de cambio, e impuesto a 27% (nota de conciliacion tributaria). Mostrar utilidad normalizada. Perdidas crediticias / ingreso pre-provision vs pares **y** vs la banda de 3 años del banco. **Cascada** de crecimiento (ingresos → antes de perdidas → antes de impuestos → neta) para ver quien hizo el trabajo. Meses dentro del trimestre (CMF mensual) |
| Bancos (continuacion) | **Medir el trimestre en curso con los mensuales ya publicados** y la **UF del trimestre en curso**, que se publica con un mes de anticipacion |
| Aseguradoras de vida | Separar prima unica no recurrente; verificar NIIF 4 vs NIIF 17 |
| Malls y rentas inmobiliarias | Sacar la revalorizacion de activos; usar FFO |
| Empresas endeudadas en UF | Normalizar el resultado por unidades de reajuste |
| Operacion en Argentina | Cifra ajustada por NIC 29 junto a la nominal (salvo moneda funcional USD) |
| **Operacion en varios paises** (filiales en otra moneda con peso relevante) | Crecimiento de ingresos, EBIT y utilidad **a tipo de cambio constante** (promedios del periodo), cuanto del alza fue conversion, y el P/U tambien con la utilidad al tipo de cambio de hoy |
| Ciclicas | Valorizar sobre utilidad normalizada del ciclo, no la del año |
| Holdings | Desarmar filial por filial; grafico de segmentos |
| **Empresas en fusion o integracion** | Linea temporal; comparar **solo trimestres consolidados por ambos lados**; leer la **ganancia antes de impuestos**; sacar el **trimestre-bache** de la UDM antes de los multiplos |
| **Holdings bancarios** | Nada de FCF ni deuda neta/EBITDA (es fondeo del banco); el eje es el **ROE**; partir por el banco, que reporta a la CMF **mensual** |

**Si los ingresos y la utilidad cuentan historias distintas, hay algo escondido y
no se adivina: se busca.** Pidele al `lector-eeff` que encadene las notas hasta la
partida — casi siempre esta en unidades de reajuste, impuestos diferidos, otras
ganancias, costos financieros o diferencias de cambio (el playbook trae que
significa cada una).

Cuatro habitos del playbook que tienen que aparecer explicitos en el informe:

1. **Normaliza antes de comparar**, mostrando el calculo.
2. **Compara peras con peras**: mismo trimestre del año anterior y trimestre
   inmediatamente anterior; ojo con la base comparable mala.
3. **Ubica el numero en su historia**: parte alta, media o baja de su rango.
4. **Descompon el crecimiento por naturaleza y ponle porcentajes** (recurrente vs no
   recurrente), y publica al lado del multiplo titular la respuesta a: **si lo no
   recurrente vale cero el proximo año, ¿en que queda el multiplo?**

La trayectoria que hay que explicar:

- ¿Los ingresos crecen por volumen o por precio?
- ¿El margen operacional se expande o se comprime?
- ¿La utilidad viene de la operacion o de partidas no operacionales?
- ¿El flujo operacional acompaña a la utilidad? Si no, capital de trabajo.
- ¿El **FCF ajustado** (menos arriendos y menos intereses, a 12 meses) aguanta? El
  FCF clasico miente por omision en empresas intensivas en capital.
- ¿Subieron las **acciones en circulacion**? Caja que mejora por emision es dilucion.
- ¿La deuda es manejable en el contexto de la industria y del ciclo de tasas?

**findata.cl** (de pago, con prueba gratis; el usuario la sigue) resuelve en segundos
el cuadro ganancia bruta / operacional / antes de impuesto, el FCF ajustado a 12
meses y el FCF tras expansion. Si no esta disponible, replica esas vistas con lo que
trajo el `lector-eeff`, pero **no publiques el FCF de yfinance como si fuera el
ajustado**.

**Una cifra o explicacion de prensa es una hipotesis, no un hallazgo.** Solo afirmas
"esto fue por venta de activos / impuesto diferido / revalorizacion" si esta en una
nota del EEFF con cita. Si solo viene de prensa: "la prensa lo atribuye a X,
pendiente de verificar", y baja la confianza.

Si la empresa pierde plata: no fuerces un P/U; bolsa/libro, credibilidad del plan de
la gerencia y cuantos años de perdidas aguanta el patrimonio.

### Paso 4 — Contraste con el analisis anterior

Recien ahora lees el `## Historial` del dossier. La comparacion es lo que convierte el
historial en aprendizaje:

- ¿Que dijimos (veredicto, tesis, gatillos) y en que fecha?
- ¿Se cumplio algun gatillo con los datos **nuevos**? ¿La tesis se sostuvo o se rompio?
- ¿Hubo un error de lectura que hoy se ve? Dilo sin maquillaje.

Las cifras del historial aparecen solo aqui y siempre con su fecha ("el 2026-08-28
publicamos P/U 9x"). Nunca las copies a Datos, Fundamentales o Valorizacion.

### Paso 5 — Valorizar

Lee `references/valorizacion.md`. **Calcula los multiplos a mano** con el precio
verificado, la utilidad de los ultimos doce meses y las acciones en circulacion
resueltas. Las plataformas se equivocan, y el propio script entrega multiplos rotos
por cruce de monedas o capitalizacion con precio viejo.

"A mano" incluye, con el ultimo interino y el EBITDA UDM **reportado por la empresa**
(di cual usaste):

- **P/U** crudo **y** normalizado sin lo no recurrente, diciendo cuanto pesa.
- **P/VL** junto al ROE.
- **Deuda neta / EBITDA** y cobertura de intereses. El EBITDA de yfinance no es el
  de la empresa, y la columna anual del script queda vieja apenas sale un interino.
- **Payout** sobre la utilidad liquida distribuible, no sobre la contable.

Compara contra la propia historia primero y contra pares despues. Descarta como
referencia los multiplos de 2019-2023 en Chile (estallido y pandemia).

- **Un holding se analiza filial por filial**, cada una contra los pares de su
  industria, y se suma en un **NAV con descuento holding**. No se comparan holdings
  entre si, y cotizar bajo libro es lo normal en ellos, no una ganga.
- **En una ciclica el multiplo engaña en los extremos**: P/U bajo en el peak es
  trampa; P/VL bajo en el fondo es normal.

**Precio objetivo: obligatorio, siempre, sin excepcion.** Puede quedar sobre, bajo o
igual al precio actual — un objetivo por debajo del precio es un resultado legitimo y
frecuente, y decirlo es justamente el aporte. Lo que no se acepta es no publicarlo.

```
precio objetivo = multiplo objetivo x metrica por accion normalizada
```

Como elegir el multiplo objetivo, en este orden:

1. **La mediana del propio rango historico de la empresa** en periodos comparables
   (descartando 2019-2023 en Chile). Es la referencia por defecto.
2. Si el negocio cambio de forma permanente (fusion, venta de la filial principal,
   cambio regulatorio), la mediana de los **pares** calculada hoy.
3. Si no hay ninguna de las dos, el multiplo actual, y el objetivo se mueve solo por
   el cambio esperado en la utilidad. **Di explicitamente que es ese caso**, porque
   entonces el objetivo no incorpora re-rating.

**La opcion 1 falla mas seguido de lo que parece, y hay que detectarlo temprano.**
stockanalysis limita la serie anual a 5 años en plan gratuito y macrotrends responde
403 por Cloudflare, asi que en la practica rara vez hay mas de 2021-2025. Como la regla
descarta 2019-2023 en Chile, **quedan dos años utiles y eso no es una mediana**.
Cuando pase: no inventes una banda con dos puntos, pasa a la opcion 3, y escribe en
Valorizacion que ningun precio objetivo del informe incorpora expansion de multiplo.
Pero **publica igual la serie corta que si conseguiste**: cinco años de P/VL y ROE lado
a lado responden solos la pregunta de si el precio subio por utilidad o por multiplo.

**Descompon el retorno esperado en sus dos fuentes.** Junto al precio objetivo, di en
una linea cuanto del recorrido viene de la utilidad y cuanto del multiplo. Si estas en
la opcion 3, la respuesta es "todo de la utilidad, cero de multiplo" y hay que decirlo
asi: el lector tiene que saber que el objetivo no supone que el mercado pague mas.
Un multiplo que ya se duplico o triplico contra su propia historia reciente no es una
fuente de retorno disponible, aunque en terminos absolutos siga pareciendo bajo.

**La opcion 3 tiene un sesgo bajista medido, y hay que decirlo.** En el backtest
(`backtest/RESULTADOS.md` del repo del usuario), la skill publico objetivos ~11 puntos mas
bajos que el mismo modelo sin skill. En un mercado lateral eso acerto (objetivos a 4,8 pp
de lo real contra 8,9 pp); en el alza chilena de 2024-25 (+42% y +18% a 12 meses) fallo la
direccion en 10 de 16 fotos. La normalizacion saca lo positivo no recurrente, el multiplo
queda fijo, y el re-rating nunca entra. Por eso: la opcion 3 es el **piso sin re-rating**,
no la estimacion central. Publica al lado un **escenario con re-rating** (multiplo de pares,
o el de la historia larga si existe, aunque sea pre-2019) y di cual de los dos usa el veredicto.
Las zonas de venta estrechas (hasta ~10% sobre el precio) son herramientas de rango: en un
mercado con tendencia venden demasiado temprano (backtest: +2% contra +24% de mantener).

La metrica por accion cambia segun el caso: **utilidad normalizada UDM** por defecto;
**utilidad de mitad de ciclo** en una ciclica (nunca la del peak ni la del fondo);
**valor libro** cuando la empresa pierde plata o el P/U no significa nada; **FFO** en
rentas inmobiliarias. Ajusta el multiplo por la tasa larga y el riesgo pais de hoy si
la banda historica se formo en otro regimen de tasas, y dilo.

Cuando corras un DCF, **publica los dos numeros** (objetivo por multiplo y valor por
DCF) y explica la diferencia en vez de promediarlos en silencio.

Horizonte declarado: **12 meses**. El objetivo es una consecuencia aritmetica de
supuestos declarados, no una prediccion: se escribe el calculo completo en la seccion
de Valorizacion y solo el resultado sube al resumen de la primera pagina.

**Zonas de compra y venta: las pone el tecnico, las valida la valorizacion.** Van en
el mismo bloque del resumen, en rangos y no en un punto:

- **Zona de compra:** soporte tecnico relevante (SMA200, minimo de 52 semanas, piso
  de consolidacion) **cruzado** con el precio al que el multiplo llega a la parte baja
  de su rango historico. Si los dos coinciden, la zona es fuerte y se dice.
- **Zona de venta / toma de utilidad:** resistencia tecnica (SMA50 desde abajo,
  maximo de 52 semanas) cruzada con el precio al que el multiplo llega a la parte alta
  de su rango.
- **En ILIQUIDAS y en DATOS_SOSPECHOSOS**, los niveles tecnicos describen ruido: se
  publican igual, pero derivados **solo de valorizacion**, y la fila dice
  "sin soporte tecnico util: nivel derivado del multiplo".
- Si el precio actual ya esta dentro de una de las dos zonas, dilo en esa fila.

**DCF** cuando el FCF sea positivo y razonablemente predecible; lo corres tu (es
aritmetica sobre tus supuestos):

```bash
python scripts/dcf.py --fcf ... --deuda ... --acciones ... --precio ... --tc ... \
  --crecimientos ... --beta ... --libre-riesgo ... --costo-deuda ... --peso-deuda ...
```

Declara los supuestos. Si el FCF es negativo o erratico, di que no aplica y por que.

### Paso 6 — Contexto

Sobre la entrega de `contexto`. La pagina de relacion con inversionistas manda sobre
la prensa y sobre los agregadores (calendario incluido). Macro solo si toca la tesis.

**Si la empresa vende un commodity, el analisis empieza por el commodity**: precio,
trayectoria, parte del ciclo, y los pares del mismo commodity. Los pares que
reportan antes adelantan el trimestre. Si falta, pide al `contexto` que lo busque;
no uses un "estado del ciclo" que recuerdes.

### Paso 7 — Tecnico

Indicadores de tu corrida de `datos.py`. Para ver la estructura, `BCS:<NEMO>` en TradingView.
**Si la accion es ILIQUIDA, el tecnico es referencial y se dice explicitamente**:
soportes y cruces de medias sobre transacciones esporadicas describen ruido.

De aqui salen los **niveles concretos** que suben al bloque del resumen: soportes
(SMA200, minimo de 52 semanas, pisos de consolidacion) y resistencias (SMA50 desde
abajo, maximo de 52 semanas). Anotalos con su precio; en el Paso 5 los cruzas con la
valorizacion para armar las zonas de compra y venta.

### Paso 8 — Checklist antes del veredicto

No escribas el veredicto hasta poder marcar todo. Una casilla que no se puede marcar
se declara en el informe y baja la confianza — no se salta en silencio.

- [ ] **Frescura:** ninguna cifra del informe fuera del contraste sale del dossier,
      de un informe anterior o de la memoria; todas citan fuente y fecha de hoy.
- [ ] **Precio** verificado en 2+ fuentes con fecha (`precio`).
- [ ] **Razonado o EEFF con notas del ultimo periodo** extraido de la fuente
      primaria, y las cifras que mueven el veredicto **verificadas por ti en la
      pagina citada**. Si falto el razonado, la confianza baja a "media" (no "baja")
      solo si el EEFF con notas si se verifico.
- [ ] **Ajuste de sector ejecutado**, con el calculo mostrado.
- [ ] **Multiplos a mano**: P/U UDM (crudo y normalizado), P/VL, deuda neta/EBITDA y
      payout, con cifras del ultimo interino.
- [ ] **Precio objetivo a 12 meses calculado y publicado** en el bloque del resumen,
      con el multiplo objetivo y la metrica por accion declarados, y el potencial en
      % contra el precio actual. Un objetivo bajo el precio actual es valido; no
      publicarlo, no.
- [ ] **Zonas de compra y venta publicadas** en el mismo bloque, en rangos, cruzando
      soporte/resistencia con el multiplo. En iliquidas, derivadas solo de
      valorizacion y marcadas como tales.
- [ ] **FCF ajustado** mirado, no el crudo. Si solo hay crudo, dicho y no presentado
      como fortaleza.
- [ ] Cada **"no recurrente"** anclado a una nota del EEFF; lo de prensa, pendiente.
- [ ] **Direccion del mecanismo comprobada y sus patas separadas.** Un efecto
      contable tiene signo predecible; si no aparecio cuando debia, el driver es
      otro. Un efecto de inventario en un distribuidor de commodity se anula sobre
      12 meses, pero puede convivir con una pata operativa que si repite: repartelo.
- [ ] Cada multiplo **contra su propia historia**, no solo contra pares.
- [ ] **La serie cierra:** los trimestres suman el año reportado y la variacion
      interanual calza con la que reporta la empresa (obligatorio si un dato viene
      de prensa).
- [ ] **Acciones en circulacion resueltas**. Si hubo split o canje, UPA a mano.
- [ ] **Fusion**: linea temporal; comparable limpio; ganancia antes de impuestos;
      trimestre-bache y P/U crudo y normalizado; ROE separado entre efecto ventana y
      sinergias.
- [ ] **Banco**: utilidad normalizada de reajustes, revalorizacion e impuesto a 27%;
      perdidas crediticias / ingreso pre-provision vs pares y vs su banda de 3 años;
      intereses y comisiones ex-inflacion y contra los otros bancos; cascada de
      crecimiento por escalon; tasa efectiva contra pares del mismo trimestre (baja
      junto con la inflacion y se revierte junto); patron mensual del trimestre y
      que tiene que repetirse el proximo. Varios bancos: una tabla unica.
      **Trimestre en curso medido con los mensuales ya publicados** (mes aislado =
      acumulado menos acumulado anterior), y **variacion de la UF del trimestre en
      curso contra la del mismo trimestre del año anterior**, que ya es conocible.
- [ ] **Holding**: NAV filial por filial y grafico de segmentos.
- [ ] **Commodity**: precio actual del commodity y parte del ciclo, antes que la empresa.
- [ ] **Varios paises**: crecimiento a tipo de cambio constante publicado junto al de CLP,
      y el tipo de cambio de hoy contra el promedio con que se gano la utilidad UDM.
- [ ] **Contraste** con el analisis anterior hecho (si existe).

### Paso 9 — Veredicto

Escala: **Comprar / Acumular / Mantener / Reducir / Vender**, mas:

- **Conviccion** (alta / media / baja): que tan solida es la tesis.
- **Confianza en los datos** (alta / media / baja): que tan buena fue la
  informacion. Son cosas distintas: se puede tener una tesis fuerte sobre datos
  pobres, y el lector merece saberlo.

Los gatillos son condicionales y verificables, no predicciones. En iliquidas, los
gatillos de precio valen poco: usa gatillos de **evento** (resultados, hecho
esencial, cambio de controlador).

Se busca la combinacion de dos condiciones a la vez: una empresa que **este ganando
plata** y que **todavia este barata**. "Buena empresa, mal precio" es un veredicto
legitimo y frecuente — sobrepagar no se recupera.

### Paso 10 — Informe y archivos

1. **Tu escribes** `CARPETA_TRABAJO/informe.md` con la estructura de abajo,
   precedida del bloque de metadatos que espera el redactor (ver
   `agentes/redactor.md` solo si necesitas el detalle: `EMPRESA, TICKER, FECHA,
   MERCADO, PRECIO, VEREDICTO, CONVICCION, CONFIANZA, CLASE` y opcional
   `SEGMENTOS` para holdings). Para lo que el lector no puede saltarse (precio
   dudoso, trampa contable) usa un bloque `> **ALERTA** ...`.
2. **Tu escribes** `CARPETA_TRABAJO/conocimiento.md` con cuatro secciones:
   - `## Ficha` — identificadores y fuentes estables del ticker: nemo, Yahoo, RUT,
     URL IR y patrones de documentos, estructura societaria y pares, trampas de datos
     de ese ticker, sectores de `references/sectores.md` que aplican. **Sin precios,
     cifras financieras, multiplos ni tesis.**
   - `## Entrada de historial` — `### <AAAA-MM-DD> — <VEREDICTO>`, precio de trabajo,
     tesis, cifras clave con su periodo, gatillos, catalizadores con fecha,
     pendientes para el proximo analisis.
   - `## Linea de predicciones` — una fila de la tabla de `knowledge/predicciones.md`:
     fecha, ticker, precio, veredicto, conviccion, confianza, gatillo principal,
     `pendiente`.
   - `## Fuentes` — solo aprendizajes generales de fuentes (opcional).
3. Lanza el `redactor` (haiku). El HTML lo arma `scripts/armar_informe.py`, no el
   agente: convertir markdown con un modelo fallo dos corridas seguidas (veredicto y
   alertas borrados, "<10%" tragado como etiqueta) con reporte de "todo OK". **No
   aceptes su resumen: corre tu mismo la verificacion final**, que es barata:
   `python scripts/armar_informe.py --verificar --md <CARPETA_TRABAJO>/informe.md
   --salida <html>`. Si falla, el problema esta en `informe.md` o en el script, no se
   parcha el HTML a mano. El dossier, `predicciones.md` y `fuentes.md` los actualiza
   `scripts/actualizar_dossier.py` (tambien via redactor): una edicion a mano borro
   `## Historial` y reporto "OK". Si el redactor no muestra su `VERIFICACION OK`,
   correlo tu (es idempotente): `python scripts/actualizar_dossier.py --ticker <TICKER>
   --empresa "<empresa>" --conocimiento <CARPETA_TRABAJO>/conocimiento.md`.
4. Entrega al usuario el informe en el chat (el contenido de `informe.md` sin el
   bloque de metadatos) y la ruta del HTML.

El nombre `informes/<TICKER>-<AAAA-MM-DD>.html` lleva la fecha a proposito: los
informes quedan uno al lado del otro para comparar.

## Estructura del informe

Manten este orden. La consistencia permite comparar informes entre si y entre
fechas, y evita que el veredicto quede escondido al final.

```markdown
# <Empresa> (<TICKER>) — <fecha>

## Veredicto
**<COMPRAR/ACUMULAR/MANTENER/REDUCIR/VENDER>** · Conviccion: <alta/media/baja> · Confianza en datos: <alta/media/baja>
<Dos o tres frases: que es esto y por que el veredicto.>

| | Precio | Que lo sustenta |
|---|---|---|
| **Precio objetivo (12m)** | **$X** · +/-Y% | <multiplo objetivo x utilidad usada, o DCF> |
| Zona de compra | $A — $B | <soporte tecnico y/o multiplo de piso> |
| Zona de venta / toma de utilidad | $C — $D | <resistencia tecnica y/o multiplo de techo> |

## Tesis en 3 puntos
1. …

## Contraste con el analisis anterior
(Solo si hay dossier.) Que dijimos y cuando, que paso, que gatillos se cumplieron.

## Datos verificados
Precio, fecha de la ultima transaccion real, clasificacion de liquidez,
capitalizacion calculada a mano. Discrepancias entre fuentes.

## Fundamentales
Trayectoria, margenes, utilidad, deuda y flujo; que explica los cambios; ultimo
periodo; normalizaciones con su calculo.

## Los numeros en imagenes
Una o dos frases sobre que mirar en los graficos.

## Valorizacion
Multiplos a mano vs su historia y vs pares. Dividendos. DCF si aplica.

## Tecnico
Niveles y tendencia. En iliquidas: marcado como referencial.

## Riesgos
Los tres que realmente podrian romper la tesis.

## Catalizadores
Con fecha donde se pueda.

## Gatillos
Condiciones verificables para cambiar de opinion, en ambas direcciones.

## Que invalidaria este veredicto
La senal especifica que obligaria a rehacer el analisis.

## Fuentes y fecha de los datos
Cada cifra relevante con su origen y fecha de consulta.

---
<disclaimer>
```

Los graficos que inserta el redactor, en orden: precio contra sus medias (en
iliquidas se ven los huecos); utilidad anual con margen operacional; utilidad por
trimestre agrupada por trimestre con variacion interanual; flujo operacional, capex
y FCF; deuda neta y deuda neta/EBITDA; dividendo por accion y payout. En holdings,
ademas, segmentos (barras horizontales, negativos en rojo), con los datos que tu
pasas en `SEGMENTOS` desde el razonado. Si falta un dato, ese grafico no se emite.

## Reglas que sostienen la calidad

**Toda cifra lleva fuente y fecha.** Un precio sin fecha de transaccion en una
accion iliquida no es un dato, es una suposicion con aspecto de dato.

**Si no encontraste algo, dilo.** "No hay noticias recientes en la CMF" y "no
busque noticias" son afirmaciones distintas.

**No inventes numeros jamas**, y no recicles los de un analisis anterior. Si un
estado financiero no esta disponible, el informe lo declara y baja la confianza.

**Muestra el razonamiento desde los numeros.** Cuando digas "el margen se
comprimio", muestra de cuanto a cuanto y la explicacion mas probable.

**Cuando la respuesta honesta sea "aqui no hay nada que hacer", dila.** En una
accion sin liquidez, "no compres, no vendas, y te aviso si cambia algo" suele ser
el mejor consejo posible.

**Una fuente que contradice el veredicto no lo invierte: lo pondera.** Cuando llegue
input nuevo despues de un informe cerrado —un video, una nota de analista, un
comentario del usuario— y choque con la tesis: di que cambio, vuelve al documento
primario o consigue una segunda lectura independiente, y ajusta en proporcion.
Reescribir el veredicto para calzar con lo ultimo que escuchaste es su propio modo
de fallo; con frecuencia la verdad esta en el medio (un efecto con una pata que
repite y otra que no).

**De un video o analista se toman las cifras, no las conjeturas.** Las cifras que lee
de un estado financiero son verificables y suelen estar bien; sus explicaciones
causales dichas como suposicion ("tendra que ver con...", "se puede deber a...") son
hipotesis del mismo rango que la prensa. Antes de pasarlas a un informe o a un
dossier, buscalas en la nota. Caso real: un contraste con un video adopto como hecho
"las comisiones cayeron por el fin de un convenio" y "los gastos subieron por el tipo
de cambio de las filiales"; los razonados decian otra cosa. Y cuando el analista deja
una pista sin resolver ("vayanse a la nota X"), esa nota es trabajo pendiente tuyo.

**Y la correccion tambien se verifica contra el documento, no contra tu memoria del
video.** Corregir a una fuente se siente como rigor y por eso se hace con menos cuidado
que afirmar. Caso real en esta misma skill: un informe anoto que el video "mezclaba 3 y
6 meses" al citar una revalorizacion de ~27.000 a ~133.000; el estado financiero decia
27.085 en el primer semestre y 133.744 en el siguiente, o sea la comparacion del video
era correcta y la correccion era falsa, y quedo escrita en el dossier como si fuera un
hallazgo. Antes de escribir "el video se equivoco en X", abre la pagina y mira X.
Y distingue **la cifra del encuadre**: un analista puede leer en voz alta la columna
semestral mientras dice "el trimestre"; el numero esta bien y solo el rotulo esta mal,
y eso no es un error de dato.

## Comparar dos acciones

Corre el analisis completo de cada una por separado —la primera ola de ambas puede
ir junta en un mensaje— incluido el checklist para cada una, y recien despues
compara sobre las mismas dimensiones (calidad del negocio, valorizacion, liquidez,
riesgo). Cierra respondiendo para cada una: **¿esta ganando plata de verdad?** y
**¿esta barata?**. "La mejor de dos que no pasan ninguna" es un veredicto legitimo.

## Revisar predicciones

Cuando el usuario lo pida: corre `python backtest/evaluar.py` desde el repo del usuario
(retorno total de cada veredicto contra el equiponderado del IPSA liquido, por
veredicto y con IC de Spearman). Yahoo .SN se congela por semanas: los huecos se
tapan con cierres de stockanalysis en `backtest/precios_extra.csv`, y el script
avisa si las dos fuentes difieren el mismo dia. Despues contrasta sin maquillar los
errores. Un registro que solo destaca los aciertos no enseña nada.

## Modo backtest (foto a una fecha pasada)

Se activa cuando el pedido trae `FECHA_CORTE: AAAA-MM-DD`. Sirve para medir la skill: se
analiza la empresa **como se veia ese dia** y despues `backtest/evaluar.py` (en el repo del
usuario) lo contrasta con lo que hizo el precio. El modo de fallo que corta: usar un dato
posterior a la fecha de corte, que convierte el test en trampa.

- **Precios:** `python scripts/datos.py <TICKER> --anios 5 --hasta <FECHA_CORTE>`. Omite los
  multiplos de Yahoo (son de hoy); se calculan a mano. El precio de corte se verifica en el
  historial de stockanalysis (`/quote/snse/<NEMO>/history/`), no en el feed de Yahoo.
- **EEFF:** solo el ultimo periodo **publicado en la CMF antes** de la fecha de corte. Al
  `lector-eeff` se le pasa en `PEDIDOS_EXTRA`: `PERIODO: <trimestre>; nada publicado despues de <FECHA_CORTE>`.
  Se baja de la CMF **por periodo** (formulario con mes y año); el enlace de la Bolsa de
  Santiago entrega siempre el ultimo EEFF, que es posterior al corte.
- **yfinance fuera de `datos.py`:** `auto_adjust=False` (la serie ajustada descuenta dividendos
  posteriores al corte), `end=<FECHA_CORTE + 1 dia>`, y nada de `.info` ni estados sin recortar.
- **Contexto:** solo noticias, hechos esenciales y precios de commodity fechados hasta el corte;
  el agente `contexto` lista la fecha de cada fuente. Lo que tu recuerdes de despues de esa fecha
  tampoco entra: si notas que lo estas usando, marcalo como fuga.
- **Dossier: no se abre.** Hasta la Ficha trae trampas y fechas posteriores al corte. Los
  identificadores (RUT, URL IR) vienen en el pedido. Nada de `predicciones.md` ni `informes/`.
  El Paso 4 (contraste) se omite.
- **Sin escritura en `knowledge/`** y sin redactor ni HTML. El checklist del Paso 8 se aplica igual.
- **Entrega:** `informe.md` en `CARPETA_TRABAJO` y **`foto.json`** en la `SALIDA` del pedido
  (por defecto `backtest/fotos/<TICKER>-<FECHA_CORTE>-<variante>.json`):

```json
{"fecha_corte": "2025-09-15", "ticker": "BCI", "brazo": "B", "variante": "skill",
 "version_skill": "<la del pedido>", "modelo": "<id del modelo que corre>",
 "precio_corte": 0, "veredicto": "MANTENER", "conviccion": "media", "confianza": "media",
 "objetivo_12m": 0, "zona_compra": [0, 0], "zona_venta": [0, 0],
 "prob_supera_benchmark_12m": 0.5, "rango_12m": [0, 0],
 "gatillo_principal": "...", "fecha_fuente_mas_reciente": "2025-09-12", "fuga": false}
```

`fuga: true` si cualquier fuente es posterior al corte: la foto se excluye de la evaluacion.

Dos campos existen para medir la skill sin que el mercado decida el resultado, y salen de
los escenarios que ya armaste en el Paso 5, no de una corazonada:

- `prob_supera_benchmark_12m` (0 a 1): probabilidad de que el retorno total a 12 meses de la
  accion supere al promedio de las acciones liquidas del IPSA. 0,5 es "no se"; alejate de 0,5
  solo en proporcion a la evidencia (barata **y** ganando plata sube; cara o con utilidad
  inflada baja). Es relativa: una buena empresa en un mercado que sube igual puede quedar en 0,5.
- `rango_12m` [P10, P90]: precios entre los que esperas que este la accion en 12 meses con 80%
  de probabilidad. Usa tus escenarios bajo y alto; si los armaste como "peor caso razonable"
  y no como percentiles, ensanchalos.

Fuera de este modo, `backtest/test-*/` no se lee: son sets de prueba congelados.

**Con `PAQUETE: <carpeta>`** (el modo por defecto del backtest desde el piloto, porque las 6
corridas con web vieron datos posteriores al corte): el paquete ya trae `datos.txt`, EEFF y
razonado del periodo, `contexto.md` fechado y `manifiesto.md`. **Se analiza solo eso: sin web,
sin sub-agentes, sin yfinance.** Los pasos que dependen de agentes (`precio`, `lector-eeff`,
`contexto`) se reemplazan por la lectura del paquete; lo que falte se declara y baja la confianza.
`fecha_fuente_mas_reciente` sale del manifiesto.
El protocolo completo (universo, fechas, variante sin skill) esta en `backtest/PROTOCOLO.md`.

## Archivos

- `agentes/` — instrucciones de cada agente y `formato-entrega.md`, el contrato comun.
- `scripts/datos.py` — capa de datos (liquidez, tecnicos, estados financieros,
  valorizacion). Requiere `yfinance` y `pandas`.
- `scripts/armar_informe.py` — arma el HTML desde `informe.md` y la plantilla, y
  verifica que todo el texto llego (`--verificar`, `--autotest`). Nadie convierte
  markdown a mano.
- `scripts/actualizar_dossier.py` — lleva `conocimiento.md` al dossier,
  `predicciones.md` y `fuentes.md`, y verifica (`--autotest`). Nadie edita el
  dossier a mano.
- `scripts/graficos.py` — graficos SVG del informe, incluido segmentos
  (`--segmentos`); en bancos, `--banco` omite caja y deuda. `--autotest` chequea el
  renderer sin red.
- `scripts/dcf.py` — flujos de caja descontados con supuestos impresos y
  sensibilidad al WACC.
- `assets/plantilla-informe.html` — plantilla del informe.
- `references/chile.md` — CMF, fuentes chilenas, macro y particularidades legales.
- `references/valorizacion.md` — multiplos a mano, comparables, DCF, dividendos,
  holdings.
- `references/sectores.md` — bancos, AFP, aseguradoras, holdings, retail,
  inmobiliarias, ciclicas, Argentina, fusiones.
- `knowledge/playbook.md` — metodologia de los analistas que sigue el usuario. Es el
  nucleo del criterio; leelo en cada analisis.
- `knowledge/fuentes.md` — que fuente sirve para que, en general.
- `knowledge/tickers/` — dossier por accion: Ficha estable + Historial (snapshot).
- `knowledge/predicciones.md` — registro de veredictos.

## Disclaimer

> Este analisis es informativo y educativo, no constituye asesoria financiera ni
> recomendacion personalizada de inversion. Se basa en informacion publica que
> puede estar incompleta o desactualizada —especialmente en acciones de baja
> liquidez— y en supuestos que pueden no cumplirse. Las decisiones de inversion y
> el dimensionamiento de posiciones son responsabilidad de quien las toma.
> Rentabilidades pasadas no garantizan rentabilidades futuras.
