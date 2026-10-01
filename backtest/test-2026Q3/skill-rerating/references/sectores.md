# Sectores con reglas propias

No todos los estados financieros se leen igual. Lee la seccion que corresponda antes
de interpretar las cifras.

> **Metodo, no datos.** Este archivo no describe el estado actual de ninguna empresa
> ni de ningun ciclo. Los ejemplos numericos son ilustrativos. Precios de commodities,
> ratios de un banco o multiplos de un holding se obtienen en cada analisis.

## Bancos

**Ventaja de datos que casi nadie usa:** los bancos reportan a la CMF **mes a mes**.
Busca "reporte mensual de bancos CMF". Dentro del Excel importan dos hojas:

- *Indicadores de rentabilidad y eficiencia*: ROE del periodo y **ROAE** (promedio 12
  meses), el que sirve para comparar.
- *Principales componentes del resultado consolidado por institucion*: estado de
  resultados acumulado de todos los bancos, comparables entre si.

Las paginas de inversionistas de cada banco suelen publicar su reporte mensual
**antes** que la CMF. Los bancos con ADR publican ademas un comentario trimestral en
la SEC (6-K).

**Metricas del sector:** ROE, valor libro y P/U (calibracion P/VL segun ROE en
`references/valorizacion.md`). **Pero el ROE no es el indicador maestro** (ver abajo).

**Las lineas del estado de resultados de un banco, en dos grupos.** El error clasico
es leer la utilidad final sin descomponerla: en un trimestre de inflacion, casi toda
la crecida puede venir de lineas macro/contables y del impuesto.

*Recurrente (el negocio, lo que se proyecta):*

- *Ingresos por intereses*: el credito chileno es **UF + spread**; el spread cae aqui,
  la UF en reajustes. Su crecimiento **ex-inflacion es el test de gestion**. Intereses
  planos o cayendo en un trimestre de utilidad record = el trimestre no es negocio.
- *Comisiones*: base de clientes. Si caen (fin de un convenio, fuga de
  cuentacorrentistas) la erosion es real aunque la utilidad suba.

*No recurrente (macro, contable, tributario — NORMALIZAR ANTES DE JUZGAR):*

- *Ingresos por reajustes*: el efecto de la UF. **No es gestion, es macro.** **Y no le
  pega igual a todos:** el banco con mas activos en pesos indexados a UF captura el
  trimestre inflacionario; el que tiene mas mezcla en USD o filiales extranjeras casi
  no lo siente. Revisa la linea banco por banco.
- *Revalorizacion de activos y pasivos, coberturas, derivados, diferencias de
  cambio*: puede salvar o hundir un trimestre sin que el negocio cambie, sobre todo en
  bancos con filiales en USD. Revisa tambien si el salto es solo comparable favorable
  (el año anterior traia marcas negativas).
- *Impuesto a la ganancia*: **la trampa que mas se repite en los bancos chilenos.** La
  tasa legal es 27%, pero cargan mucho menos via correccion monetaria del capital
  propio, ajustes por tipo de cambio de filiales y bonos con beneficio tributario —
  tasas efectivas de un digito no son raras. Ve a la **nota de conciliacion
  tributaria**, toma la utilidad antes de impuestos y **recalcula a 27%**; publica las
  dos. Un trimestre sostenido por una tasa de un digito no se proyecta.

**El impuesto bajo y los reajustes altos son el mismo mecanismo.** La correccion
monetaria del capital propio crece con la inflacion: en el trimestre en que la UF
infla los reajustes, la misma UF baja la tasa efectiva. Por eso suele aparecer en
**todos** los bancos a la vez (no es "magia" de uno) y por eso **se revierte junto**:
cuando la inflacion se modera, la utilidad recibe el golpe dos veces. Un banco con
filiales en USD suma encima ajustes por tipo de cambio en la conciliacion. La tasa
efectiva de un banco se compara contra la de sus pares **en el mismo trimestre**; si
uno queda muy por debajo del resto (tasa de un digito o cercana a cero), ahi hay algo
propio que explicar partida por partida.

**Si hay un proyecto de ley que cambia la tasa corporativa**, la normalizacion usa la
tasa legal vigente para el periodo, pero el informe dice que tasa regira despues y
cuanto cambia la utilidad normalizada con ella. La remedicion de impuestos diferidos
que la empresa estime al promulgarse es un cargo (o abono) **no recurrente**: se
anota como catalizador con monto, no se proyecta.

**La tasa efectiva se calcula, no se copia del cuadro.** Tasa = impuesto / resultado
antes de impuestos, del estado de resultados. Las columnas **trimestrales** de la
nota de conciliacion tributaria pueden venir mal armadas (un subtotal rotulado como
tasa efectiva que no calza con la aritmetica ni con el razonado). La conciliacion
sirve para las **partidas** (correccion monetaria, articulo 104, diferencias de tasa
de filiales); la tasa, a mano. Si no calzan, dilo y gana la aritmetica.

**Nivel o crecimiento.** Una tasa efectiva baja explica el *nivel* de la utilidad,
pero solo explica el *crecimiento* si la del año anterior era distinta. Para decir
cuanto crecio el negocio, lleva **ambos** periodos a 27% y compara esas utilidades;
para decir cuanto vale, usa la normalizada de hoy.

