# Bitacora de fuentes

Que funciono y que no, para no repetir busquedas.

> **Solo conocimiento de fuentes, no datos.** Las fechas indican cuando se verifico
> que una fuente se comporta asi. Lo especifico de un ticker (RUT, URL de su IR,
> patrones de sus documentos, trampas propias) vive en la `## Ficha` de su dossier.

## Verificado

### Yahoo Finance / yfinance
- Cubre la Bolsa de Santiago con sufijo `.SN`, con estados financieros anuales y
  trimestrales incluso de small caps. Un ticker sin sufijo prueba `.SN` primero y
  luego el mercado de EEUU; el error `<X>.SN not found` es inofensivo.
- **Precio fantasma en iliquidas:** repite el ultimo cierre en dias sin transacciones
  con volumen 0. `datos.py` separa "ultima fila" de "ultima transaccion real".
- **La fila del dia en curso** puede traer volumen con cierre NaN: el filtro exige
  volumen > 0 **y** cierre no nulo.
- **El feed `.SN` se congela por semanas** (visto en jul-ago 2026 en varias acciones
  liquidas a la vez, con fecha de congelamiento comun; en los cuatro bancos grandes
  el congelamiento del 17-jul seguia vigente el 12-sep, 57 dias; BICE congelado desde 16-sep). `datos.py` lo marca
  `DATOS_SOSPECHOSOS`. **Nunca un veredicto con el precio de Yahoo sin contrastarlo.**
  Los estados financieros no se ven afectados.
- **`marketCap` y la serie de precios vienen de canales distintos.** A veces el
  marketCap usa un precio viejo (contamina P/U y P/VL del script); a veces es al
  reves: serie congelada y marketCap al dia. Cuando el script avisa de
  inconsistencia, **el precio implicito en el marketCap es un candidato tan bueno
  como la serie**: decide contra una fuente externa. Gratis sirve de tercera fuente.
- **Varias series:** `marketCap` cubre toda la empresa y `sharesOutstanding` solo la
  serie consultada (razon cercana a un entero = series; razon arbitraria = precio viejo).
- **Float declarado inflado** en iliquidas: contrastar con la estructura de propiedad
  real (registro de accionistas CMF, memoria).
- **P/U del script usa la utilidad del año calendario**, no la UDM. Recalcular.
- **EBITDA de yfinance ≠ EBITDA reportado por la empresa**, a veces por mucho (incluso
  menor que el resultado operacional, lo que es imposible). Usar el de la empresa
  (razonado o tabla de covenants) y decir cual.
- **Payout de yfinance** se rompe tan seguido como el P/U (sobre utilidad deprimida o
  mal periodo). Recalcular.
- **FCF de yfinance** no descuenta adquisiciones, compra de activos de largo plazo,
  arriendos ni intereses. En intensivas en capital miente por omision.
- **Solo 5-6 trimestres, con huecos.** Para series largas: IR de la empresa o
  plataforma de pago. Un trimestre faltante se despeja restando del año o del 9M; dilo.
- **La tabla trimestral no siempre trae el trimestre recien publicado.** En temporada
  de resultados, ir a la empresa antes que a la API.
- **`t.get_shares_full(start=...)` detecta dilucion** que `Ordinary Shares Number` del
  balance no muestra (fusiones, aumentos de capital).
- **ADR que mezclan monedas** (precio USD, balance en moneda local): EV/EBITDA absurdo.
- **Noticias de small caps chilenas:** Yahoo casi nunca trae (`news: 0`).

### Precio: segundas fuentes
- `stockanalysis.com/quote/snse/<NEMO>/` — precio al dia; **ojo, sus multiplos pueden
  estar calculados sobre el trimestre anterior**. Verifica precio ahi, calcula
  multiplos tu. (`/quote/sgo/` no existe.)
- **Investing.com** (ficha de la accion) — cierre, anterior, rango y volumen con hora.
  La mejor cuando Yahoo esta congelado. El slug puede ser el nombre antiguo de la
  empresa.
