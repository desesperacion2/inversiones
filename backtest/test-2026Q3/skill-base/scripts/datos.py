"""Capa de datos para analista-acciones.

Uso:  python datos.py CIC            (resuelve CIC.SN automaticamente)
      python datos.py SQM-B --anios 3
      python datos.py AAPL           (funciona igual para tickers extranjeros)

Entrega un bloque markdown con precio VERIFICADO, diagnostico de liquidez,
tecnicos, fundamentales y valorizacion. La liquidez se calcula primero porque
determina cuanto vale el resto: en una accion que se transa 2 acciones cada
tres semanas, el precio de pantalla y los indicadores tecnicos son ficcion.
"""
import argparse
import datetime as dt
import io
import sys

import pandas as pd
import yfinance as yf


def utf8_stdout():
    """La consola de Windows no es UTF-8 por defecto y se come los acentos.

    Se llama desde main(), no al importar: envolver stdout en tiempo de import
    cierra el wrapper anterior cuando otro script importa este modulo.
    """
    enc = (getattr(sys.stdout, "encoding", "") or "").lower()
    if not enc.startswith("utf"):
        sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")


# ---------------------------------------------------------------- utilidades

def resolver(ticker: str):
    """Chile primero: sin sufijo probamos .SN antes que el mercado gringo.

    Excepcion: una replica .SN sin transacciones en el ultimo mes (PEP.SN,
    AAPL.SN: acciones extranjeras listadas en Santiago) pierde contra el ticker
    sin sufijo si este si transa. Si el nemo chileno choca con un ticker gringo,
    pasa el sufijo explicito (CAP.SN).
    """
    if "." in ticker:
        return ticker, yf.Ticker(ticker)
    sn = yf.Ticker(f"{ticker}.SN")
    h = sn.history(period="1mo")
    if len(h) and (h["Volume"] > 0).any():
        return f"{ticker}.SN", sn
    us = yf.Ticker(ticker)
    hu = us.history(period="1mo")
    if len(hu) and (hu["Volume"] > 0).any():
        return ticker, us
    return (f"{ticker}.SN", sn) if len(h) else (ticker, us)


def barras_reales(h: pd.DataFrame) -> pd.DataFrame:
    """Filas con transaccion efectiva.

    Dos trampas de yfinance que este filtro ataja: (1) en ilíquidas repite el
    ultimo cierre en dias sin transacciones (volumen 0) — eso es un precio
    fantasma; (2) la fila del dia en curso puede traer volumen con cierre NaN.
    """
    if h.empty:
        return h
    return h[(h["Volume"] > 0) & h["Close"].notna()]


def miles(x) -> str:
    if x is None or (isinstance(x, float) and pd.isna(x)):
        return "n/d"
    return f"{x:,.0f}".replace(",", ".")


def mm(x) -> str:
    """Cifras contables en millones, que es como se leen las FECU."""
    if x is None or (isinstance(x, float) and pd.isna(x)):
        return "n/d"
    return f"{x/1e6:,.0f}".replace(",", ".")


def pct(x) -> str:
    return "n/d" if x is None or pd.isna(x) else f"{x*100:.1f}%"


def fila(df, *nombres):
    """Los nombres de linea de yfinance cambian entre empresas; probamos varios."""
    if df is None or df.empty:
        return None
    for n in nombres:
        if n in df.index:
            s = df.loc[n]
            if isinstance(s, pd.DataFrame):
                s = s.iloc[0]
            return s
    return None


def div(a, b):
    if a is None or b is None:
        return None
    try:
        return None if b == 0 or pd.isna(a) or pd.isna(b) else a / b
    except (TypeError, ValueError):
        return None


# ---------------------------------------------------------------- secciones