**La normalizacion de banco no es opcional.** `utilidad normalizada = utilidad
reportada − exceso de reajustes sobre un trimestre normal − revalorizacion/diferencia
de cambio no recurrente, con el impuesto llevado a 27%`. Muestra el calculo. Si falta
el desglose de una linea, dilo y baja la confianza.

**Perdidas crediticias: la metrica de calidad de cartera, preferida sobre el NPL.**
Calculala como **porcentaje del ingreso antes de perdidas**. El denominador es la
linea **"resultado operacional antes de perdidas crediticias"** (ingresos operacionales
menos gastos de apoyo), **no** el total de ingresos operacionales. Usar el total de
ingresos da un numero bastante mas bajo y no comparable con el de nadie. El NPL aislado engaña: un
banco con morosidad baja puede estar entregando una fraccion enorme de su ingreso
pre-provision a provisiones si su ingreso esta deprimido. Compara entre bancos **y
contra la serie de 3 años de cada banco** (la CMF publica el dato mensual acumulado,
mas limpio que el trimestral), calculados hoy.

Una tendencia multianual a la baja es gestion y merece mejor multiplo. Una estancada
alta es seleccion de clientes, no coyuntura: el "barato" ahi es trampa de valor.

- **El monto absoluto de provisiones no es la alarma; la proporcion si.** Provisiones
  que crecen fuerte con un ingreso que crece mas no preocupan. La alarma es
  **provisiones subiendo y utilidad comprimiendose a la vez**.
- **Cada banco tiene su banda.** Juzga el porcentaje del trimestre contra el rango
  propio de 3 años (dentro, arriba o abajo de la banda), no contra un umbral unico.
  Una mejora de un trimestre en un banco con banda alta es temporal hasta que la serie
  diga lo contrario.
- **Separa las provisiones adicionales (voluntarias).** Los bancos chilenos constituyen
  o liberan provisiones adicionales por decision del directorio, no por deterioro de
  la cartera. Calcula el ratio **con y sin ellas**: un trimestre que "empeora" puede ser
  el banco engordando colchon, y un comparable que se ve limpio puede traer una
  liberacion que inflo la utilidad. La constitucion es prudencia (se puede liberar mas
  adelante); la liberacion es no recurrente. Esta en la tabla de desglose del gasto en
  perdidas crediticias del razonado.
- **Serie anual con el acumulado a diciembre.** Los primeros meses del año en la CMF
  son ruidosos (un mes puede traer mas provisiones que ingreso); para los años
  cerrados usa diciembre, y para el año en curso el ultimo mes disponible.

**Descompon la crecida en cascada.** Pon el crecimiento a/a en cada escalon: ingresos
operacionales → resultado antes de perdidas crediticias → antes de impuestos →
utilidad neta. **Donde salta el porcentaje esta quien hizo el trabajo**: si crece mas
antes de perdidas que en ingresos, fue control de gastos; si crece mas antes de
impuestos, fueron las provisiones; si crece mas la neta, fue la tasa efectiva. Solo
el primer escalon (y dentro de el, intereses y comisiones) es negocio.

**Un salto de gastos operacionales se explica con la nota, no con la intuicion.** En
un banco con filiales fuera (EEUU, Peru, Colombia) la hipotesis tentadora es el tipo
de cambio (la depreciacion del peso encarece los gastos convertidos a CLP), pero es
solo una de tres candidatas: **conversion cambiaria, gasto no recurrente
(reestructuracion, indemnizaciones, bonos por metas) o alza estructural**. El
razonado suele decir cual; mira ademas los gastos de la filial en su moneda y el
acumulado del semestre (un trimestre con gasto puntual se diluye en 6 meses). Si fue
no recurrente, normaliza el gasto igual que se normaliza una linea de ingreso.

**Mira los meses dentro del trimestre.** El reporte mensual de la CMF permite ver si
un trimestre fue parejo o si lo salvo un solo mes, y la UF mes a mes adelanta la
linea de reajustes del trimestre siguiente: si la inflacion se concentro en los dos
primeros meses y se modero en el tercero, el proximo trimestre trae menos reajustes
(y mas impuesto). Dilo en el informe como riesgo con fecha.

**El mensual no es solo para mirar hacia atras: es para medir el trimestre que nadie
ha reportado todavia.** Este es el mayor rendimiento por esfuerzo de todo el sector y
es la razon de ser de la skill en la banca chilena.

Los cuatro bancos grandes publican su propio estado mensual en su pagina de
inversionistas entre 5 y 12 dias despues del cierre del mes, **bastante antes que la
CMF consolide el sistema**. Eso significa que en cualquier momento fuera de la ventana
de resultados ya hay uno o dos de los tres meses del trimestre en curso publicados,
con estado de resultados acumulado completo. Restando el acumulado del mes anterior
sale el **mes aislado**, y comparando el promedio mensual del trimestre en curso
contra el promedio mensual del trimestre reportado sale la direccion, medida y no
proyectada, antes de que exista el reporte trimestral.

