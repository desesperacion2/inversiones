# Valorizacion

Como poner precio a lo que muestran los estados financieros.

> **Metodo, no datos.** Los numeros de este archivo son ilustrativos. Los multiplos
> de una empresa real se calculan en cada analisis con precio y balance de ese dia.

## 1. Calcular el multiplo a mano

Las plataformas se equivocan (`knowledge/playbook.md`, seccion 5). El calculo propio
toma treinta segundos y es la diferencia entre un informe y una cita.

**P/U con utilidad de los ultimos doce meses (lo correcto por defecto):**

```
UPA UDM = suma de la utilidad atribuible de los ultimos 4 trimestres / acciones en circulacion
P/U     = precio verificado / UPA UDM
```

**Anualizacion rapida de un trimestre**, para ver a que ritmo va el año:

```
utilidad del trimestre x 4 / acciones = UPA proyectada
precio / UPA proyectada = P/U proyectado
```

Con datos acumulados de dos meses, multiplica por 6. Di siempre que es una
proyeccion lineal: sirve para dimensionar, no para afirmar.

**Cuidado con el denominador.** En empresas con varias series, la capitalizacion
cubre todas las series y las acciones en circulacion solo una (`references/chile.md`).
Tras un split o canje, las fuentes quedan congeladas en momentos distintos: resuelve
el conteo con los hechos esenciales. Y la UPA del propio emisor divide por el
promedio ponderado del periodo, no por las acciones al cierre.

## 2. Contra que comparar el multiplo

1. **Contra su propia historia.** Un P/U de 9 no dice nada suelto; dice mucho contra
   el rango de esa empresa en cinco o diez años: parte baja, media o alta.
2. **Contra sus pares del mismo sector**, con los multiplos de los pares calculados
   hoy, no recordados.
3. **Contra el mercado**, solo como contexto.

**Periodos que no sirven de referencia.** Los multiplos de 2019-2023 en Chile estan
contaminados por el estallido y la pandemia. Cuando la serie los incluya, dilo y usa
la decada anterior o los ultimos dos años. Igual con una ciclica en peak o fondo, y
con la historia previa a una fusion grande (el perimetro era otro).

## 3. Bolsa/libro y su calibracion

El P/VL solo tiene sentido junto al **ROE**: cuanto mas rentable es el patrimonio,
mas se justifica pagar sobre libro.

Regla practica para bancos: la teoria dice 2x libro, pero depende del ROE. ROE de
15-20% justifica ~2x; un ROE menor, 1x-1,5x. Un banco con buen ROE bajo 1x libro
merece la pregunta de por que.

Un P/VL alto no es automaticamente caro: una utility con retorno sobre capital
invertido excepcional, o un retailer con intangibles reales (marcas, terrenos
propios, plusvalia) pueden merecerlo. La pregunta correcta no es "¿cotiza sobre
libro?" sino "¿el retorno justifica el premio?".

**Ojo con el libro inflado** por intangibles o revalorizaciones: hace que el P/VL no
sea comparable directo con el de un par.

## 4. Flujos de caja descontados

Metodo preferido de Jistuven. Su advertencia vale mas que el modelo: **un modelo es
tan bueno como sus supuestos**, por eso se declaran.

**Los cuatro bloques de supuestos:**

*Mercado*
- Tasa libre de riesgo: bono del Tesoro de EEUU a 10 años (valor del dia).
- Premio por riesgo de mercado (referencia usada: ~5,4%).
- Riesgo pais adicional para Chile (referencia usada: ~2,5%).

*Capital*
- Beta: covarianza del activo contra el mercado / varianza del mercado.
- Costo del capital via CAPM.
- Valor del capital = precio x acciones.

*Deuda*
- Costo de la deuda antes de impuestos = gasto financiero / deuda total.
- Tasa efectiva de impuestos = gasto en impuestos / resultado antes de impuestos.
- Costo de la deuda despues de impuestos. Valor de la deuda.