- **Bloomberg Linea** `bloomberglinea.com/quote/<NEMO>:CC/` — funciona por WebFetch,
  texto plano. Validado como tercera fuente de precio para BICE (2026-09-25: precio de trabajo $431,05 verificado aqui cuando Yahoo congelado desde 16-sep).
- **El Mercurio Inversiones** `elmercurio.com/inversiones/acciones/ficha.aspx?id=<NEMO>`.
- **`visfin.cl/stock/<NEMO>`** — sale en busqueda web sin WebFetch.
- **TradingView `BCS:<NEMO>`** — precio vivo cuando Yahoo congela; requiere navegador.
- **Capitalizaciones de terceros se rompen:** Investing suele usar acciones previas a
  la ultima fusion; TradingView multiplica por el cierre anterior. Siempre acciones ×
  precio verificado.
- `bolsadesantiago.com` por WebFetch: pagina vacia (JavaScript).
- **Dolar observado oficial:** `sii.cl/valores_y_fechas/dolar/dolar<AAAA>.htm`, con
  rezago de dias habiles. Decir la fecha del valor usado.

### Estados financieros y analisis razonado
- **Pagina de relacion con inversionistas: la mejor fuente y la que mas se olvida.**
  Razonado, presentaciones con segmentos, hechos esenciales, series historicas
  descargables y **calendario propio** (manda sobre Investing cuando discrepan). Para BICE: **bicecorp.com/investor-relations** reemplaza banco.bice.cl (Radware 403); banco.bice.cl confiable hasta mediados 2026, luego el IR del holding manda (hechos esenciales en PDF, filtro `?category=gobierno-corporativo&subcategory=hechos-esenciales`). Criterio: si el IR del banco tiene Radware detras, buscar el IR del holding (aplica a otros emisores).
- **El razonado sale antes que yfinance** en temporada de resultados.
- **Patrones de URL adivinables** en sitios WordPress
  (`/wp-content/uploads/<AAAA>/<MM>/<nombre>-<periodo>.pdf`; el mes suele ser el de
  publicacion, no el de cierre). Si la URL responde "descarga de archivo", existe.
- **PDF con 403 a WebFetch:** `curl -sL -A "Mozilla/5.0" -o x.pdf "<url>"` los baja.
- **Leer PDF:** `Read` directo sobre el PDF extrae la capa de texto (si `pages:` falla
  por `pdftoppm`, sin `pages:`). Alternativa: `WebFetch` a la URL guarda el binario
  local y da la ruta, luego `Read`. Para PDF grandes, markitdown
  (`file:///...`); si se cuelga, `pip install pypdf` + `PdfReader(...).pages[i].extract_text()`.
- **markitdown intercala columnas** del periodo actual y comparativo: comprobar la
  aritmetica de cada estado.
- **PDF grandes (100+ paginas): `pypdf` es mas rapido que markitdown para buscar una
  nota especifica.** `PdfReader(ruta).pages[i].extract_text()` en un loop, buscando
  el texto de la nota, ubica el indice de pagina en segundos sin renderizar nada.
  Ojo: ese indice es el del **archivo** (0-based + 1), no la numeracion **impresa**
  en la hoja — pueden diferir; cita cual de las dos usas.
- **API de la Bolsa de Santiago**
  `http://apiws.bolsadesantiago.com/ifrs/newobtenerpdf.asp?nemo=<NEMO>`: baja los
  ultimos EEFF con notas (estado de resultados, flujos, deterioros, no controladores,
  **tabla de covenants con DFN/EBITDA y el EBITDA de la empresa**). Tres
  comportamientos vistos: EEFF interino correcto; **EEFF anual anterior** en vez del
  interino; **PDF escaneado sin texto**. Verificar el periodo en la primera pagina.
- **Emisores con ADR:** 6-K y 20-F en SEC EDGAR, a veces antes que la CMF, con
  comentario trimestral de la gerencia.