Reglas de ese calculo:

- **Mes aislado = acumulado del mes menos acumulado del mes anterior.** Nunca compares
  un acumulado contra un mes aislado: es el error que mas se repite al leer estos
  reportes, y produce "sorpresas" que no existen (un acumulado positivo puede contener
  un mes aislado muy negativo).
- **Compara promedios mensuales, no totales**, porque vas a tener dos meses contra tres.
- **Anualizar dos meses buenos es la trampa de base comparable de siempre.** Si el
  ritmo de los dos meses se sale del rango del año, publica un rango y no un punto.
- Si el banco tuvo un cargo extraordinario, sacalo del mes en que se reconocio: las
  notas al pie del mensual suelen cuantificarlo antes que el EEFF trimestral.
- Anota en el informe **cuantos meses del trimestre en curso tienes** y la fecha de
  publicacion del que falta. Es un catalizador con fecha.

**La UF se publica con un mes de anticipacion, asi que la linea de reajustes del
trimestre en curso es conocible hoy.** El valor diario de la UF esta publicado hasta
aproximadamente el dia 9 del mes siguiente, de modo que antes de que termine un
trimestre ya se sabe su variacion completa. Calcula la variacion de la UF del
trimestre en curso y la del **mismo trimestre del año anterior**: si son parecidas, el
trimestre que viene sera el primer comparable a/a limpio de inflacion y ahi se ve el
negocio de verdad; si son muy distintas, sabes el signo del efecto antes que nadie.
Publicalo como tabla de trimestres, no como adjetivo.

**Compara la linea de intereses entre bancos.** Si la mayoria cae, es la economia
(poca demanda de credito), no la gerencia; el que crece contra esa corriente esta
mostrando gestion. Lo mismo al reves: un banco que se pierde la subida de reajustes que
tuvieron todos tiene una posicion en UF distinta, y hay que buscarla en la nota.

**Al analizar varios bancos a la vez, arma una tabla unica** con las mismas lineas y
el mismo trimestre para todos: intereses, reajustes, comisiones, revalorizacion/cambio,
gastos, perdidas / ingreso pre-provision (y su banda), tasa efectiva, crecimiento de la
UPA, P/U contra su historia. Las diferencias entre bancos son el hallazgo.

**El ROE es testimonial, no el indicador maestro.** El banco presta plata propia y
prestada (emite bonos barato y presta mas caro); el ROE mezcla ambas, se dispara en
trimestres de inflacion y no distingue utilidad del negocio de revalorizaciones o de
la nota tributaria. Usalo junto a: intereses y comisiones ex-inflacion, perdidas
crediticias / ingreso, y utilidad normalizada de impuesto.

**P/U contra su propia historia primero.** Un banco en la parte alta de su rango tiene
poco margen de expansion de multiplo; un descuento persistente contra su propia
decada anterior es informacion ("de algo no se fia el mercado"). Si el banco paso por
una fusion grande, su historia previa no es ancla usable. (2019-2023 sigue excluido.)

**El mercado mueve a los bancos en bloque; los resultados no.** Es comun que los
cuatro grandes suban o bajen el mismo porcentaje el mismo dia aunque sus estados de
resultados cuenten historias opuestas. Esa falta de discriminacion es la oportunidad
en ambas direcciones: un banco con utilidad creciendo cuyo P/U se comprime junto al
sector (el precio cae mientras la utilidad sube) es la entrada; uno cuya utilidad se
sostiene en reajustes, tesoreria e impuesto y sube igual que el resto queda expuesto
cuando el mercado vuelva a discriminar. Anota en el informe cuando el precio de un
banco se movio en bloque con el sector a pesar de tener fundamentos distintos.

**Cierra con las condiciones para repetir.** Tras normalizar, enumera por banco lo
que tiene que sostenerse el proximo trimestre para que la utilidad no se comprima
(inflacion, control de provisiones, tasa efectiva, revalorizacion) y conviertelas en
gatillos.

**Contexto chileno:** tras la crisis bancaria de los 80 la industria quedo fuertemente
regulada; los bancos chilenos atravesaron 2008 sin acercarse a quebrar. Los panicos
bancarios importados suelen ser oportunidad mas que amenaza aqui.

**Filtros:** los bancos ligados al retail heredan su ciclo. Los muy poco transados
quedan fuera por liquidez aunque los numeros gusten.

## AFP

**El encaje lo distorsiona todo.** Su rentabilidad depende de las bolsas, no de la
gestion. **Sacalo siempre** antes de comparar periodos.

**Aplica igual a las AFP extranjeras del grupo.** Las AFP de Colombia y Peru tambien
tienen encaje invertido en carteras globales: un buen semestre bursatil aparece en
todos los paises a la vez. Aislado el encaje, el resultado previsional puede caer
mientras el consolidado crece. Si el ticker tiene AFP en cualquier pais, esta
normalizacion no es opcional.

**El encaje colombiano no tributa**, y por eso derrumba la tasa efectiva. Ante una
tasa anomalamente baja en un holding con AFP colombiana, esa es la causa mas
probable. Ganancia bruta inflada y tasa baja son el mismo efecto contado dos veces, y
golpean juntos cuando el encaje se da vuelta.