def bloque_liquidez(h_full, moneda, hoy=None):
    reales = barras_reales(h_full)
    hoy = hoy or dt.date.today()
    out = ["## LIQUIDEZ Y VALIDEZ DEL PRECIO"]

    if not len(reales):
        out.append("- **SIN TRANSACCIONES en el periodo.** No hay precio utilizable.")
        return "\n".join(out), "SIN_DATOS", None, 0

    ult = reales.index[-1]
    dias_sin = (hoy - ult.date()).days
    cobertura = len(reales) / len(h_full)
    montos = reales["Volume"] * reales["Close"]
    monto_med = montos.median()

    # Distinguir iliquidez real de falla de la fuente. Verificado el 2026-08-07:
    # el feed de Yahoo para .SN congelo SQM-B (de las mas liquidas de Chile) en
    # 65.450 con volumen 0 durante 13 dias habiles, mientras la accion transaba
    # normal a ~63.950. Una accion que historicamente transa casi todos los dias
    # y de golpe no registra nada casi nunca es iliquidez: es el feed caido.
    hist = h_full.iloc[:-20] if len(h_full) > 60 else h_full
    cob_historica = (hist["Volume"] > 0).mean()
    sospecha_fuente = cob_historica >= 0.80 and dias_sin > 3

    if sospecha_fuente:
        clase = "DATOS_SOSPECHOSOS"
    elif dias_sin > 5 or cobertura < 0.40 or monto_med < 1_000_000:
        clase = "ILIQUIDA"
    elif dias_sin > 2 or cobertura < 0.80 or monto_med < 20_000_000:
        clase = "SEMI_LIQUIDA"
    else:
        clase = "LIQUIDA"

    ultimo_cierre_pantalla = h_full["Close"].iloc[-1]
    out += [
        f"- **Clasificacion: {clase}**",
        f"- Ultima transaccion REAL: {ult.date()} — cierre {reales['Close'].iloc[-1]:,.2f} {moneda}, "
        f"volumen {miles(reales['Volume'].iloc[-1])} acciones (hace {dias_sin} dias)",
        f"- Ultima fila que entrega la fuente: {h_full.index[-1].date()} "
        f"(cierre {ultimo_cierre_pantalla:,.2f}, volumen {miles(h_full['Volume'].iloc[-1])})"
        + ("  <- PRECIO FANTASMA: repite el cierre anterior sin transacciones" if h_full["Volume"].iloc[-1] == 0 else ""),
        f"- Dias con transacciones: {len(reales)}/{len(h_full)} ({cobertura*100:.0f}%)",
        f"- Monto transado mediano (dias con movimiento): {miles(monto_med)} {moneda}",
        f"- Monto transado mediano en las ultimas 30 transacciones: {miles(montos.tail(30).median())} {moneda}",
        f"- Cobertura historica (excluyendo las ultimas 20 ruedas): {cob_historica*100:.0f}% de los dias",
    ]
    # El chequeo de dias_sin se desarma con UNA barra real al final: el
    # 2026-09-24 SQM-B.SN repetia 65.450 con volumen 0 desde el 17-jul, entro una
    # sola transaccion real ese dia y salio LIQUIDA "sin brechas", con SMA50 y
    # SMA200 calculadas sobre barras de mayo. Contar barras reales recientes
    # contra dias habiles lo detecta.
    desde = hoy - dt.timedelta(days=60)
    filas = int((reales.index.date >= desde).sum())
    esperadas = len(pd.bdate_range(desde, hoy))
    if cob_historica >= 0.80 and filas < 0.6 * esperadas:
        out.append(
            f"- **SERIE CON HUECOS:** solo {filas} barras con transacciones en los ultimos 60 dias contra "
            f"~{esperadas} dias habiles (el resto es precio repetido con volumen 0 o filas ausentes): SMA, RSI, MACD y retornos de abajo "
            "salen distorsionados aunque el ultimo precio este bien. Si hay ADR, haz el tecnico "
            "sobre el ADR convertido al dolar del dia."
        )
    if clase == "DATOS_SOSPECHOSOS":
        out.append(
            f"- **FALLA PROBABLE DE LA FUENTE, no iliquidez.** Esta accion transaba el "
            f"{cob_historica*100:.0f}% de los dias y lleva {dias_sin} sin registrar nada. "
            "Lo mas probable es que el feed este caido o congelado. **No uses este precio: "
            "verificalo contra Bolsa de Santiago, El Mercurio Inversiones o TradingView antes "
            "de emitir cualquier veredicto.** Los fundamentales de mas abajo no se ven afectados."
        )
    elif clase == "ILIQUIDA":
        out.append(
            "- **Implicancia:** los indicadores tecnicos de mas abajo son referenciales, no operativos. "
            "El precio de pantalla puede no ser ejecutable y el spread se come buena parte del retorno esperado. "
            "Pondera los fundamentales y verifica el libro de ordenes antes de cualquier movimiento."
        )
    return "\n".join(out), clase, reales, dias_sin