- **Investing.com "earnings call transcript" / "Q<n> slides"** y **quartr.com**:
  desglose por segmento y guia de la gerencia en texto plano cuando el PDF no se deja.
- **findata.cl** (pago, prueba gratis): trimestrales y 12 meses, series largas, **FCF
  ajustado y tras expansion**, cuadro ganancia bruta / operacional / antes de impuesto.
- **Actas de juntas:** emisiones de acciones liberadas de pago, que no estan en ninguna
  plataforma.
- **Reporte mensual de bancos CMF:** hojas "indicadores de rentabilidad y eficiencia"
  y "principales componentes del resultado consolidado por institucion". Los bancos lo
  publican antes en su IR. Receta verificada 2026-09-13: el indice
  `cmfchile.cl/portal/estadisticas/626/w4-propertyvalue-28911.html` lista cada mes con
  su `w4-article-<id>.html`; el Excel se baja con `curl -sL -A "Mozilla/5.0"` (WebFetch
  trunca binarios) y se lee con `openpyxl.load_workbook(..., data_only=True)`. Hojas
  utiles: "Ind. de Rentab. y Eficiencia" (ROE, ROAE 12m, eficiencia), "Estado del
  Resultado Bancos 1" y "2" (intereses, reajustes, comisiones, provisiones, "RESULTADO
  OPERACIONAL ANTES DE PERDIDAS CREDITICIAS", utilidad), "Est. Situacion Financ.
  Bancos", "Ind. R. Credito Provisiones", "Ind. Mora y Deteriorada". El dato es
  **acumulado**: el mes aislado sale restando el mes anterior. Ojo: "Resultado
  operacional bruto" es otra definicion, no el ingreso antes de provisiones. En
  Windows fijar `PYTHONIOENCODING=utf-8` para los nombres con tilde.
- **Paginas de calendario IR de bancos** (Chile, BCI, Itau): JavaScript; WebFetch las
  devuelve vacias, usar navegador. **UF diaria oficial:**
  `sii.cl/valores_y_fechas/uf/uf<AAAA>.htm`.
- **Santander Chile en EDGAR:** el cuadro trimestral de la conciliacion tributaria
  del EEFF puede no calzar con la aritmetica; ver `references/sectores.md` (tasa a mano).

### Prensa y hechos esenciales
- **Toda cifra de prensa es hipotesis.** Fallos vistos: cifras de un año presentadas
  como del siguiente, ganancia bruta presentada como EBITDA, resultado total en vez de
  atribuible, trimestre del año anterior en un titular sin año. **Sin año explicito,
  no se usa.** En empresas en fusion, la prensa no sirve ni de respaldo.
- **Hechos esenciales que no salen en Yahoo aparecen en prensa sectorial.** Buscar
  `"<empresa>" "hecho esencial" <año>` y `"<empresa>" deterioro OR junta OR dividendo
  OR "aumento de capital"`. Los titulos y fechas aparecen aunque la pagina de 403: se
  sabe que existen, no que dicen — declararlo asi.
- **Articulos de marketscreener** (`es.marketscreener.com/noticias/...`) traen ventas y
  utilidad trimestral de chilenas chicas aunque el sitio de 403.
- Prensa util: Diario Financiero, El Mercurio Inversiones, La Tercera Pulso, El
  Mostrador Mercados, portales mineros (tono de nota de prensa de la empresa: cifras
  y fechas si, opinion no). Para emisores andinos, prensa colombiana y peruana.