**Donde esta el desglose del encaje:** en los EEFF de cada filial o en la nota que
separa comisiones de rentabilidad del encaje, no en el razonado consolidado. Si no lo
encuentras, dilo y baja la confianza.

**La metrica recurrente es el ingreso por comision, por filial.** El consolidado puede
tapar la filial mas grande encogiendose. Contrasta comisiones **devengadas**
(resultados) contra **cobradas** (flujos): si ambas caen, es plata que dejo de entrar.

**Dinamica del negocio:** casi todas las AFP tradicionales pierden afiliados, pero las
comisiones **igual suben** porque se cobran sobre sueldos que se reajustan. Cuando
caen afiliados **y** comisiones, la erosion ya es real. Vigila tambien reformas
previsionales que corten el flujo de cotizantes nuevos.

Otras particularidades: intangibles que inflan el libro de algunas AFP; tratamiento
del articulo 107 de la LIR distinto entre ellas; compromisos tributarios asociados a
la liberacion del encaje.

## Aseguradoras de vida y rentas vitalicias

Un negocio de rentas vitalicias dentro de un holding cambia como se leen sus estados
financieros, y el consolidado se ve espectacular.

**El mecanismo.** El pensionado entrega de una vez su saldo (la prima unica) y la
compañia le paga una pension hasta que muera. Entra mucha plata hoy contra una
obligacion de decadas.

**Trampa uno: ese ingreso no es recurrente.** La prima de una poliza vendida no vuelve
a aparecer. El crecimiento del proximo periodo depende de cuantas polizas *nuevas*
venda: **la metrica que manda es el numero de polizas emitidas**, que no esta en
ninguna API (razonado, presentacion, earnings call). Busca tambien el mercado
potencial: sin el denominador no se sabe si son muchas o pocas.

**Trampa dos: NIIF 4 contra NIIF 17.**

| Norma | Como reconoce la prima | Donde rige (verificar vigencia) |
|---|---|---|
| **NIIF 4** | La prima **completa** entra como ingreso al emitir, con la reserva tecnica en el costo de venta | Colombia, hasta 2028 segun lo verificado en 2026 |
| **NIIF 17** | Ingreso **devengado** a lo largo de la vida de la poliza | Chile y la mayoria |

Bajo NIIF 4 **ingresos y costos de venta se disparan juntos**. Si la filial reporta
bajo NIIF 4 y el emisor cotiza en Chile, la conversion se hace al cierre anual, **no
esta en los intermedios ni auditada**: riesgo de re-expresion. Dilo.

**El dato que importa es el margen de servicio contractual (CSM)**: lo que queda entre
prima, pensiones y margen de riesgo. Suele calcularse pero no publicarse; si falta,
dilo y baja la confianza.

**En el balance, cartera y reservas casi se anulan.** Consecuencias:

- **Patrimonio y P/VL** pierden significado: gran parte del balance es de los asegurados.
- **La razon de endeudamiento se dispara sin deuda financiera.** Antes de alarmarte,
  mira la cobertura de costos financieros.
- **El FCF clasico miente por un orden de magnitud**: las primas entran por la linea
  operacional y salen por inversion a comprar los activos que respaldan reservas. Un
  FCF **mayor que los ingresos** es la señal.
- Vigila el **calce**: si lo que rinden las inversiones cubre lo que cuestan las
  reservas. Tasas a la baja o mayor longevidad revierten el aporte.

**Margen bruto que se desploma sin que nada este mal.** Cuando una aseguradora entra a
un grupo de comisiones, el margen bruto consolidado cae por mezcla, no por deterioro.

## Holdings

Holdings chilenos que cotizan (lista para reconocerlos, no para compararlos):
QUINENCO, ALMENDRAL, VAPORES, IAM, ANTARCHILE, COPEC, ILC, SK, mas las sociedades
cascada. **Una empresa con filiales en industrias distintas es holding aunque la
fuente la clasifique como "Industrials"**: el aviso automatico de `datos.py` no se
dispara ahi.

### 1. Un holding se analiza empresa por empresa, y recien despues como conjunto

**No se comparan holdings entre si.** Dos holdings no tienen nada en comun salvo la
estructura societaria. Lo que se compara es **cada filial contra los pares de SU
sector**.

**Paso 1 — Desarmar el holding.** Cada filial con % de propiedad, si consolida o va
por metodo de participacion, e industria (memoria anual o razonado).

**Paso 2 — Comparar cada filial contra su competencia real:**

| Filial | Industria | Contra quien se compara |
|---|---|---|
| <filial> | <industria> | <pares cotizados de esa industria, locales e internacionales> |

De cada filial: si crece o se contrae, si su margen se expande o comprime **respecto
de sus pares**, y si gana o pierde participacion. Una filial que cae menos que su
competencia lo esta haciendo bien aunque sus numeros bajen.

**Paso 3 — Sumar** en el NAV. **Paso 4 — Comparar contra la capitalizacion.**

### 2. Bajo libro es lo normal