def bloque_tecnico(reales, moneda, clase):
    out = ["## TECNICO"]
    if reales is None or len(reales) < 30:
        out.append("- Insuficientes barras con transacciones reales para calcular indicadores.")
        return "\n".join(out)

    # Calculado sobre barras reales, no sobre la serie rellenada: en ilíquidas
    # los dias sin transaccion aplanan artificialmente cualquier indicador.
    c = reales["Close"]
    p = c.iloc[-1]
    sma50 = c.rolling(50).mean().iloc[-1] if len(c) >= 50 else None
    sma200 = c.rolling(200).mean().iloc[-1] if len(c) >= 200 else None

    d = c.diff()
    avg_g = d.clip(lower=0).ewm(alpha=1/14, adjust=False).mean()
    avg_p = (-d.clip(upper=0)).ewm(alpha=1/14, adjust=False).mean()
    rs = div(avg_g.iloc[-1], avg_p.iloc[-1])
    rsi = 100 - 100 / (1 + rs) if rs else (100.0 if avg_p.iloc[-1] == 0 else None)

    macd = c.ewm(span=12, adjust=False).mean() - c.ewm(span=26, adjust=False).mean()
    señal = macd.ewm(span=9, adjust=False).mean()

    # Ventanas por CALENDARIO, no por numero de barras: en una accion que se
    # transa 100 veces en dos anios, "las ultimas 63 barras" son año y medio.
    def desde(meses):
        corte = c.index[-1] - pd.DateOffset(months=meses)
        v = c[c.index >= corte]
        return v if len(v) > 1 else None

    y1, m3 = desde(12), desde(3)
    max52 = y1.max() if y1 is not None else c.max()
    min52 = y1.min() if y1 is not None else c.min()

    if clase == "ILIQUIDA":
        out.append("> Seccion REFERENCIAL: calculada sobre pocas transacciones reales. No la uses para gatillos de entrada/salida.")
    elif clase == "DATOS_SOSPECHOSOS":
        out.append("> El precio mas reciente de la fuente es sospechoso (ver arriba). Estos indicadores "
                   "llegan hasta la ultima barra confiable; reemplaza el precio actual por el que verifiques aparte.")
    out += [
        f"- Precio de referencia: {p:,.2f} {moneda} (calculado sobre {len(reales)} barras con transaccion real, "
        f"que cubren desde {c.index[0].date()})",
        f"- SMA50: {sma50:,.2f} ({(p/sma50-1)*100:+.1f}%)" if sma50 else "- SMA50: n/d",
        f"- SMA200: {sma200:,.2f} ({(p/sma200-1)*100:+.1f}%)" if sma200 else "- SMA200: n/d",
        f"- RSI(14): {rsi:.1f}" if rsi else "- RSI(14): n/d",
        f"- MACD: {macd.iloc[-1]:.2f} vs señal {señal.iloc[-1]:.2f} ({'alcista' if macd.iloc[-1] > señal.iloc[-1] else 'bajista'})",
        f"- Rango 52 semanas: {min52:,.2f} — {max52:,.2f} | desde maximo {(p/max52-1)*100:+.1f}%, desde minimo {(p/min52-1)*100:+.1f}%",
        f"- Retorno 12m: {(p/y1.iloc[0]-1)*100:+.1f}%" if y1 is not None else "- Retorno 12m: n/d",
        f"- Retorno 3m: {(p/m3.iloc[0]-1)*100:+.1f}% (sobre {len(m3)} transacciones)" if m3 is not None else "- Retorno 3m: n/d (sin transacciones en el trimestre)",
    ]
    return "\n".join(out)