### CMF
- Patron de URL y pestañas en `references/chile.md`.
- Verificado (2026-09-13): `yfinance.Ticker(<X>.SN).info["regularMarketPrice"]` y `currentPrice` pueden seguir vivos mientras `history()` está congelada; sirven de segunda fuente de precio gratis (con marca `regularMarketTime`).
- Verificado (2026-09-13): `stockanalysis.com/quote/snse/<NEMO>/history/` entrega la serie diaria (apertura, máximo, mínimo, cierre, volumen) por WebFetch; calzó exacto con Yahoo en las ruedas previas al congelamiento y permite recalcular SMA/RSI/MACD reales cuando el feed de Yahoo falla.
- Verificado (2026-09-13): tipos de cambio promedio para medir crecimiento a tipo de cambio constante se obtienen en segundos con yfinance (`CLP=X`, `COP=X`, `PEN=X`, `BRL=X`, etc.); el cruce CLP por moneda local = `CLP=X` / `<MON>=X`.
- Verificado (2026-09-13): en la CMF, el Análisis Razonado se baja desde la ficha del RUT, pestaña Información Financiera, enviando el formulario con los cuatro selects `mm`, `aa`, `tipo` y `tipo_norma`; los links resultantes llevan token de sesión de un solo uso (bajar con curl en la misma tarea). La API de la Bolsa de Santiago entrega el EEFF, no el razonado.
- Verificado (2026-09-23 — WATTS): **precio fantasma en acciones iliquidas confirmado nuevamente.** Cuatro fuentes de precio coincidiendo no prueban que hubo transaccion: en acciones iliquidas todas arrastran el mismo cierre anterior. La firma de un dia sin transacciones es variacion 0,00% con rango del dia de un solo punto. Contrastar siempre contra la ultima barra con volumen real.
- Verificado (2026-09-23 — WATTS): el campo "Vol. Prom. (3M)" de `visfin.cl` viene en **acciones**, no en millones de pesos. Leerlo como pesos lleva a concluir que la accion es liquida cuando no lo es.
- Verificado (2026-09-23 — WATTS): API de la Bolsa de Santiago `http://apiws.bolsadesantiago.com/ifrs/newobtenerpdf.asp?nemo=WATTS` entrega los EEFF completos con notas.
- Verificado (2026-09-23 — WATTS): **El EBITDA de yfinance esta mal en acciones iliquidas.** Para WATTS entrega $30.735 MM para 2025, cifra que implica una depreciacion anual menor que la de un solo semestre reportado; con ella el deuda neta/EBITDA sale 6,2x en vez de ~3,3x. Calcularlo a mano (operacional + D&A de la Nota 27).
- Verificado (2026-09-24 — SQM-B): `apiws.bolsadesantiago.com/ifrs/newobtenerpdf.asp?nemo=<NEMO>` es la via mas confiable para bajar EEFF completos con notas de emisores chilenos: funciona con `curl -sL -A "Mozilla/5.0"`, entrega el ultimo periodo disponible y no requiere pasar por la CMF. Confirmado en tres tickers distintos.
- Verificado (2026-09-24 — SQM-B): `www.cmfchile.cl` y varios sitios corporativos chilenos fallan por WebFetch con error de certificado ("unable to verify the first certificate"); usar `curl` via Bash para esos dominios.
- Verificado (2026-09-24 — SQM-B): La pestaña de hechos esenciales de la CMF sigue sin ser accesible por fetch: requiere navegador real.
- Verificado (2026-09-24 — SQM-B): `pypdf` extrae bien el texto de los PDF de la Bolsa de Santiago (no son escaneados); buscar por texto con un script corto es mas rapido que hojear paginas.

## Fallidas

- **CMF pestaña de hechos esenciales por WebFetch:** devuelve el formulario vacio
  (carga por interaccion). Navegador o busqueda por texto.
- **PDF de la CMF:** extraccion a veces binaria. Vistas HTML/XBRL o navegador.
- **Enlaces `cmfchile.cl/.../safec_ifrs_verarchivo.php?auth=...` de buscadores:** token
  de sesion y periodos viejos. No confiar en su fecha.
- **Press releases en PDF de algunas empresas:** binario ilegible. Usar transcripts de
  Investing.
- **IR de empresas como SPA tras Cloudflare/firewall:** 403 a WebFetch, curl y
  markitdown. Navegador, o API de la Bolsa.