Los holdings chilenos cotizan sistematicamente bajo su valor libro. Eso sirve para
**una sola cosa**: desmontar "cotiza bajo libro, luego esta barata". Uno que cotiza
sobre libro suele explicarlo con un ROE alto. Si quieres el contraste, calcula hoy el
P/VL y ROE de tres o cuatro holdings con precio verificado. **No sirve como
comparable de valorizacion**: las referencias que significan algo son **su propia
historia** y **el NAV filial por filial**.

### 3. El descuento holding se mide contra el NAV

```
NAV = Σ (participación % × valor de cada filial, con múltiplos de SU sector)
      − deuda neta del holding
descuento = 1 − capitalización bursátil / NAV
```

Para cada filial:
- **Si cotiza en bolsa**: su capitalizacion de hoy × el % que posee el holding. Es lo
  mas defendible.
- **Si no cotiza**: por el multiplo de sus pares cotizados (EV/EBITDA calculado hoy).
  Di que multiplo y de quien: es el supuesto mas discutible. Ojo con usar el multiplo
  de un par en el fondo de su ciclo.
- **Metodo de participacion**: aporta a la utilidad pero no al EBITDA ni al flujo. En
  el NAV entra por su valor economico.

En Chile el descuento tipico ronda 20-40%. En 15% esta caro para lo que es; en 50% hay
que preguntarse que filial el mercado no cree. En un holding muy endeudado el NAV es
poco robusto: un punto de multiplo mueve mucho el descuento. Muestra la sensibilidad.

**Por que existe el descuento:** doble tributacion del dividendo, minoritario sin
control de la asignacion de capital, menor liquidez, costo de la estructura,
opacidad. Se cierra con eventos concretos (reorganizacion, venta de una filial,
distribucion extraordinaria). Sin uno a la vista, apostar a que se cierre es apostar
a nada.

### 3b. Holding de un solo activo cotizado (IAM → Aguas Andinas y similares)

Aqui el NAV es exacto y el analisis se reduce a una pregunta: **¿el descuento de hoy
es alto o bajo contra su propia historia?** El P/U, el P/VL y el yield del holding
son la filial vista con el descuento; no agregan informacion.

1. **Razon de acciones:** acciones de la filial por accion del holding = % de
   propiedad (de la nota de no controladores, con todos los decimales) x acciones
   de la filial / acciones del holding. Va a la Ficha, para recalcular en un minuto.
2. **Deuda y caja propias:** si el holding no publica estados individuales, compara
   sus pasivos financieros consolidados con los de la filial (identicos = sin deuda
   propia) y resta las cajas. Costos propios = operacional del holding menos
   operacional de la filial.
3. **Serie propia del descuento:** cierres diarios de yfinance de ambas
   (`auto_adjust=False`, solo dias con volumen > 0 en las dos) y
   `1 - holding / (razon x filial)`. Mediana y percentiles excluyendo 2019-2023 en
   Chile. Para IAM replico el promedio de 5 años publicado por BICE, asi que vale
   como historia.
4. **Prueba de dividendos:** yield del holding contra yield de la filial, y cuanto
   de lo recibido traspasa el holding. Si los yields son iguales, el descuento solo
   paga la fuga de costos: comprar el holding no rinde mas y agrega riesgo de
   descuento y menos liquidez.
5. **Objetivo:** NAV con la filial en SU objetivo, menos el descuento mediano.
   **Gatillos en descuento, no en precio**, con la formula escrita en el informe.
6. **La forma de expresar el veredicto relativo:** cuantas acciones de la filial
   compra el mismo monto, y cuanto dividendo pierde o gana el cambio.

Un retorno de 12 meses del holding muy distinto al de la filial **es el descuento
moviendose**, no el negocio.

### 4. Mostrar que segmento gana y cual pierde

Un holding sin desglose por segmento es una caja negra: un segmento con EBITDA fuerte
puede estar tapando otro en perdida operacional. Los datos salen del **razonado** o del
**earnings call**, y se grafican:

```bash
python scripts/graficos.py <TICKER> \
  --segmentos "<Segmento A>=<valor>;<Segmento B>=<valor>;<Segmento C>=<-valor>" \
  --titulo-segmentos "EBITDA <periodo> por segmento" --unidad-segmentos "<unidad>"
```

**En un holding esto no es opcional.**

### 5. El resto

- Utilidad **atribuible a la controladora**.
- Los flujos consolidados de un holding casi no sirven.
- El P/U con filiales ciclicas es una montaña rusa.
- Normaliza extraordinarios (venta de una participacion) antes de proyectar.
- La pregunta de fondo es el **mix**: si las filiales estan todas en buen momento del
  ciclo, o si la que tiraba del carro ya dio lo que tenia que dar.

## Retail

- **Estacionalidad fuerte:** el Q4 concentra ventas. Compara Q1 con Q1.
- **Deterioro de deudores comerciales:** calidad de cartera y termometro del bolsillo.
- **Gastos de administracion contra ganancia bruta:** la relacion que decide el trimestre.
- **Arriendos:** en cadenas con muchas tiendas se comen el flujo operativo.
- **Sale-and-leaseback:** vender los locales y arrendarlos de vuelta infla una vez la
  ultima linea y deja un pasivo de arriendo permanente. El numero que muestra si
  funciona es el **FCF ajustado a 12 meses** (menos arriendos, menos intereses): puede
  ser negativo por años con el crudo positivo. **Nunca cites el FCF crudo de yfinance
  como fortaleza en un retailer.**