def moneda_contable(t, moneda):
    """Moneda en que reporta la empresa; no siempre es la de cotizacion.

    SQM cotiza en CLP pero reporta en USD. Mezclar ambas es la via mas rapida a
    un multiplo absurdo, asi que la explicitamos en todos los bloques.
    """
    try:
        return t.info.get("financialCurrency") or moneda
    except Exception:
        return moneda


# Sectores cuyos estados financieros no se leen con el esquema general. El
# ejemplo mas caro: un banco sano suele tener flujo operacional negativo porque
# esta creciendo su cartera de creditos, y leerlo como una industrial asusta sin
# motivo.
SECTORES_ESPECIALES = {
    "Financial Services": "bancos, AFP y aseguradoras",
    "Real Estate": "inmobiliarias",
    "Basic Materials": "ciclicas y mineria",
    "Energy": "ciclicas y commodities",
}


def bloque_fundamental(t, moneda, anios):
    mc = moneda_contable(t, moneda)
    out = [f"## FUNDAMENTALES (anuales, cifras en millones de {mc})"]
    try:
        sector = t.info.get("sector")
    except Exception:
        sector = None
    if sector in SECTORES_ESPECIALES:
        out.append(f"> Sector **{sector}** ({SECTORES_ESPECIALES[sector]}): estas cifras no se "
                   f"interpretan con el esquema general. Lee `references/sectores.md` antes de "
                   f"sacar conclusiones — varias lineas faltan o significan otra cosa aqui.")
    if mc != moneda:
        out.append(f"> **La empresa reporta en {mc} pero la accion cotiza en {moneda}.** "
                   f"Cualquier ratio que cruce precio con contabilidad exige convertir primero.")
    try:
        inc, bal, cf = t.income_stmt, t.balance_sheet, t.cashflow
    except Exception as e:
        return f"## FUNDAMENTALES\n- FALLO al obtener estados financieros: {e}"
    if inc is None or inc.empty:
        return "## FUNDAMENTALES\n- Sin estados financieros en la fuente. Ir a la CMF (ver references/chile.md)."

    cols = list(inc.columns)[:anios]
    ing = fila(inc, "Total Revenue", "Operating Revenue")
    op = fila(inc, "Operating Income", "EBIT")
    net = fila(inc, "Net Income", "Net Income Common Stockholders")
    ebitda = fila(inc, "EBITDA", "Normalized EBITDA")
    bruto = fila(inc, "Gross Profit")
    pat = fila(bal, "Stockholders Equity", "Total Equity Gross Minority Interest")
    act = fila(bal, "Total Assets")
    deuda = fila(bal, "Total Debt")
    caja = fila(bal, "Cash And Cash Equivalents", "Cash Cash Equivalents And Short Term Investments")
    ac = fila(bal, "Current Assets")
    pc = fila(bal, "Current Liabilities")
    fco = fila(cf, "Operating Cash Flow", "Cash Flow From Continuing Operating Activities",
               "Total Cash From Operating Activities", "Net Cash Provided By Operating Activities")
    fcl = fila(cf, "Free Cash Flow")

    enc = "| Linea | " + " | ".join(str(c.date()) for c in cols) + " |"
    sep = "|---" * (len(cols) + 1) + "|"
    filas = [enc, sep]

    def agrega(nombre, serie, fmt=mm):
        if serie is None:
            return
        filas.append(f"| {nombre} | " + " | ".join(fmt(serie.get(c)) for c in cols) + " |")

    agrega("Ingresos", ing)
    agrega("Margen bruto", pd.Series({c: div(bruto.get(c), ing.get(c)) for c in cols}) if bruto is not None and ing is not None else None, pct)
    agrega("Resultado operacional", op)
    agrega("Margen operacional", pd.Series({c: div(op.get(c), ing.get(c)) for c in cols}) if op is not None and ing is not None else None, pct)
    agrega("EBITDA", ebitda)
    agrega("Utilidad neta", net)
    agrega("Margen neto", pd.Series({c: div(net.get(c), ing.get(c)) for c in cols}) if net is not None and ing is not None else None, pct)
    agrega("Patrimonio", pat)
    agrega("Activos", act)
    agrega("Deuda financiera", deuda)
    agrega("Caja", caja)
    agrega("Flujo operacional", fco)
    agrega("Flujo caja libre", fcl)
    agrega("ROE", pd.Series({c: div(net.get(c), pat.get(c)) for c in cols}) if net is not None and pat is not None else None, pct)
    agrega("Deuda neta / EBITDA", pd.Series({c: div((deuda.get(c) or 0) - (caja.get(c) or 0), ebitda.get(c)) for c in cols}) if deuda is not None and ebitda is not None else None,
           lambda x: "n/d" if x is None or pd.isna(x) else f"{x:.1f}x")
    agrega("Razon corriente", pd.Series({c: div(ac.get(c), pc.get(c)) for c in cols}) if ac is not None and pc is not None else None,
           lambda x: "n/d" if x is None or pd.isna(x) else f"{x:.2f}")

    out.append("\n".join(filas))

    try:
        qi = t.quarterly_income_stmt
        if qi is not None and not qi.empty:
            qc = list(qi.columns)[:4]
            qing, qnet = fila(qi, "Total Revenue", "Operating Revenue"), fila(qi, "Net Income")
            out.append("\n**Ultimos trimestres** (contrastar con la FECU en la CMF):")
            out.append("| Linea | " + " | ".join(str(c.date()) for c in qc) + " |")
            out.append("|---" * (len(qc) + 1) + "|")
            if qing is not None:
                out.append("| Ingresos | " + " | ".join(mm(qing.get(c)) for c in qc) + " |")
            if qnet is not None:
                out.append("| Utilidad neta | " + " | ".join(mm(qnet.get(c)) for c in qc) + " |")
    except Exception:
        pass
    return "\n".join(out)