- **marketscreener.com (fichas):** 403 por WebFetch.
- **YouTube:** markitdown devuelve solo el footer; yt-dlp y youtube-transcript-api dan
  429 desde esta maquina. Abrir el video en el navegador y leer el panel de
  transcripcion.
- **`pypdf` no viene instalado**; se instala con pip si hace falta.
- **`watts.cl` y `cmfchile.cl` fallan por WebFetch con error de certificado SSL**
  (2026-09-23 — WATTS): usar `curl -sL -A "Mozilla/5.0"` via Bash para descargar.
- **Boletines diarios de precios internacionales de ODEPA** (2026-09-23 — WATTS):
  se publican en PDF que WebFetch no puede extraer como texto. Usar curl o navegador
  para acceder a `odepa.gob.cl`.


## Series historicas de multiplos (aprendido 2026-09-24)

- **stockanalysis.com** `/quote/snse/<NEMO>/financials/ratios/` trae P/U, P/VL y ROE
  por año, pero **el plan gratuito corta en 5 años** y `?p=10Y` no lo cambia. Para una
  empresa con ADR, la pagina del ADR (`/stocks/BCH/`, `/stocks/BSAC/`) da exactamente
  los mismos P/U y P/VL, porque ambos son invariantes a la denominacion: no sirve para
  alargar la serie.
- **macrotrends.net** responde **403 (Cloudflare)** tanto por fetch como por navegador.
- Consecuencia practica: **la mediana historica de 10 años no es obtenible con fuentes
  gratuitas**. Planifica el Paso 5 sabiendolo y usa la opcion 3 declarada.

## UF diaria (aprendido 2026-09-24)

- `https://mindicador.cl/api/uf/<AAAA>` devuelve la serie diaria completa del año en
  JSON, sin autenticacion. **Incluye los valores futuros ya publicados**, que llegan
  hasta cerca del dia 9 del mes siguiente. Sirve para calcular la variacion de la UF de
  un trimestre calendario ya cerrado *o en curso*, que es lo que mueve la linea de
  reajustes de los bancos y de cualquier empresa endeudada en UF.

## Reportes mensuales de bancos (aprendido 2026-09-24)

- La **CMF** publica el consolidado del sistema con bastante rezago: el de agosto-2026
  estaba agendado para el 30-sep-2026. Hay una agenda oficial de publicaciones que
  conviene mirar antes de buscar un mes que quizas no existe.
- Cada banco publica **su propio** estado mensual mucho antes: Banco de Chile en
  `sitiospublicos.bancochile.cl`, BCI en `bci.cl`, Itau en `ir.itau.cl`
  (Circular CMF 18, en ingles y **con comparativo del mismo mes del año anterior y
  notas al pie que cuantifican los efectos extraordinarios**, el mas util de los
  cuatro), y Santander lo sube a **SEC EDGAR como 6-K** con el archivo `<mes><aaaa>.pdf`.
- Para comparar bancos entre si, el xlsx de la CMF es lo unico homogeneo. Hojas
  `Estado del Resultado Bancos 1` y `2`. Al leerlo con pandas: la fila de encabezado es
  la que contiene "Instituciones", **hay columnas completamente vacias que descuadran
  el indice** (usa `dropna(axis=1, how="all")` antes de nada) y los nombres llevan
  tilde (`Banco de Crédito e Inversiones`, `Banco Itaú Chile`), asi que un match sin
  acentos falla en silencio.
- Signo de la columna "Gasto en provisiones adicionales": **positivo es liberacion**
  (ingreso), negativo es constitucion (gasto).

## Aprendizajes 2026-09-24 (NUAM)

