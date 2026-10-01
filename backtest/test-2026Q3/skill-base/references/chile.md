# Adaptador Chile — fuentes y particularidades

Todo lo que hace distinto analizar una accion chilena. Lee esto cuando el ticker
sea de la Bolsa de Santiago (sufijo `.SN`).

## 1. CMF — la fuente oficial

La Comision para el Mercado Financiero publica los estados financieros, hechos
esenciales y memorias de toda sociedad anonima abierta. Es informacion que casi
nadie procesa para small caps chilenas, y ahi esta la ventaja de este analisis.

**Patron de URL** (confirmado agosto 2026):

```
https://www.cmfchile.cl/institucional/mercados/entidad.php?mercado=V&rut=<RUT_SIN_DV>&grupo=&tipoentidad=RVEMI&row=&vig=VI&control=svs&pestania=<N>
```

| pestania | Contenido |
|---|---|
| 1  | Identificacion (direccion, giro, auditores) |
| 3  | Informacion financiera — estados financieros por periodo (03/06/09/12 y ano) |
| 25 | **Hechos esenciales** — lo mas valioso: es la unica "noticia" confiable de una small cap |
| 33 | Estados financieros de filiales |
| 46 | Directores |
| 49 | Memorias anuales |
| 62 | URL a EEFF |
| 76 | Practicas de gobierno corporativo |

**Encontrar el RUT** (el numero sin digito verificador): busca en la web
`CMF <nombre empresa> entidad.php rut`. Cuando lo tengas, guardalo en
`knowledge/tickers/<TICKER>.md` para no repetir la busqueda.

Los RUT ya verificados estan en la `## Ficha` de cada dossier.

**Trampa 1 — leer PDF de analisis razonado y estados financieros (el metodo que
funciona):** no te conformes con "abrelo en el navegador". Camino verificado el
2026-08-28:

1. `WebFetch` sobre la URL directa del PDF. WebFetch no puede leer el PDF, pero
   **guarda el binario en un archivo local** y te da la ruta en el resultado
   (`...\tool-results\webfetch-<n>.pdf`).
2. `Read` sobre esa ruta local. La capa de texto se extrae entera: tablas del
   estado de resultados, balance, flujo de caja y segmentos, mas la imagen
   renderizada de cada pagina.
3. Si `Read` con el parametro `pages:` falla por `pdftoppm not installed`, llama
   `Read` **sin** `pages:` — la extraccion de texto no necesita poppler.

Funciona igual para los PDF de la CMF y para los de las paginas de relacion con
inversionistas. Si da 403, `curl -sL -A "Mozilla/5.0" -o x.pdf "<url>"` y `Read`
sobre el archivo. Detalle completo en `agentes/lector-eeff.md`.

**De donde sacar la URL del PDF:**
- Pagina IR de la empresa (ver 1b): suele linkear el "Analisis Razonado" y los
  "Estados Financieros" del ultimo periodo como PDF directo.
- CMF pestania 3 (informacion financiera): entrega el set por periodo, **incluido el
  analisis razonado**. Es un formulario POST (verificado 2026-09-30 en Aguas Andinas
  e IAM, donde el razonado "no se conseguia" hacia dos analisis):
  `curl -sL -A "Mozilla/5.0" -d "forma=F&mm=<03|06|09|12>&aa=<AAAA>&tipo=C&tipo_norma=IFRS" "<URL entidad.php con pestania=3>"`
  devuelve enlaces `../inc/inf_financiera/ifrs/safec_ifrs_verarchivo.php?auth=...`;
  quitar `../`, anteponer `https://www.cmfchile.cl/institucional/` y bajar con curl
  (PDF directo): razonado, EEFF, resumen de hechos relevantes y XBRL. `tipo=I`
  (individual) solo devuelve archivos si el emisor publica estados separados.
- XBRL para las cifras en formato maquina.

**Trampa 2:** la pestania 25 (hechos esenciales) **no sirve por fetch simple**,
pero **si por POST con curl** (verificado 2026-09-30): campos de rango de fechas
`dd, mm, aa, dd2, mm2, aa2` mas `entidad=<razon social>&rut=<RUT sin DV>&formulario=1`.
Devuelve la tabla con enlaces `/sitio/aplic/serdoc/ver_sgd.php?...` (PDF escaneado,
leer con `Read`). "Sin Informacion" es una respuesta valida y citable. Pestania 101
da las fechas de divulgacion de EEFF y la 102, las juntas por celebrar.

XBRL (estados financieros en formato maquina): https://www.cmfchile.cl/portal/principal/613/w3-propertyvalue-43598.html

## 1b. La pagina de relacion con inversionistas de la empresa

**Buscala siempre, antes que la prensa.** Casi toda empresa listada chilena tiene
un sitio de inversionistas, y es la fuente primaria: la prensa cuenta lo mismo
pero filtrado y a destiempo. Busca `<empresa> relación con inversionistas` o
prueba `investor.<dominio>` / `<dominio>/inversionistas`.

Un buen sitio IR ofrece Centro de Resultados (estados financieros y presentaciones
trimestrales), Analisis Razonado, Hechos Esenciales, Memoria, Clasificacion de
Riesgo, Dividendos, Calendario de resultados, Cobertura de Analistas y a veces
**planillas con series historicas** — que resuelven la limitacion de yfinance de
entregar solo 5-6 trimestres. La URL del IR de cada ticker va en su Ficha.