def bloque_valorizacion(t, moneda, precio_ref=None):
    out = ["## VALORIZACION Y DIVIDENDOS"]
    try:
        i = t.info
    except Exception as e:
        return f"## VALORIZACION\n- FALLO: {e}"

    mc = i.get("financialCurrency") or moneda

    def g(k):
        v = i.get(k)
        if v in (None, 0):
            return "n/d"
        # Un multiplo de tres digitos casi siempre es un cruce de monedas, no una
        # empresa carisima: precio en CLP contra contabilidad en USD.
        if isinstance(v, (int, float)) and abs(v) > 200:
            return f"{v:,.1f} <- IMPLAUSIBLE, no lo uses"
        return v

    if mc != moneda:
        out.append(
            f"> **OJO: la empresa reporta en {mc} y la accion cotiza en {moneda}.** Los ratios que "
            f"la fuente calcula cruzando precio con contabilidad (P/VL, EV/EBITDA, EV/Ventas) mezclan "
            f"ambas monedas y salen inservibles. Recalculalos tu con el tipo de cambio del dia usando "
            f"la capitalizacion de abajo y el patrimonio/EBITDA de la tabla de fundamentales, y di en "
            f"el informe que los recalculaste."
        )

    out += [
        f"- Nombre: {i.get('longName', 'n/d')} | Sector: {i.get('sector', 'n/d')} | Moneda: {i.get('currency', moneda)}",
        f"- Capitalizacion bursatil segun la fuente: {miles(i.get('marketCap'))} {moneda}",
        f"- P/U: {g('trailingPE')} | P/U forward: {g('forwardPE')} | P/VL: {g('priceToBook')}",
        f"- EV/EBITDA: {g('enterpriseToEbitda')} | EV/Ventas: {g('enterpriseToRevenue')}",
        f"- Dividend yield: {g('dividendYield')} | Payout: {g('payoutRatio')}",
        f"- Acciones en circulacion: {miles(i.get('sharesOutstanding'))} | Float declarado: {miles(i.get('floatShares'))}"
        + "  (en small caps chilenas suele venir inflado: contrastalo con la estructura de propiedad real)",
    ]

    # La capitalizacion de la fuente puede venir de un precio distinto al ultimo
    # transado. Verificado con CIC el 2026-08-07: marketCap implicaba 20,00 CLP
    # por accion cuando la ultima transaccion real fue a 29,00. P/U y P/VL
    # heredan ese error y hacen ver barata a una accion que no lo esta.
    acc, cap = i.get("sharesOutstanding"), i.get("marketCap")
    if acc and cap and precio_ref:
        implicito = cap / acc
        razon = implicito / precio_ref
        if abs(razon - 1) > 0.03:
            out.append(
                f"- **INCONSISTENCIA: la capitalizacion de la fuente implica {implicito:,.2f} {moneda} "
                f"por accion, pero la ultima transaccion real fue a {precio_ref:,.2f} "
                f"(razon {razon:.2f}x).** Antes de usar cualquier multiplo, averigua cual de estas dos "
                f"causas es:"
            )
            if abs(razon - round(razon)) < 0.05 and round(razon) >= 2:
                out.append(
                    f"  1. **Multiples series (lo mas probable aqui: la razon es casi exactamente "
                    f"{round(razon)}x).** La capitalizacion cubre todas las series de la empresa "
                    f"mientras las acciones en circulacion cuentan solo esta. En ese caso la "
                    f"capitalizacion esta bien y el P/U tambien; lo que no sirve es dividir una por otra."
                )
            else:
                out.append(
                    "  1. Multiples series: la capitalizacion cubre todas las series y las acciones "
                    "en circulacion solo esta. Se reconoce porque la razon es un multiplo entero limpio."
                )
            out.append(
                f"  2. **Precio viejo:** la fuente calculo la capitalizacion con un precio distinto al "
                f"ultimo transado. En ese caso la capitalizacion correcta es "
                f"{miles(precio_ref * acc)} {moneda}, y **P/U y P/VL heredan el precio equivocado y hay "
                f"que recalcularlos** — es lo que hace ver barata a una accion que no lo esta."
            )
    try:
        d = t.dividends
        if len(d):
            ult = d.tail(5)
            out.append("- Ultimos dividendos: " + ", ".join(f"{x.date()}: {v:,.2f}" for x, v in ult.items()))
    except Exception:
        pass
    return "\n".join(out)