*Empresa*
- Valor de empresa = capital + deuda; peso de la deuda.
- **WACC**: la tasa de descuento, lo mas sensible del modelo.
- FCF del ultimo periodo como punto de partida.
- Crecimiento a perpetuidad para el valor terminal (referencia: 2,5%).

**Del valor de empresa al precio por accion:**

```
valor presente de los flujos proyectados + valor terminal = valor total
valor total - deuda = valor del patrimonio
valor del patrimonio / acciones = valor intrinseco por accion
(valor intrinseco / precio actual) - 1 = upside
```

**Proyectar con criterio de ciclo, no con optimismo.** Para una empresa de commodity
con el precio en maximos, se proyectan caidas sucesivas antes de la perpetuidad
(del estilo −30%, −30%, −20%, −20%, −10%). Proyectar crecimiento perpetuo desde el
peak es el error clasico.

**El WACC y las tasas.** Tasas arriba, WACC arriba, valoraciones abajo; y al reves.
En tasas muy bajas lo mas probable es que los activos esten caros. Menciona la
sensibilidad.

### Como correrlo

`scripts/dcf.py` hace la aritmetica e **imprime todos los supuestos junto al
resultado**, con sensibilidad al WACC y al crecimiento perpetuo, y avisa cuando mas
de tres cuartos del valor vienen de la perpetuidad.

```bash
python scripts/dcf.py --fcf <FCF> --deuda <deuda> --caja <caja> \
  --acciones <n> --precio <precio> --tc <tipo de cambio o 1> --unidad 1e6 \
  --crecimientos <g1,g2,...> --perpetuidad 2.5 \
  --beta <beta> --libre-riesgo <tasa> --premio 5.4 --riesgo-pais 2.5 \
  --costo-deuda <kd> --impuestos 27 --peso-deuda <%>
```

- Todos los montos en la **misma moneda y unidad**; `--unidad 1e6` = millones.
  `--tc` convierte de la moneda contable a la de cotizacion.
- El script avisa si el valor por accion queda absurdamente lejos del precio (casi
  siempre error de unidad o tipo de cambio).
- Verificado contra la forma cerrada: una perpetuidad de 100 al 10% da 1.000.

**Incluye el DCF** cuando el FCF sea positivo y razonablemente predecible. Si es
negativo o erratico, dilo, usa multiplos y valor libro, y explica por que.

## 4b. Multiplos sobre caja, no solo sobre utilidad

- **P/FCF** = capitalizacion / flujo de caja libre.
- **P/FCF ajustado** = sobre el FCF menos arriendos e intereses. La subida respecto
  del anterior es lo que se llevan acreedores y arrendadores antes que el accionista.
- **FFO** en centros comerciales y rentas inmobiliarias (`references/sectores.md`).

Cuando el P/U se vea barato y el P/FCF ajustado caro, la utilidad tiene adentro algo
que no es caja.

## 4c. Ciclicas: valorizar sobre utilidad normalizada

Un P/U muy alto en el fondo del ciclo no dice que este cara: el denominador colapso.

1. Toma la **utilidad promedio de los ultimos 5 años** (o el margen promedio sobre los
   ingresos actuales).
2. Calcula el P/U sobre esa utilidad al precio de hoy.
3. Di que es un escenario y cuales son los supuestos.

Al reves en un peak: con utilidad normalizada el "barato" desaparece.

Variante: si una linea pierde plata de forma recurrente, **supon que queda en cero**
y recalcula. Si la valorizacion se vuelve razonable, el problema es acotado; si no,
es estructural.

## 4d. Precio objetivo y zonas de compra y venta

Obligatorio en todo informe, y va en el bloque del resumen de la primera pagina. El
metodo completo esta en el Paso 5 de `SKILL.md`; aqui quedan las reglas de calibracion.

**La formula es trivial; lo que se defiende es el multiplo objetivo.**

```
precio objetivo (12m) = multiplo objetivo x metrica por accion normalizada
potencial = precio objetivo / precio verificado - 1
```

**Errores que invalidan un precio objetivo:**

- Usar la utilidad del peak de una ciclica. Multiplo de mitad de ciclo sobre utilidad
  de peak da un objetivo que nunca se alcanza porque las dos puntas estan infladas.