- **stockanalysis.com entrega la serie diaria real de acciones chilenas, pero solo 50 filas** por pagina de historial, sin importar el parametro `range` (probados 1Y, 6M, 3M, 5Y: siempre las mismas 50). Suficiente para SMA20 y SMA50; **no alcanza para SMA200**, que hay que estimar de otra fuente y marcar como estimacion. Se lee con `curl_cffi` impersonando Chrome y parseando las filas `<tr>` del HTML; el endpoint `/api/symbol/.../history` devuelve 404.
- **Un feed congelado y un feed con huecos son fallas distintas, y la segunda es mas peligrosa.** En NUAM, Yahoo daba un maximo de 52 semanas de 7.906,90 cuando el real era 8.651,00: no solo estaba atrasado, le faltaban ruedas. Cuando `datos.py` marca `DATOS_SOSPECHOSOS`, **no basta con reemplazar el precio: hay que recalcular todo el tecnico sobre una serie externa**, porque las medias y los rangos de 52 semanas tambien estan malos.
- **Los subtitulos de YouTube se bajan con `yt-dlp --skip-download --write-auto-subs --sub-langs "es.*,es"`** cuando la API interna `get_transcript` devuelve HTTP 400 (que es lo que le pasa a `bajar_transcripts.py` del proyecto). El VTT automatico repite lineas en cascada: hay que deduplicar por texto y remarcar el tiempo cada 30 segundos para poder citar minutos.
- **Para contrastar un video con el precio de hoy, hay que buscar el cierre del dia en que se grabo.** El multiplo que cita un analista es correcto a su fecha y puede estar completamente desactualizado a la de lectura: en NUAM, las "15 veces" del 28-ago eran exactas ($6.434,10 / UPA UDM $424,91 = 15,1x) y once ruedas despues eran 18,6x con los mismos estados financieros.
- Cuando el agente `contexto` devuelve multiplos de pares desde snippets de busqueda, **quedan sin fecha comun y sin P/VL ni ROE**. Sale mas barato y mas confiable que el orquestador los saque el mismo con `yfinance.Ticker(t).info` en un solo script: entrega P/U, P/VL, EV/EBITDA, ROE, yield y market cap de quince pares en una corrida, todos a la misma fecha.

- **Replica `.SN` de acciones de EEUU en Santiago pierde liquidez si el precio se aleja.** PEP.SN dejo de transar desde 8-jun-2026 (29 acciones, precio fantasma $143,58 CLP). `datos.py` se corrigio para preferir el ticker de origen (PEP en Yahoo, sin sufijo) cuando la replica no transo en el ultimo mes. **Nunca usar el precio de PEP.SN como referencia.**

## Aprendizajes 2026-09-24 (SQM-B)

- **SEC EDGAR (6-K) es la via para localizar volumenes y precios realizados de produccion** de emisores chilenos con ADR: los 6-K replican los earnings releases y traen segmento por producto; el EEFF de CMF/Bolsa no los trae desglosados. Se ubica por CIK (buscador JSON oficial `sec.gov/files/company_tickers.json` o URL directa `data.sec.gov/submissions/CIK<10 digitos>.json`); la busqueda por razon social en español no devuelve resultados.
- **Cuando una accion chilena con ADR tiene feed congelado en Yahoo pero su ADR esta abierto, el tecnico (SMA, RSI, MACD, rangos 52s) debe hacerse sobre el ADR en NYSE y luego convertido al dolar observado del dia.** No basta con reemplazar el precio: las medias moviles y los rangos de la serie truncada estan distorsionados. El ADR tiene feed completo (NYSE abre todos los dias habiles) y es mas confiable que el local para esta accion.
- **marketindex.com.au devuelve 403** tanto por WebFetch como por navegador (Cloudflare).

## Aprendizajes 2026-09-25 (PEP)