- **Marcas propias:** suben margen; defensa efectiva en inflacion.
- **Correlacion sectorial:** un retailer anticipa a sus pares y a los malls.

## Centros comerciales y rentas inmobiliarias

**La utilidad neta y el P/U NO sirven para valorizarlas.** La utilidad incluye la
**revalorizacion de activos**: si tasan un mall mas caro, la diferencia entra como
utilidad sin que llegue un peso; un año sin revalorizar parece un desplome que no
ocurrio. Si mañana tasan todo al doble, el P/U cae a la mitad sin que el negocio
mejore.

**Usa FFO (Funds From Operations)**, la caja del negocio sin esas partidas, y el **FCF
tras expansion**, porque compran centros completos y esa salida no esta en el capex
clasico. **EBITDA subiendo con FFO cayendo** es la divergencia que importa.

**Son intensivas en capital y apalancadas**, expuestas a la UF. Revisa siempre la
trayectoria de la deuda.

## Empresas endeudadas en UF: la contracara de los bancos

En los bancos la inflacion **suma**; en una empresa con deuda en UF **resta**, en la
linea **"resultado por unidades de reajuste"**. Es contable, pero se come la utilidad:
ingresos creciendo con utilidad cayendo en un trimestre de UF alta es el patron.

**Normalizala antes de juzgar el trimestre**, y al comparar dos trimestres revisa
cuanto vario la UF en cada uno. Afecta sobre todo a inmobiliarias, malls,
constructoras, concesionarias y sanitarias.

**Para el multiplo, normaliza a una UF "normal", no a cero.** El reajuste es el costo
real de una deuda indexada, y en una utility la tarifa tambien se indexa. Sacarlo
entero sobreestima la utilidad: publicalo como techo, no como normalizada. Receta:
UF implicita de 12 meses (con la de la empresa en el razonado, o por proporcion
entre los cargos de cada semestre); cargo normalizado = cargo UDM x 3% / UF UDM; la
diferencia, despues de impuestos a 27%, se suma a la utilidad. Muestra los tres P/U:
crudo, normalizado y sin UF.

## Inmobiliarias de venta (constructoras)

Dependen de la tasa y de los subsidios estatales (con tope en UF). Una inmobiliaria
sobre el tope no captura el subsidio y sufre el ciclo completo.

**Estacionalidad fuerte:** ingresos que se reconocen a saltos. Mira a 12 meses.

Las ventas de terrenos **no se repiten** y llegan al flujo con desfase. Normalizalas.

En un ciclo malo, que la utilidad siga **positiva** ya informa: no esta rematando
inventario. Confirmalo con el margen bruto.

**Megaproyectos en consorcio (metodo de participacion).** Las constructoras grandes
ejecutan obras mineras e industriales en JV al 50%. Su resultado entra en
"participacion en asociadas": no pasa por los ingresos, no entra al EBITDA de
covenants y **puede ser un tercio o mas de la utilidad**. Hay tres pasos que no se
pueden saltar:

1. En la nota de inversiones por metodo de participacion, sacar el aporte **por
   consorcio** de cada periodo y calcular la utilidad **sin el consorcio**. Si esa
   cifra esta plana, el crecimiento era del proyecto y no de la empresa.
2. Mirar el **avance fisico** y el **backlog no consolidado**. Un proyecto en su tramo
   final reajusta los costos de termino en la puesta en marcha (suele venir un cargo)
   y deja de aportar. Si el backlog de consorcios se desploma, la utilidad de la JV no
   tiene reemplazo.
3. Revisar la nota de **transacciones con relacionadas**: ingresos (asesorias,
   contratos) que la matriz le cobra al consorcio. Si saltan justo cuando el consorcio
   pierde, el margen consolidado sube con plata que sale del mismo proyecto, y la
   mitad de ese costo vuelve via asociadas. Se trata como no recurrente hasta que la
   empresa lo explique.

## Aerolineas

Un insumo manda: **el combustible de avion** (US$/galon). Antes de juzgar un resultado,
mira que hizo ese precio. Utilidad a la mitad con el combustible al doble, sin
perdidas y con costos sin combustible creciendo menos que los ingresos, es un buen
trimestre.

Reportan en dolares aunque coticen en pesos: usa la vista en USD.

## Ciclicas, mineria y commodities

**El analisis empieza por el commodity, no por la empresa.** La gerencia no cambia el
precio; solo puede llegar al fondo con costos bajos y balance sano.

### 1. Ubicar en que parte del ciclo estamos — con datos de hoy

Busca el **precio del commodity** y su trayectoria (lo trae el agente `contexto`).
**No uses un estado del ciclo recordado ni escrito en ningun archivo**: los ciclos
cambian en un trimestre.