# ---------------------------------------------------------------- main

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("ticker")
    ap.add_argument("--anios", type=int, default=4, help="anios de estados financieros")
    ap.add_argument("--periodo", default="2y", help="ventana de precios (1y, 2y, 5y...)")
    ap.add_argument("--hasta", type=dt.date.fromisoformat, default=None,
                    help="modo backtest AAAA-MM-DD: solo datos disponibles a esa fecha")
    a = ap.parse_args()
    utf8_stdout()

    resuelto, t = resolver(a.ticker)
    print(f"# DATOS: {resuelto}")
    if a.hasta:
        print(f"_MODO BACKTEST: datos cortados al {a.hasta} (precios). Estados, multiplos, noticias y "
              f"dividendos posteriores omitidos._\n")
    else:
        print(f"_Obtenidos {dt.datetime.now():%Y-%m-%d %H:%M} desde Yahoo Finance (yfinance). "
              f"Toda cifra de esta pagina hereda esta fecha._\n")
    if resuelto != a.ticker:
        print(f"> Ticker `{a.ticker}` resuelto como `{resuelto}`.\n")

    if a.hasta:
        # ponytail: --periodo en modo backtest solo entiende "Ny"; otro valor cae a 2 anios
        anios_p = int(a.periodo[:-1]) if a.periodo.endswith("y") and a.periodo[:-1].isdigit() else 2
        h = t.history(start=a.hasta - dt.timedelta(days=365 * anios_p),
                      end=a.hasta + dt.timedelta(days=1), auto_adjust=False)
    else:
        h = t.history(period=a.periodo, auto_adjust=False)
    if h.empty:
        print("**SIN DATOS DE PRECIO.** Verifica el ticker o usa las fuentes alternativas de references/chile.md.")
        return
    moneda = "CLP" if resuelto.endswith(".SN") else "USD"

    liq, clase, reales, dias = bloque_liquidez(h, moneda, a.hasta)
    print(liq, "\n")
    print(bloque_tecnico(reales, moneda, clase), "\n")
    if a.hasta:
        # Yahoo entrega los periodos pasados REEXPRESADOS con informacion posterior (SQM-B 2023:
        # utilidad ya neta de un castigo tributario conocido despues). Filtrar columnas no basta.
        print("## FUNDAMENTALES\n- Modo backtest: omitidos. Yahoo trae los periodos pasados "
              "reexpresados con informacion posterior al corte. Usar los EEFF originales de la CMF.\n")
    else:
        print(bloque_fundamental(t, moneda, a.anios), "\n")
    precio_ref = reales["Close"].iloc[-1] if reales is not None and len(reales) else None
    if a.hasta:
        # t.info trae multiplos, capitalizacion y acciones de HOY: en backtest filtran el futuro.
        print("## VALORIZACION Y DIVIDENDOS\n- Modo backtest: multiplos de la fuente omitidos "
              "(son de hoy). Calcularlos a mano con el EEFF del periodo y el precio de corte.")
        try:
            d = t.dividends
            d = d[d.index.date <= a.hasta].tail(5)
            if len(d):
                print("- Ultimos dividendos: " + ", ".join(f"{x.date()}: {v:,.2f}" for x, v in d.items()))
        except Exception:
            pass
        print("\n## CALIDAD DE DATOS\n- Modo backtest: verificar el precio de corte en stockanalysis history.")
        return
    print(bloque_valorizacion(t, moneda, precio_ref), "\n")

    print("## CALIDAD DE DATOS")
    faltantes = []
    if clase == "DATOS_SOSPECHOSOS":
        faltantes.append("PRECIO NO CONFIABLE: verificar contra otra fuente antes del veredicto")
    elif clase in ("ILIQUIDA", "SIN_DATOS"):
        faltantes.append("precio no ejecutable / tecnico no operativo")
    if "SERIE CON HUECOS" in liq:
        faltantes.append("serie de precios con ruedas faltantes: tecnico distorsionado")
    try:
        if t.income_stmt is None or t.income_stmt.empty:
            faltantes.append("sin estados financieros")
    except Exception:
        faltantes.append("sin estados financieros")
    try:
        if not len(t.news):
            faltantes.append("sin noticias en la fuente (buscar hechos esenciales en CMF y prensa)")
    except Exception:
        pass
    print("- " + ("; ".join(faltantes) if faltantes else "sin brechas evidentes en esta fuente"))
    print("- Contrasta siempre contra una segunda fuente antes de emitir veredicto (ver references/chile.md).")


if __name__ == "__main__":
    main()
