# Playbook de analisis

Metodologia destilada de los analistas chilenos que el usuario sigue. Es la forma
en que el quiere que se lea un estado financiero, y deberia notarse en cada informe.

> **Este archivo enseña metodo, no trae datos.** Los ejemplos numericos son
> ilustrativos (cifras inventadas) y no describen a ninguna empresa real. Nada de
> aqui se cita en un informe como dato de una empresa.

**Fuentes del metodo (videos):** Inversor Chileno (Luis) —
[resultados trimestrales multi-empresa](https://www.youtube.com/watch?v=UZrNR2XdthI),
[bancos](https://www.youtube.com/watch?v=rm8clsyTPe4),
[AFPs y bancos](https://www.youtube.com/watch?v=yzgrprgcC98),
bancos 2T26 (transcripcion en `transcripts/video-bancos-2T26.txt` del proyecto). ·
Jistuven (Jose Ignacio Stuven) — [valor intrinseco](https://www.youtube.com/watch?v=wEed_epHbDI),
[retail](https://www.youtube.com/watch?v=qACVAh4HZXQ),
[gas](https://www.youtube.com/watch?v=IPJ0HROZgL4). ·
Tercer analista, con findata.cl —
[resultados 1](https://www.youtube.com/watch?v=fHtOJI3hW9I),
[resultados 2](https://www.youtube.com/watch?v=jVGCUpo-3cI).

## Las tres escuelas

**Inversor Chileno — lectura sistematica de resultados trimestrales.** Recorre
empresa por empresa cada temporada leyendo el estado de resultados linea por linea.
Su valor esta en la comparabilidad y en el habito de **normalizar** antes de opinar.
Proposito declarado: que la gente aprenda a leer los numeros y decida sola.

**Jistuven — valor intrinseco caso por caso.** Value investing: comprar activos por
menos de lo que valen. Hace flujos de caja descontados, y su conviccion mas repetida
es que el flujo de caja libre manda sobre el EBITDA.

**Tercera escuela — el forense del estado financiero.** Trabaja con findata.cl y su
reflejo es uno solo: **cuando los ingresos y la utilidad cuentan historias
distintas, hay gato encerrado, y se resuelve abriendo el PDF y siguiendo las
notas.** Su aporte propio es el flujo de caja ajustado y el escepticismo ante lo que
la empresa dice de si misma.

Se complementan: el barrido dice donde mirar, la autopsia decide, el forense
descubre que el numero titular estaba maquillado.

## 0. El reflejo que ordena todo: ingresos y utilidad que no conversan

Cuando los ingresos suben y la utilidad baja (o al reves), **no inventes la
explicacion: anda al estado financiero y sigue la linea hasta encontrarla.** Casi
siempre esta en uno de estos lugares:

| Donde aparece | Que significa | Patron tipico |
|---|---|---|
| **Unidades de reajuste** | La UF subio y la empresa esta endeudada en UF. Contable, no operativo | Ingresos crecen, utilidad cae en un trimestre de inflacion alta |
| **Impuesto a la ganancia** | Impuestos diferidos o abonos maquillando el comparable | Perdida antes de impuestos que termina en utilidad |
| **Otras ganancias** | Venta de activos inflando la utilidad | Ingresos planos o cayendo y utilidad subiendo |
| **Costos financieros** | La deuda se comio la operacion | Costos financieros mayores que el resultado operacional |
| **Diferencias de cambio** | Pasivos o filiales en otra moneda | Trimestre que cambia de signo sin cambio operativo |

**Encadena las notas.** No basta con ver que subieron los "gastos de
administracion": anda a la nota que los desglosa, y de ahi a la que desglosa esa.
Asi se distingue un alza estructural (sueldos que no van a bajar) de un gasto
puntual.

## 0b. Mira a 12 meses, no solo el trimestre

El trimestre trae estacionalidad, contabilidad y ruido; la serie de doce meses
moviles muestra la direccion. Aplica sobre todo a margenes, flujo de caja y a
negocios estacionales (inmobiliarias, retail, constructoras).

Corolario: **un ingreso que crece en pesos con inflacion alta puede ser
decrecimiento real.** Ajusta por UF antes de celebrar.

## 1. Normalizar antes de comparar (el habito central)

Ningun numero titular sirve crudo. Antes de decir si un trimestre fue bueno hay que
sacarle lo que no se va a repetir:

- **Efectos puntuales vs estructurales.** Deterioros, demandas, venta de un terreno,
  impuesto diferido: inflan o hunden un trimestre sin decir nada del negocio. La
  pregunta es siempre "¿esto se repite el proximo trimestre?".
- **Efectos de mercado ajenos al negocio.** En las AFP hay que sacar la rentabilidad
  del encaje, que depende de las bolsas, no de la gestion.
- **Resultado operacional vs no operacional.** Margen bruto y operacional cayendo con
  utilidad neta subiendo fuerte es el caso de manual: la explicacion no esta en el
  negocio sino en tesoreria (tipo de cambio, revalorizaciones). Una empresa que gana
  por diferencia de cambio no gano vendiendo.
- **Hiperinflacion argentina (NIC 29).** Con los mismos estados financieros, la
  cifra nominal y la ajustada pueden dar P/U muy distintos y conclusiones opuestas.
  Reporta ambas.

Cuando normalices, **dilo y muestra el calculo**. "Quitando el efecto X, la utilidad
antes de impuestos habria sido Y" es la frase que convierte una tabla en analisis.

**Dos disciplinas que evitan normalizar al voleo:**

1. **Un efecto es "no recurrente" solo si lo leiste en la nota.** No basta con que
   suene a extraordinario ni con que la prensa lo diga. Ancla cada partida a la nota
   del estado financiero. Si solo la tienes de prensa, escribela como pendiente y
   baja la confianza.
2. **Comprueba la direccion del mecanismo.** Un efecto contable tiene signo
   predecible. Si una revalorizacion de inventarios ayudo cuando el commodity subio,
   cuando baja **deberia restar**. Si el efecto que "deberia" haberse dado vuelta no
   aparece, el driver real es otro, casi siempre operativo, y ese es el hallazgo. Y
   un mismo segmento puede tener **dos patas**: una de timing (no repite, se anula
   sobre 12 meses) y una operativa (repite). Repartelo; no etiquetes todo con una.
3. **Ubica la partida en la linea del estado de resultados antes de restarla.** Las
   notas usan palabras ambiguas: "resultado bruto" puede querer decir *antes de
   impuestos*, no ganancia bruta. La nota que desglosa la linea (ej. "Otras ganancias
   (perdidas)") dice donde esta el cargo; si la sumas donde no esta, normalizas dos
   veces o ninguna.

### 1b. Descompon el crecimiento por naturaleza, y ponle porcentajes

Normalizar dice *cuanto* sobra. Este paso dice *de donde vino todo*. Toma el aumento
de la ganancia bruta (o de la utilidad) y **repartelo en porcentajes entre sus
fuentes, clasificando cada una como recurrente o no**. Despues repite sobre la
utilidad final.

Ejemplo ilustrativo (cifras inventadas) de un grupo con AFP y aseguradora:

| Fuente del crecimiento de la ganancia bruta | Peso | ¿Recurrente? |
|---|---|---|
| Aseguradora (primas de rentas vitalicias) | 50% | No: la poliza se vende una vez |
| Rentabilidad del encaje | 45% | No: depende de las bolsas |
| **Comisiones de AFP (el negocio de verdad)** | **5%** | **Si** |

Con esa tabla, un P/U que parecia de ganga pasa a ser una advertencia.

**La pregunta que ordena el ejercicio:** si el proximo año lo no recurrente vale
cero, ¿que queda? Calcula el multiplo sobre ese numero y publicalo junto al titular.

**Corolario:** cuando en la mezcla entra un negocio de otra naturaleza, **el
apalancamiento operativo consolidado puede ser un espejismo**. Los gastos pueden
crecer menos que la ganancia bruta del grupo mientras, aislando el nucleo, crecen
mucho mas que sus ingresos. Antes de celebrar apalancamiento operativo, compara el
mismo negocio consigo mismo.

## 2. Comparar peras con peras

- **Contra el mismo trimestre del año anterior**, por estacionalidad (el retail gana
  en el Q4).
- **Tambien contra el trimestre inmediatamente anterior**, que muchas veces es el
  comparable mas honesto.
- **Cuidado con la base comparable mala.** Crecer 30% contra uno de los peores
  trimestres de la historia no es crecer. Mira donde queda el numero absoluto en el
  rango de cinco años.
- **Fusiones y adquisiciones rompen la comparabilidad.** Se compara contra la
  **suma** de ambas empresas el año anterior (proforma), no contra una sola.
- **Ubica el numero en su historia.** "¿Es mucho, es poco?" se responde poniendo la
  utilidad por accion del trimestre en la serie de cinco años.
- **Anualiza para ver la tendencia.**
- **No crucifiques por un trimestre.** Un gasto que se dispara puede ser inversion
  (personal de ventas para captar clientes). Correlacionalo con otras lineas.

## 3. Que linea mirar y que significa

**Ganancia bruta vs gastos de administracion.** El diagnostico que mas se repite: si
los gastos crecen mas rapido que la ganancia bruta, el margen se comprime y llega
comprimido a la ultima linea.

**Apalancamiento operativo, el mismo mecanismo al reves.** Ventas que crecen con
costos contenidos se amplifican hacia abajo en el estado de resultados.

**Costos financieros.** Cuando crecen fuerte hay dos causas: la empresa se endeudo
para algo (una compra, un proyecto), o el banco le sube la tasa porque ve que el
negocio no da. Distinguirlas cambia la tesis.

**Impuestos.** La tasa usual en Chile es 27%. Si el periodo cargo mucho menos, anda a
la nota de impuestos: suelen ser diferidos o ajustes que no se repiten. Un año con
"ayudas" tributarias hace ver mejor el comparable y peor el año siguiente.

Antes de atribuirlo a diferidos, **revisa si hay ingresos exentos en alguna filial
extranjera** (ej.: la rentabilidad del encaje en Colombia no es imponible). Cuando
el efecto exento es el mismo que inflo la ganancia bruta, la utilidad recibe el
golpe dos veces — y lo recibira dos veces al reves. Muestra la utilidad normalizada
a la tasa habitual.

**El truco a prueba de maquillaje: mira la ganancia ANTES de impuestos.** Si ahi ya
hay perdida, da lo mismo lo que venga despues.

**Separa el driver externo antes de juzgar a la gerencia.** Si el principal insumo
se duplico y la empresa igual no perdio plata, eso es buena gestion. Calcula los
costos sin ese insumo contra los ingresos. **Primero el precio del commodity,
despues la gestion.**

**Flujo de caja vs utilidad, y el desfase entre ambos.** La utilidad se anota al
facturar; la plata llega despues (una venta de terrenos anotada en un trimestre
aparece en el flujo del siguiente). Cuando divergen, capital de trabajo y partidas
no operacionales.

**Capex contra flujo operativo.** ¿El flujo de caja libre alcanza para el plan de
inversiones, las adquisiciones y las recompras? Si no, se financia con deuda.

**El flujo de caja libre "normal" no basta: usa el ajustado.**

- **FCF ajustado** = FCF − pagos de arriendo − pagos de intereses. Lo que de verdad
  queda para el accionista.
- **FCF tras expansion** = ademas descuenta adquisiciones y compras de activos de
  largo plazo (bosques, malls, flota) que no aparecen en el capex clasico.

En empresas intensivas en capital, el FCF sin ajustar miente por omision: puede ser
positivo en las fuentes automaticas y negativo por años despues de ajustar.

**El ajuste depende de la norma contable.** En IFRS (Chile) los intereses pueden ir en
financiamiento y los arriendos (NIIF 16) van en financiamiento: ahi se restan. En
**US GAAP** los intereses pagados y los arriendos operativos ya estan dentro del flujo
operacional (lo dice la nota de arriendos): restarlos otra vez es doble conteo. Solo
se restan los pagos de capital de arriendos financieros. Mira la nota antes de restar.

**Dilucion: revisa las acciones en circulacion, no solo la caja.** Una caja que sube
por un aumento de capital no es un balance que mejora.

**Perfil de vencimientos de la deuda, no solo su monto.** Si viene un vencimiento
grande, compara la tasa vieja con la que va a conseguir.

**Arriendos.** En retail multitienda se comen el flujo. Es el reverso del negocio de
los malls: lo que unos cobran, otros lo pagan.

**Deterioro de deudores comerciales** (el equivalente retail de las perdidas
crediticias). Mide la cartera y es termometro de la economia.

## 4. Empresas que pierden plata

- Valoriza por **bolsa/libro**, no por utilidad.
- Lee el **analisis razonado** y decide si le crees al plan de la gerencia.
- Calcula el **runway**: perdida anual contra patrimonio = años de vida si no da
  vuelta el negocio. Calculo de servilleta, pero informativo.
- **Patrimonio negativo** es una señal terminal, no un mal trimestre.
- Postura esceptica: esperar a que los numeros aparezcan antes de creerle al relato.

## 5. Nunca confiar en los multiplos que entregan las plataformas

Hay casos documentados de P/U mal calculados en la Bolsa de Santiago, en TIKR y en
yfinance (utilidad de un periodo viejo, conteo de acciones pre-canje, cruce de
monedas). **Calcula el multiplo a mano siempre**, con la utilidad de los ultimos doce
meses y el numero de acciones. Las plataformas orientan, no son verdad. Y cuando te
equivoques, corrigelo explicitamente.

Ver `references/valorizacion.md` para el como.

## 6. Que los hace comprar

La combinacion buscada: **empresas que estan ganando mucha plata y que todavia estan
baratas**. Los dos filtros a la vez.

El concepto operativo es **margen de subida**: tiene que quedar recorrido entre el
precio y lo que vale. Una accion que ya recupero su precio deja de ser oportunidad
aunque el negocio siga siendo bueno.

**No sobrepagar, esperar los momentos adecuados, porque la bolsa siempre da
oportunidades.** "Buena empresa, mal precio" es una respuesta legitima y frecuente.

## 6b. Escepticismo ante lo que la empresa dice de si misma

El analisis razonado hay que leerlo, pero no creerle sin contrastar. Si la gerencia
atribuye un alza de costos a un factor externo (fletes, geopolitica) y **ningun par
del mercado muestra ese efecto**, dilo: "la empresa lo atribuye a X, pero sus
competidores no muestran ese efecto". Ese contraste con los pares convierte una
excusa en un dato.

## 7. Postura frente al lector

Los analistas repiten que leer un estado financiero **no es una recomendacion**, que
la decision exige un estudio mas amplio y que cada inversionista tiene un perfil
distinto. Enseñan a leer. Un informe que entrega el veredicto sin mostrar como se
llego a el falla justo en lo que ellos consideran el punto.

## 8. Amarra la serie antes de creerle a una cifra suelta

Regla nacida de un error caro: un informe salio con la utilidad subestimada un
tercio porque tomo de prensa un "$X en el primer semestre" y lo asigno al **año
equivocado**.

**El sintoma:** dos fuentes dan el **mismo numero para años distintos**. Una tiene el
año mal. No elijas la que calza con lo que ya escribiste.

**La resolucion, dos minutos:** los trimestres de un año tienen que sumar el año
reportado. Ejemplo ilustrativo (cifras inventadas):

```
1T 50 + 2T 60 + 3T 80 + 4T 10 = 200 = utilidad anual reportada  ✓
→ el "110 en el primer semestre" (50+60) es de ese año, no del siguiente
```

Valida tambien hacia adelante: semestre − primer trimestre = segundo trimestre, y
su variacion interanual tiene que calzar con la que reporta la empresa. Cuando la
serie cierra por dos lados, el dato es bueno.

**Hazlo siempre que:** un numero venga de prensa, la empresa este en fusion, o la
variacion interanual te sorprenda.

**Corolario:** en empresas fusionadas la prensa se enreda con las bases comparables
(utilidad del año anterior presentada como del actual, balances de marzo del año
equivocado, holding mezclado con filial). **En una empresa en fusion, la prensa no
sirve ni como cifra de respaldo.** Ve al razonado o arma la serie tu mismo.