- **Celulosa:** BHKP (fibra corta) y NBSK (fibra larga), US$/t. Futuros de Shanghai,
  informes de mercado forestal y el **precio realizado** que cada empresa reporta.
- **Cobre:** LME y Cochilco. Mira los **cash costs**: precio alto con costos subiendo
  mas rapido no es buen negocio.
- **Petroleo y derivados:** margenes y revalorizacion de inventarios (infla trimestres
  sin ser recurrente).
- **Oferta nueva:** capacidad que entra (plantas, minas) y cierres. Es lo que decide
  cuanto dura el fondo.

### 2. Comparar contra los pares del mismo commodity

| Commodity | Pares a mirar |
|---|---|
| Celulosa | CMPC, Arauco (via Copec), Suzano (`SUZ` NYSE / `SUZB3.SA`), Klabin |
| Cobre | Antofagasta plc, Southern Copper, Pucobre; LME como referencia |
| Litio | SQM, Albemarle, Pilbara |

Si todos los pares tienen margenes deprimidos, es el ciclo y no la gestion: la
pregunta es quien aguanta mejor el fondo. Si uno se despega, hay algo propio. **Los
pares que reportan primero son un adelanto** del trimestre de la empresa.

Ojo con ADR que mezclan monedas en yfinance (precio en USD, balance en moneda local):
el EV/EBITDA sale absurdo. Convierte a mano.

### 3. Los multiplos engañan en los extremos

- **P/U bajo en el peak es trampa**: la utilidad esta en su maximo y va a caer.
- **P/U alto en el fondo puede ser lo contrario.**
- **P/VL bajo en el fondo es normal, no una ganga** — y un patrimonio inflado por
  revalorizacion de activos biologicos abarata el multiplo sin que nada mejore.
- Compara contra el **promedio del ciclo completo** de la empresa.
- **Nunca proyectes crecimiento perpetuo desde el peak** (DCF en `valorizacion.md`).

### 4. La segunda derivada

En la bolsa chilena casi no hay mineras cotizando, pero si empresas de servicios e
ingenieria a la mineria que capturan el ciclo. A veces la oportunidad esta ahi.

**Backlog como indicador adelantado.** Informan por hecho esencial las licitaciones
adjudicadas con montos y plazos. Contrastar backlog contra resultados es de las pocas
formas de anticipar trimestres en Chile.

## Empresas con operacion en Argentina

La NIC 29 distorsiona ingresos, utilidades y multiplos. Busca en el razonado la cifra
ajustada y reporta ambas; la diferencia puede ser la mitad del P/U.

**Antes, verifica la moneda funcional.** Si la entidad adopto USD como moneda
funcional, la NIC 29 no aplica a sus cifras en USD y no hay que buscar una "ajustada"
(pasa con varias energeticas argentinas con ADR). Confirmalo en el 20-F.

## Empresas con operacion en varios paises: crecimiento a tipo de cambio constante