- Tomar la banda alta del rango historico sin preguntarse en que regimen de tasas se
  formo. Una utility que pagaba 17x con la tasa larga en 2% no vale 17x con la tasa
  larga en 6%. Ajusta y dilo.
- Promediar en silencio el objetivo por multiplo y el valor por DCF. Se publican los
  dos y se explica la diferencia.
- Un objetivo que casualmente siempre queda sobre el precio actual. Si el analisis
  dice que la accion esta cara, **el objetivo va abajo del precio**: esa es la senal
  util, no un defecto del ejercicio.

**Las zonas se construyen cruzando dos cosas distintas**, y el cruce es el punto: el
nivel tecnico dice donde el precio ha reaccionado antes, el multiplo dice donde la
valorizacion deja de tener sentido. Cuando ambos apuntan al mismo precio, la zona es
fuerte y conviene decirlo. Cuando se contradicen, manda el multiplo y se declara la
contradiccion.

En **ILIQUIDAS** el tecnico no aporta: las zonas salen solo del multiplo y la fila lo
dice. En **DATOS_SOSPECHOSOS**, lo mismo hasta que el precio se verifique afuera.

## 5. Metricas de calidad y solvencia

- **ROIC**: sobre 20% en servicios basicos es excepcional (y en Chile, iman
  regulatorio).
- **ROE**: la metrica para comparar instituciones financieras.
- **Deuda neta / EBITDA**: bajo 1x es blindaje; sobre 3x en un negocio ciclico ya es
  variable a seguir. **Recalculalo con el ultimo balance interino y el EBITDA
  reportado UDM**, no con la columna anual de `datos.py` (queda vieja apenas sale un
  semestre) ni con el EBITDA de yfinance (suele no coincidir con el de la empresa).
  Di cual EBITDA usaste y de que fecha. En holdings, revisa que filiales van por
  metodo de participacion: aportan a la utilidad pero no al EBITDA.
- **Razon corriente** bajo 1 sostenida: ajuste estructural de capital de trabajo.
- **Utilidad liquida distribuible**: base real del dividendo (excluye ajustes de
  hiperinflacion y revalorizaciones).

## 6. Dividendos: sostenibilidad, no yield

Un yield alto con FCF insuficiente es una promesa a plazo. La pregunta es si el flujo
operativo, despues del capex comprometido, alcanza para seguir pagando.

**Payout sobre 100% = el yield actual no es proyectable.** Y **un yield financiado con
una venta de activos no se repite el año siguiente.**

En Chile el minimo legal es 30% de la utilidad liquida, asi que un payout de 30% no
es politica, es la ley — y obliga a repartir aunque el negocio se deteriore, mientras
la utilidad liquida sea positiva. Lo interesante es **que hace la empresa con el 70%
restante**: algunas lo capitalizan emitiendo acciones liberadas de pago, que llegan
gratis al accionista y pueden valer mas que el dividendo en efectivo. Eso esta en el
acta de la junta, no en las plataformas.

El payout de las plataformas se rompe tan seguido como el P/U: recalculalo.

## 7. Holdings

**Los holdings chilenos cotizan sistematicamente bajo su valor libro.** Decir
"cotiza a 0,6x libro, esta barata" es no haber entendido el vehiculo. Si quieres ese
contraste, calcula hoy el P/VL de tres o cuatro holdings con precio verificado —
nunca uses una tabla recordada.

Valoriza por **NAV con descuento holding**:

```
NAV = Σ (participación % × valor de cada filial) − deuda neta del holding
descuento = 1 − capitalización bursátil / NAV
```

Metodo completo, por que existe el descuento y cuando se cierra: `references/sectores.md`,
seccion Holdings. En un holding el grafico de segmentos no es opcional.

El resto: utilidad **atribuible a la controladora**; el **analisis razonado** para el
desglose por filial; los flujos consolidados casi no sirven; el P/U con filiales
ciclicas es una montaña rusa; normaliza los extraordinarios antes de proyectar.