Lo que hay ahi y no esta en ninguna otra parte:
- **El calendario propio.** Se ha visto a Investing.com dar una fecha de resultados
  distinta a la que anunciaba la empresa. Cuando discrepen, manda la empresa.
- **Las presentaciones trimestrales**, que traen el desglose por segmento y por
  filial en tablas, que es justo lo que se necesita para analizar un holding.
- **Series historicas descargables** para construir la comparacion interanual
  larga.
- **La cobertura de analistas**, para saber quien la sigue (o si no la sigue
  nadie, que en small caps chilenas es lo habitual y explica el descuento).

Si el sitio publica todo en PDF y no se deja extraer, abrelo con el navegador o
cae de vuelta a los articulos de Investing.com sobre el earnings call, que traen
el mismo contenido en texto.

## 2. Precio: verificar siempre contra una segunda fuente

`scripts/datos.py` usa Yahoo Finance, que cubre la Bolsa de Santiago con sufijo
`.SN`. Funciona, pero en ilíquidas repite el ultimo cierre en dias sin
transacciones. Por eso el script separa "ultima fila" de "ultima transaccion
real" — y por eso conviene contrastar:

- Bolsa de Santiago: https://www.bolsadesantiago.com/ (buscar el nemotecnico)
- TradingView: `BCS:<NEMO>` — util para ver la estructura del grafico con el navegador
- stockanalysis.com/quote/snse/`<NEMO>`/
- investing.com (buscar "<empresa> (SN)")

Si dos fuentes discrepan en el precio o la capitalizacion, dilo en el informe en
vez de elegir una en silencio: la discrepancia misma es informacion sobre cuan
observada esta la accion.

## 3. Nemotecnicos y series

Muchas empresas chilenas tienen series de acciones distintas y cotizan por
separado (ej. `SQM-A` / `SQM-B`). Las series difieren en derechos politicos y
liquidez. Confirma que estas analizando la serie que efectivamente podrias comprar.

Esto tiene una consecuencia practica en los datos: para una empresa con dos
series, `marketCap` suele cubrir **toda** la empresa mientras `sharesOutstanding`
cuenta **solo** la serie consultada. Por eso `datos.py` avisa cuando el precio
implicito por la capitalizacion no calza con el ultimo transado, y distingue el
caso de multiples series (razon cercana a un entero, como 2,00x) del caso de precio
viejo (razon arbitraria, donde si hay que recalcular los multiplos).

## 4. Macro chileno que mueve las acciones locales

Consultar cuando sea relevante para la tesis, no por rutina:

| Dato | Fuente | Por que importa |
|---|---|---|
| TPM y IPoM | Banco Central (bcentral.cl) | Tasa de descuento y costo de deuda de toda empresa local |
| IPC | INE (ine.gob.cl) | Reajusta la UF; contratos y deuda en UF |
| UF | bcentral.cl | Deuda, arriendos y muchos precios estan en UF, no en pesos |
| Dolar observado | bcentral.cl | Exportadoras e importadoras: efecto directo en margenes |
| Precio del cobre | Cochilco / LME | Mueve el IPSA completo y el tipo de cambio |
| Tasas EEUU | Fed | Flujo de capitales hacia/desde emergentes |

Regla practica: un retorno nominal en pesos con IPC alto puede ser una perdida
real. Cuando el horizonte sea largo, menciona el retorno en UF.

## 5. Particularidades legales y de mercado

- **Dividendo minimo legal:** las sociedades anonimas abiertas deben repartir al
  menos el 30% de la utilidad liquida del ejercicio, salvo acuerdo unanime. Un
  yield alto puede ser simplemente la ley operando sobre una utilidad puntual, no
  una politica sostenible.
- **FECU trimestral:** los estados financieros se publican a marzo, junio,
  septiembre y diciembre. La fecha de publicacion es el catalizador mas
  predecible de una small cap.
- **Controlador:** casi toda empresa chilena tiene un grupo controlador
  identificable. Revisa quien es y su historial con los minoritarios — en small
  caps esto pesa mas que cualquier ratio.
- **Free float bajo:** una capitalizacion de mercado grande no implica que puedas
  comprar. Mira el float, no solo el market cap.
- **Iliquidez estructural:** en la Bolsa de Santiago hay decenas de emisores que
  se transan por montos irrisorios. El script clasifica esto automaticamente;
  respeta la clasificacion.
- **Impuestos:** las ganancias de capital de acciones con presencia bursatil
  tienen tratamiento especial (art. 107 LIR). No des asesoria tributaria; si es
  relevante para la decision, sugiere consultar a un contador.

## 6. Noticias y analisis

Yahoo Finance casi nunca trae noticias de small caps chilenas (`news: 0 items`).
Para cubrir ese vacio:

1. **Hechos esenciales en la CMF** (pestania 25) — obligatorios por ley, es la
   fuente primaria.
2. Prensa: Diario Financiero (df.cl), El Mercurio Inversiones, La Tercera Pulso.
3. Memoria anual (pestania 49) — la carta del presidente y el analisis razonado
   explican el ano mejor que cualquier resumen.

Si no encontraste noticias, dilo explicitamente en el informe. "No hay noticias"
y "no busque noticias" son cosas distintas para quien lee.