Una empresa que cotiza en CLP y gana buena parte en otra moneda (COP, PEN, BRL, USD)
**convierte sus filiales al peso chileno**. Si esa moneda se aprecia, los ingresos y la
utilidad en CLP crecen sin que se venda un peso mas; si se deprecia, caen sin que nada
empeore. El razonado casi nunca lo separa (ninguno de los vistos usa la expresion "a
tipo de cambio constante"), asi que lo haces tu:

1. **Moneda funcional de cada filial** (nota de bases de presentacion) y **segmentos por
   pais** (nota de segmentos): ingresos, resultado operacional y, si viene, ganancia
   antes de impuestos por pais, periodo actual y comparativo.
2. **Tipos de cambio promedio de cada periodo**, no de cierre (el estado de resultados se
   convierte al promedio). Con yfinance: `CLP=X` / `COP=X` = CLP por COP, etc.
3. **Crecimiento en moneda local** = (cifra en CLP del periodo / variacion del tipo de
   cambio promedio) / cifra en CLP del comparativo − 1. Suma el efecto de todos los
   paises y publica: "de las $X de alza, $Y fueron conversion (Z%)".
4. **Peso de cada pais en la utilidad** (ganancia antes de impuestos menos impuesto por
   segmento, sin la participacion en filiales que se elimina en consolidacion) para
   llevar el efecto hasta la utilidad atribuible.
5. **Mira hacia adelante:** compara el tipo de cambio de hoy contra el promedio con que se
   gano la utilidad UDM. Si la moneda ya se aprecio mucho mas, el proximo trimestre va a
   verse fuerte en CLP por conversion, y el precio suele descontarlo antes. Publica el
   P/U tambien con la utilidad re-expresada al tipo de cambio de hoy, y di que si la
   moneda vuelve a su promedio, el multiplo vuelve al historico.

El diferencial de conversion no es "no recurrente" ni se descuenta de la utilidad: es
real mientras dure el tipo de cambio. Pero **no es gestion**, se da vuelta sin aviso, y
en los gatillos conviene medir el trimestre a tipo de cambio constante antes que en
CLP. Tambien infla el patrimonio via ORI ("diferencias de conversion"): un P/VL que
baja por eso no es un abaratamiento.

## Empresas en fusion o integracion

Cuando el perimetro cambia varias veces en pocos trimestres, casi cualquier variacion
interanual mezcla dos empresas distintas. **Cuando el ticker este en fusion, esta
seccion manda sobre todo lo demas.**

### 1. Antes de mirar un numero, arma la linea temporal

Una fusion tiene **tres o cuatro fechas**, y cada una cambia lo que significan los EEFF:

| Hito | Que cambia |
|---|---|
| **Split / canje de acciones** | El denominador de todo multiplo y de la UPA |
| **Toma de control** | Empieza a consolidar, casi siempre a mitad de trimestre (ese trimestre trae solo parte de la absorbida) |
| **Fusion legal del holding** | Se disuelve la absorbida, entran los accionistas restantes |
| **Fusiones legales por filial** | Cada una mueve el perimetro otra vez |

Buscala en hechos esenciales y razonado, y **escribela en el informe**.

### 2. Solo compara trimestres consolidados por ambos lados

Toda comparacion contra un periodo anterior a la consolidacion completa no significa
nada. Corolarios:
- El acumulado del semestre suele estar contaminado aunque el trimestre no.
- Si hay cifras **proforma** (suma linea a linea de ambas entidades), usalas: pueden
  mostrar ingresos planos donde el reportado muestra +90%.
- Un desglose por segmento interanual tambien esta contaminado.

### 3. Durante la integracion, la linea del negocio es ANTES DE IMPUESTOS

Reemplaza al "llevar el impuesto a 27%" mientras dure la reorganizacion. Los ajustes
tributarios de una reorganizacion **castigan un trimestre y regalan otro**. Es comun
ver la utilidad final creciendo +40% con la ganancia antes de impuestos creciendo
+3%: quien leyo la ultima linea leyo un trimestre que no existio. Publica las dos y di
cual describe el negocio.

### 4. Busca el trimestre-bache y sacalo del multiplo

Casi toda integracion tiene **un trimestre donde la utilidad casi desaparece**
(indemnizaciones, asesorias, sistemas, cargo tributario). El error caro es olvidar que
**queda dentro de la UDM y deprime todo multiplo**. Publica los dos:

```
P/U UDM crudo                     (incluye el bache)
P/U UDM con el bache normalizado  (bache reemplazado por un trimestre normal)
```

Di con que reemplazaste el bache y por que.

### 5. El ROE cae solo, y despues sube solo

El patrimonio se duplica el dia de la fusion; la utilidad combinada llega rezagada:
**el ROE cae por aritmetica**. Y cuando el bache sale de la ventana de 12 meses, **sube
sin que mejore nada**. Conviven dos cifras correctas: ROAE 12 meses (con bache) y
anualizado del periodo reciente (sin bache). La brecha ES el bache. A la tesis de "el
ROE va a subir" descuentale la parte mecanica antes de contarla como sinergia.

### 6. El conteo de acciones no se deja "sin resolver"

Tras split y canje, las fuentes automaticas quedan congeladas en momentos distintos y
difieren. Resuelvelo con los hechos esenciales. **Y no confies en la UPA del emisor**:
divide por el promedio ponderado, y en un año de emisiones (o si usa el conteo
pre-canje) puede salir un orden de magnitud mal. Recalcula la UPA si hubo split o
canje en los ultimos dos años.

## Holdings bancarios (un banco dentro de un holding)

La presencia del banco rompe las metricas generales:

- **El FCF no significa nada**: sale negativo por fondeo y cartera. No lo grafiques.
- **La "deuda financiera" tampoco**: son depositos, bonos y captaciones del banco.
  Deuda neta/EBITDA y cobertura de intereses **no aplican**; dilo.
- **Lo que se mira:** utilidad, patrimonio y sobre todo **ROE**, mas el desglose entre
  banco y el resto. Si el banco es la mayor parte de la utilidad, el analisis parte
  por el banco.
- **Ventaja de datos:** el banco de adentro reporta a la CMF **mes a mes**: permite
  adelantarse al holding y ver el ROE con granularidad mensual.
- El banco suele publicar **su propio razonado**, mas rico que el del holding. Pero
  **no es el consolidado**: faltan aseguradora, costos y deuda del holding, y no
  controladores.
- **Banco + aseguradora de rentas vitalicias = cobertura UF interna.** El banco gana con
  la UF (reajustes); la aseguradora pierde (la UF reajusta sus reservas de rentas
  vitalicias). Un trimestre de UF alta puede dejar al holding con **menos** ganancia
  antes de impuestos que uno de UF baja. Mide cada trimestre el "resto del holding" =
  antes de impuestos del holding − antes de impuestos del banco, y no proyectes el
  efecto inflacion del banco solo sobre el consolidado.
- **Tasa de impuesto baja en fusion: lee la conciliacion antes de llamarla "efecto de la
  fusion".** Si las partidas son correccion monetaria del capital propio y articulo 104,
  es el mecanismo inflacionario de cualquier banco (se revierte con la inflacion, y el
  mensual de la CMF lo muestra antes que nadie), no un abono de la reorganizacion. En ese
  caso el banco si se normaliza a 27%; lo que se lee antes de impuestos es el holding.