- **10-Q y 10-K de empresas de EEUU sin replica .SN en Santiago:** el equivalente del analisis razonado es el MD&A del 10-Q/10-K (Management Discussion and Analysis). La guia anual completa suele estar solo en el 8-K de resultados (anexo 99.1), no en el 10-Q. Listado de filings por CIK vía JSON: `data.sec.gov/submissions/CIK0000077476.json` (format CIK con ceros a la izquierda, 10 digitos). Acceso: `https://www.sec.gov/Archives/edgar/data/77476/<accession sin guiones>/<primaryDocument>`.
- **Defensivos de EEUU (consumer staples) se valorizan con la tasa larga.** La banda historica de multiplos P/U se ajusta por el diferencial entre el rendimiento de utilidad y el bono a 10 años (^TNX en Yahoo), no por el multiplo en abstracto. Con dos o mas cierres de año en regimenes de tasa distintos, reconstruir el P/U normalizado (core menos items no recurrentes) de cada cierre y ver si la variacion de multiplo calza con la variacion de la tasa: si el diferencial (rendimiento de utilidad menos bono) se mantiene, el precio se movio por la tasa, no por una ganga o sobrevaloración nueva.

- Holdings con planilla xlsx en IR (MZIQ): la "Planilla Financiera para modelar" trae la serie trimestral completa desde 2018 y ahorra bajar cinco EEFF. Viene acumulada en el año: restar para aislar trimestres.
- tradingeconomics.com/commodity/copper devuelve por WebFetch el precio del dia con fecha explicita; sirve mejor que la prensa chilena para "cobre hoy".
- Investing.com via WebFetch funciona para el precio de acciones chilenas y colombianas (TERPEL) y para USD/CLP; es mas rapido que el navegador.
- Cuando `Read` con `pages:` falla por falta de `pdftoppm`, `pypdf` extrae el texto; en Windows hay que forzar stdout a UTF-8 o escribir a archivo.
- **Tipo de cambio constante sin cifras en moneda local:** yfinance `CLP=X` y `COP=X` (o la moneda
  que toque) promediados por periodo calendario dan el cruce CLP por moneda extranjera en una
  linea de Python. Wise solo da ventanas moviles y no sirve para eso.
- **Multiplos historicos de una chilena cuando stockanalysis corta en 5 años:** el precio de cierre
  de cada año sale de yfinance (las series viejas estan bien aunque la reciente este congelada) y se
  divide por el patrimonio y la utilidad anuales de `datos.py`. Filtrar `Volume > 0` antes de tomar
  el ultimo cierre del año.
- **Diario Estrategia** publica los hechos esenciales de emisores chilenos casi textuales y con
  fecha: es la mejor via cuando la CMF (pestania 25) no se deja leer por fetch.
- 2026-09-30: **analisis razonado de cualquier emisor via CMF**: la pestaña 3 de `entidad.php` es un formulario POST (`forma=F&mm=<MM>&aa=<AAAA>&tipo=C&tipo_norma=IFRS`, con el `rut=` sin DV) y devuelve enlaces `safec_ifrs_verarchivo.php?auth=...` descargables con curl (anteponer `https://www.cmfchile.cl/institucional/`). Trimestres validos: 03, 06, 09, 12. `tipo=I` (individual) no devuelve archivos para holdings que no publican separados (caso IAM).
- 2026-09-30: **hechos esenciales CMF por rango de fechas** se leen por curl con POST (el agente contexto lo logro; el lector-eeff no): "Sin Informacion" es una respuesta valida y citable.
- 2026-09-30: **descuento holding con serie propia**: cierres diarios de yfinance (`auto_adjust=False`, solo dias con volumen > 0 en ambas) de holding y filial cotizada, con la razon de acciones de la filial por accion del holding. Replico el promedio de 5 años publicado por BICE para IAM (18%), asi que sirve como historia propia del descuento.
- 2026-09-30: para holdings de un activo cotizado (IAM), la serie propia del descuento con yfinance replica la de BICE. Guardar la razon de acciones de la filial por accion del holding en la Ficha para recalcularla en un minuto.
- 2026-09-30: la **direccion del mecanismo de inventarios** en un distribuidor de combustibles se comprueba con el Brent de cierre de trimestre (`yfinance BZ=F`, `resample("QE").last()`). Si el Brent cae en el trimestre y el EBIT sube, hay una pata operativa que no se puede etiquetar como inventario.
