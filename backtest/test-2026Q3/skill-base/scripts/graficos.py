"""Genera los graficos del informe como SVG inline, sin dependencias de navegador.

Uso:
    python graficos.py COPEC                          # imprime el fragmento HTML
    python graficos.py COPEC --insertar informe.html  # lo inyecta en <!--GRAFICOS-->

Un grafico por cada pregunta que el playbook obliga a responder:
  1. Precio contra sus medias, marcando los dias sin transaccion (la iliquidez se
     VE: en CIC el grafico queda lleno de huecos y eso convence mas que un %).
  2. Utilidad anual y margen operacional: la trayectoria y su compresion.
  3. Utilidad trimestral contra su promedio: el "¿es mucho o es poco?".
  4. Caja: flujo operacional contra capex, con el flujo de caja libre encima.
     Responde "¿el flujo alcanza para el plan de inversiones?" — la pregunta de
     Cencosud, y la conviccion de Jistuven de que el FCF manda sobre el EBITDA.
  5. Deuda neta y apalancamiento: cuando la utilidad cae con el margen intacto,
     la explicacion casi siempre esta aqui (caso GASCO 2025).
  6. Dividendo por accion y payout: si el payout se dispara mientras el FCF esta
     en negativo, el dividendo lo esta pagando la deuda. Se lee junto al 4.

Los colores salen de variables CSS con fallback, asi el SVG se adapta al tema
claro/oscuro del informe y tambien funciona suelto.
"""
import argparse
import datetime as dt
import io
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))

import pandas as pd
from datos import resolver, barras_reales, fila, div, utf8_stdout

W, H = 720, 250
MI, MD, MT, MB = 58, 14, 18, 30          # margenes: izq, der, arriba, abajo
TINTA = "var(--chart-ink, #1c1b19)"
SUAVE = "var(--chart-muted, #8b8781)"
LINEA = "var(--chart-line, #e0dcd5)"
C1 = "var(--chart-1, #8a6a3b)"            # serie principal
C2 = "var(--chart-2, #6b8e9f)"            # SMA50 / secundaria
C3 = "var(--chart-3, #a33a2e)"            # SMA200 / negativo
POS = "var(--chart-pos, #3d6b45)"


def esc(t):
    return str(t).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def escala(v, vmin, vmax, a, b):
    """Mapea v del rango de datos al rango de pixeles."""
    if vmax == vmin:
        return (a + b) / 2
    return a + (v - vmin) * (b - a) / (vmax - vmin)


def marco(titulo, nota="", h=H):
    s = [f'<figure class="g"><figcaption><b>{esc(titulo)}</b>'
         + (f' <span>{esc(nota)}</span>' if nota else "") + "</figcaption>",
         f'<svg viewBox="0 0 {W} {h}" preserveAspectRatio="xMidYMid meet" role="img">']
    return s


def cierra(s, leyenda):
    s.append("</svg>")
    if leyenda:
        s.append('<div class="leg">' + "".join(
            f'<span><i style="background:{c}"></i>{esc(t)}</span>' for t, c in leyenda) + "</div>")
    s.append("</figure>")
    return "\n".join(s)


def mil(v):
    return f"{v:,.0f}".replace(",", ".")


def ejes_y(s, vmin, vmax, fmt=mil, h=H):
    """Tres lineas guia horizontales con su etiqueta."""
    for frac in (0, 0.5, 1):
        v = vmin + (vmax - vmin) * frac
        y = escala(v, vmin, vmax, h - MB, MT)
        s.append(f'<line x1="{MI}" y1="{y:.1f}" x2="{W-MD}" y2="{y:.1f}" '
                 f'stroke="{LINEA}" stroke-width="1"/>')
        s.append(f'<text x="{MI-8}" y="{y+3.5:.1f}" text-anchor="end" font-size="10" '
                 f'fill="{SUAVE}">{esc(fmt(v))}</text>')


# ---------------------------------------------------------- renderer generico

def barras_linea(titulo, nota, etiquetas, series, linea=None, leyenda=(),
                 fmt=mil, fmt_linea=lambda v: f"{v:.1f}", h=H, nota_pie=""):
    """Barras agrupadas por categoria, con una linea punteada opcional encima.

    `series` es una lista de (nombre, color, valores) — una barra por serie
    dentro de cada grupo. `linea` es una lista de valores (uno por categoria)
    con su propia escala, para razones y porcentajes que no comparten unidad
    con las barras (margen, payout, deuda/EBITDA).

    Un valor None dentro de una serie deja el hueco: mejor un vacio visible que
    un cero inventado.
    """
    planos = [v for _, _, vals in series for v in vals if v is not None]
    if not planos:
        return ""
    vmin, vmax = min(0, min(planos)) * 1.18, max(0, max(planos)) * 1.18
    if vmin == vmax:
        vmin, vmax = -1, 1
    n = len(etiquetas)
    cero = escala(0, vmin, vmax, h - MB, MT)
    ancho_grupo = (W - MI - MD) / n
    ancho = min(ancho_grupo / (len(series) + 0.7), 44)

    s = marco(titulo, nota, h)
    ejes_y(s, vmin, vmax, fmt, h)
    s.append(f'<line x1="{MI}" y1="{cero:.1f}" x2="{W-MD}" y2="{cero:.1f}" '
             f'stroke="{TINTA}" stroke-width="1.2"/>')

    centros = []
    for k in range(n):
        base = MI + ancho_grupo * (k + 0.5)
        centros.append(base)
        for si, (_, color, vals) in enumerate(series):
            val = vals[k]
            if val is None:
                continue
            cx = base + (si - (len(series) - 1) / 2) * ancho
            y = escala(val, vmin, vmax, h - MB, MT)
            alto = max(abs(y - cero), 1)
            col = color or (POS if val >= 0 else C3)   # color None = pinta segun el signo
            s.append(f'<rect x="{cx-ancho*0.42:.1f}" y="{min(y,cero):.1f}" '
                     f'width="{ancho*0.84:.1f}" height="{alto:.1f}" fill="{col}" rx="1.5"/>')
            s.append(f'<text x="{cx:.1f}" y="{(min(y,cero)-4) if val>=0 else (cero+alto+11):.1f}" '
                     f'text-anchor="middle" font-size="9" fill="{TINTA}">{esc(fmt(val))}</text>')
        s.append(f'<text x="{base:.1f}" y="{h-8}" text-anchor="middle" font-size="10" '
                 f'fill="{SUAVE}">{esc(etiquetas[k])}</text>')

    if linea and len([x for x in linea if x is not None]) > 1:
        vals = [x for x in linea if x is not None]
        lmin, lmax = min(vals + [0]), max(vals)
        pts = [(cx, escala(v, lmin, lmax, h - MB - 8, MT + 10), v)
               for cx, v in zip(centros, linea) if v is not None]
        s.append('<polyline points="' + " ".join(f"{x:.1f},{y:.1f}" for x, y, _ in pts)
                 + f'" fill="none" stroke="{C2}" stroke-width="1.8" stroke-dasharray="4 3"/>')
        for x, y, v in pts:
            s.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="2.6" fill="{C2}"/>')
            s.append(f'<text x="{x:.1f}" y="{y-7:.1f}" text-anchor="middle" font-size="9" '
                     f'fill="{C2}">{esc(fmt_linea(v))}</text>')

    out = cierra(s, list(leyenda))
    if nota_pie:
        out = out.replace("</figure>", f'<p class="pie">{esc(nota_pie)}</p></figure>')
    return out


def por_anio(inc, cols, *nombres):
    """Valores de una fila del estado financiero, en millones, alineados a `cols`."""
    f = fila(inc, *nombres)
    if f is None:
        return None
    return [None if (f.get(c) is None or pd.isna(f.get(c))) else f.get(c) / 1e6 for c in cols]


# ------------------------------------------------------------------ grafico 1

def g_precio(t, moneda):
    h = t.history(period="2y", auto_adjust=False)
    reales = barras_reales(h)
    if len(reales) < 20:
        return ""
    c = reales["Close"]
    sma50 = c.rolling(50).mean()
    sma200 = c.rolling(200).mean()
    cobertura = len(reales) / len(h) if len(h) else 1
    iliquida = cobertura < 0.6

    x0 = c.index[0].value
    span = (c.index[-1].value - x0) or 1
    ys = pd.concat([c, sma50.dropna(), sma200.dropna()])
    vmin, vmax = ys.min() * 0.98, ys.max() * 1.02

    def pts(serie):
        return " ".join(
            f"{escala(i.value, x0, x0+span, MI, W-MD):.1f},{escala(v, vmin, vmax, H-MB, MT):.1f}"
            for i, v in serie.dropna().items())

    s = marco(f"Precio de {esc(t.ticker)} — 2 años",
              "solo barras con transacción real" + (f" · {cobertura*100:.0f}% de las ruedas" if iliquida else ""))
    ejes_y(s, vmin, vmax)
    for serie, color, ancho in ((sma200, C3, 1.3), (sma50, C2, 1.3), (c, C1, 1.8)):
        p = pts(serie)
        if p:
            s.append(f'<polyline points="{p}" fill="none" stroke="{color}" '
                     f'stroke-width="{ancho}" stroke-linejoin="round"/>')
    if iliquida:  # en iliquidas cada transaccion es un evento: se marca
        for i, v in c.items():
            s.append(f'<circle cx="{escala(i.value, x0, x0+span, MI, W-MD):.1f}" '
                     f'cy="{escala(v, vmin, vmax, H-MB, MT):.1f}" r="2" fill="{C1}"/>')
    for i, anc in ((0, "start"), (-1, "end")):
        s.append(f'<text x="{MI if i==0 else W-MD}" y="{H-10}" text-anchor="{anc}" '
                 f'font-size="10" fill="{SUAVE}">{c.index[i].date()}</text>')
    s.append(f'<text x="{(MI+W-MD)/2}" y="{H-10}" text-anchor="middle" font-size="10" '
             f'fill="{SUAVE}">{esc(moneda)}</text>')
    return cierra(s, [("Cierre", C1), ("SMA50", C2), ("SMA200", C3)])


# ------------------------------------------------------------------ grafico 2

def g_anual(t, mc):
    try:
        inc = t.income_stmt
    except Exception:
        return ""
    if inc is None or inc.empty:
        return ""
    cols = list(inc.columns)[:5][::-1]
    net = fila(inc, "Net Income", "Net Income Common Stockholders")
    ing = fila(inc, "Total Revenue", "Operating Revenue")
    op = fila(inc, "Operating Income", "EBIT")
    if net is None:
        return ""
    vals = [(c, net.get(c)) for c in cols]
    vals = [(c, v) for c, v in vals if v is not None and not pd.isna(v)]
    if len(vals) < 2:
        return ""
    margen = [div(op.get(c), ing.get(c)) if op is not None and ing is not None else None
              for c, _ in vals]
    # Los ingresos NO van en este grafico: son de otro orden de magnitud y
    # aplastarian la barra de utilidad hasta hacerla ilegible. El margen
    # operacional, que es lo que interesa de los ingresos, va en la linea.
    return barras_linea(
        "Utilidad neta anual y margen operacional",
        f"barras en millones de {mc} · línea = margen operacional",
        [str(c.year) for c, _ in vals],
        [("Utilidad neta", C1, [v / 1e6 for _, v in vals])],
        linea=margen, fmt_linea=lambda v: f"{v*100:.1f}%",
        leyenda=[("Utilidad neta", C1), ("Margen operacional", C2)],
        nota_pie="Margen operacional plano con la utilidad cayendo significa que el problema no "
                 "está en vender: mira los costos financieros y lo no operacional.")


# ------------------------------------------------------------------ grafico 3

ANOS = [C2, "var(--chart-4, #b08968)", C1]   # del mas viejo al mas nuevo


def g_trimestral(t, mc):
    """Trimestres agrupados por trimestre, no en fila cronologica.

    En un negocio ciclico o estacional la secuencia cronologica engana: un Q1
    siempre se parece mas a otro Q1 que al Q4 anterior. Agrupar Q1 con Q1 pone
    la comparacion interanual —la unica honesta— codo a codo.

    Limitacion de la fuente: yfinance entrega solo 5-6 trimestres, asi que casi
    siempre salen dos anios por trimestre. Para una serie larga hay que ir a los
    reportes historicos de la empresa.
    """
    try:
        qi = t.quarterly_income_stmt
    except Exception:
        return ""
    if qi is None or qi.empty:
        return ""
    net = fila(qi, "Net Income", "Net Income Common Stockholders")
    if net is None:
        return ""
    datos = [(c, v / 1e6) for c, v in ((c, net.get(c)) for c in qi.columns)
             if v is not None and not pd.isna(v)]
    if len(datos) < 3:
        return ""

    grupos = {}                       # trimestre -> {anio: valor}
    for c, v in datos:
        grupos.setdefault((c.month - 1) // 3 + 1, {})[c.year] = v
    anios = sorted({c.year for c, _ in datos})
    qs = sorted(grupos)
    if len(anios) < 2:                # sin comparacion interanual no hay gracia
        return _trimestral_cronologico(datos, mc)

    v = [x for _, x in datos]
    vmin, vmax = min(0, min(v)) * 1.15, max(v) * 1.2
    cero = escala(0, vmin, vmax, H - MB, MT)
    ancho_grupo = (W - MI - MD) / len(qs)
    ancho = min(ancho_grupo / (len(anios) + 0.6), 40)

    s = marco("Utilidad por trimestre, cada uno contra el mismo del año anterior",
              f"millones de {mc} · comparación interanual, no cronológica")
    ejes_y(s, vmin, vmax)
    s.append(f'<line x1="{MI}" y1="{cero:.1f}" x2="{W-MD}" y2="{cero:.1f}" '
             f'stroke="{TINTA}" stroke-width="1.2"/>')

    for gi, q in enumerate(qs):
        base = MI + ancho_grupo * (gi + 0.5)
        presentes = [a for a in anios if a in grupos[q]]
        for ai, anio in enumerate(presentes):
            val = grupos[q][anio]
            cx = base + (ai - (len(presentes) - 1) / 2) * ancho
            y = escala(val, vmin, vmax, H - MB, MT)
            color = C3 if val < 0 else ANOS[min(anios.index(anio), len(ANOS) - 1)]
            s.append(f'<rect x="{cx-ancho*0.42:.1f}" y="{min(y,cero):.1f}" '
                     f'width="{ancho*0.84:.1f}" height="{max(abs(y-cero),1):.1f}" '
                     f'fill="{color}" rx="1.5"/>')
            s.append(f'<text x="{cx:.1f}" y="{(min(y,cero)-4):.1f}" text-anchor="middle" '
                     f'font-size="9" fill="{TINTA}">{val:,.0f}</text>'.replace(",", "."))
        # variacion interanual del trimestre: el numero que se busca
        if len(presentes) >= 2:
            ant, act = grupos[q][presentes[-2]], grupos[q][presentes[-1]]
            if ant:
                var = (act / ant - 1) * 100
                s.append(f'<text x="{base:.1f}" y="{H-20:.1f}" text-anchor="middle" '
                         f'font-size="9.5" font-weight="600" '
                         f'fill="{POS if var>=0 else C3}">{var:+.0f}%</text>')
        s.append(f'<text x="{base:.1f}" y="{H-6}" text-anchor="middle" font-size="10" '
                 f'fill="{SUAVE}">Q{q}</text>')
    return cierra(s, [(str(a), ANOS[min(i, len(ANOS)-1)]) for i, a in enumerate(anios)])


def _trimestral_cronologico(datos, mc):
    """Respaldo cuando solo hay un anio: sin comparacion interanual posible."""
    datos = datos[::-1]
    v = [x for _, x in datos]
    prom = sum(v) / len(v)
    vmin, vmax = min(0, min(v)) * 1.15, max(v) * 1.2
    n = len(datos)
    ancho = (W - MI - MD) / n * 0.55
    cero = escala(0, vmin, vmax, H - MB, MT)
    yprom = escala(prom, vmin, vmax, H - MB, MT)
    s = marco("Utilidad por trimestre contra su promedio",
              f"millones de {mc} · sin año anterior para comparar")
    ejes_y(s, vmin, vmax)
    s.append(f'<line x1="{MI}" y1="{cero:.1f}" x2="{W-MD}" y2="{cero:.1f}" '
             f'stroke="{TINTA}" stroke-width="1.2"/>')
    for k, ((col, _), val) in enumerate(zip(datos, v)):
        cx = MI + (W - MI - MD) * (k + 0.5) / n
        y = escala(val, vmin, vmax, H - MB, MT)
        ultimo = k == n - 1
        s.append(f'<rect x="{cx-ancho/2:.1f}" y="{min(y,cero):.1f}" width="{ancho:.1f}" '
                 f'height="{max(abs(y-cero),1):.1f}" '
                 f'fill="{C3 if val<0 else (POS if ultimo else C1)}" rx="1.5"/>')
        s.append(f'<text x="{cx:.1f}" y="{H-10}" text-anchor="middle" font-size="9" '
                 f'fill="{SUAVE}">{str(col.date())[2:7]}</text>')
    s.append(f'<line x1="{MI}" y1="{yprom:.1f}" x2="{W-MD}" y2="{yprom:.1f}" '
             f'stroke="{C2}" stroke-width="1.4" stroke-dasharray="5 4"/>')
    s.append(f'<text x="{MI+4}" y="{yprom-5:.1f}" text-anchor="start" font-size="10" '
             f'fill="{C2}">promedio {prom:,.0f}</text>'.replace(",", "."))
    return cierra(s, [("Trimestre", C1), ("Último reportado", POS), ("Promedio", C2)])


# ------------------------------------------------------------------ grafico 4

def _cols(df, n=5):
    return list(df.columns)[:n][::-1] if df is not None and not df.empty else []


def g_caja(t, mc):
    """¿El flujo operacional alcanza para el capex? La pregunta de Cencosud.

    Tres barras por anio —operacional, capex, flujo de caja libre— para que el
    lector vea la resta hecha. Cuando el FCF esta en rojo dos anios seguidos,
    todo lo que se reparta arriba de eso sale de deuda, y eso se lee de un
    vistazo sin tener que buscar la cifra en una tabla.
    """
    try:
        cf = t.cashflow
    except Exception:
        return ""
    cols = _cols(cf)
    if len(cols) < 2:
        return ""
    ope = por_anio(cf, cols, "Operating Cash Flow", "Total Cash From Operating Activities",
                   "Cash Flowsfromusedin Operating Activities Direct")
    cap = por_anio(cf, cols, "Capital Expenditure", "Capital Expenditures")
    fcf = por_anio(cf, cols, "Free Cash Flow")
    if ope is None and fcf is None:
        return ""
    # FCF = operacional + capex (el capex viene negativo). Con dos de los tres se
    # despeja el que falte, y en varias chilenas la fila de operacional no existe.
    if fcf is None and ope and cap:
        fcf = [None if (o is None or c is None) else o + c for o, c in zip(ope, cap)]
    if ope is None and fcf and cap:
        ope = [None if (f is None or c is None) else f - c for f, c in zip(fcf, cap)]
    series = [s for s in (("Flujo operacional", C2, ope),
                          ("Capex", "var(--chart-4, #b08968)", cap),
                          ("Flujo de caja libre", None, fcf)) if s[2]]
    negativos = sum(1 for v in (fcf or []) if v is not None and v < 0)
    pie = ("El flujo de caja libre fue negativo en %d de los %d años mostrados: en esos años "
           "los dividendos y el capex se financiaron con deuda o con caja, no con la operación."
           % (negativos, len(cols))) if negativos else ""
    return barras_linea(
        "Flujo de caja: cuánto genera la operación y cuánto se lleva el capex",
        f"millones de {mc} · el capex viene en negativo, como en el estado de flujos",
        [str(c.year) for c in cols], series,
        leyenda=[("Flujo operacional", C2), ("Capex", "var(--chart-4, #b08968)"),
                 ("Flujo de caja libre (verde/rojo según signo)", C1)],
        h=270, nota_pie=pie)


# ------------------------------------------------------------------ grafico 5

def g_deuda(t, mc):
    """Deuda neta en barras y deuda neta/EBITDA en linea.

    Cuando el margen operacional esta intacto y aun asi la utilidad cae, la
    explicacion suele estar aqui. El ratio va en linea aparte porque no comparte
    unidad con los millones de las barras.
    """
    try:
        bs, inc = t.balance_sheet, t.income_stmt
    except Exception:
        return ""
    cols = _cols(bs)
    if len(cols) < 2:
        return ""
    deuda = por_anio(bs, cols, "Total Debt", "Long Term Debt")
    caja = por_anio(bs, cols, "Cash And Cash Equivalents",
                    "Cash Cash Equivalents And Short Term Investments", "Cash")
    if deuda is None:
        return ""
    neta = [None if d is None else d - (caja[k] or 0 if caja else 0)
            for k, d in enumerate(deuda)]
    ebitda = por_anio(inc, cols, "EBITDA", "Normalized EBITDA") if inc is not None else None
    ratio = ([None if (n is None or not e) else n / e for n, e in zip(neta, ebitda)]
             if ebitda else None)
    return barras_linea(
        "Deuda neta y apalancamiento",
        f"barras en millones de {mc} · línea = deuda neta / EBITDA",
        [str(c.year) for c in cols],
        [("Deuda financiera", "var(--chart-4, #b08968)", deuda),
         ("Caja", C2, caja), ("Deuda neta", C1, neta)],
        linea=ratio, fmt_linea=lambda v: f"{v:.1f}x",
        leyenda=[("Deuda financiera", "var(--chart-4, #b08968)"), ("Caja", C2),
                 ("Deuda neta", C1), ("Deuda neta / EBITDA", C2)],
        h=270,
        nota_pie="Si el EBITDA que reporta la fuente es menor que el resultado operacional, "
                 "el ratio de esta línea está mal: verifícalo contra el análisis razonado.")


# ------------------------------------------------------------------ grafico 6

def g_dividendos(t, moneda, mc):
    """Dividendo por accion por anio, con el payout encima.

    Se lee junto al grafico de caja: payout subiendo con flujo de caja libre en
    negativo es un dividendo financiado con deuda, no con el negocio.
    """
    try:
        divs = t.dividends
    except Exception:
        return ""
    if divs is None or len(divs) == 0:
        return ""
    por = {}
    for i, v in divs.items():
        por[i.year] = por.get(i.year, 0) + float(v)
    anios = sorted(por)[-6:]
    if len(anios) < 2:
        return ""
    hoy = dt.date.today()
    payout = None
    try:
        inc = t.income_stmt
        acciones = t.info.get("sharesOutstanding")
        if acciones and inc is not None and not inc.empty:
            neta = fila(inc, "Net Income", "Net Income Common Stockholders")
            if neta is not None:
                upa = {c.year: neta.get(c) / acciones for c in inc.columns
                       if neta.get(c) is not None and not pd.isna(neta.get(c))}
                payout = [por[a] / upa[a] * 100 if upa.get(a) else None for a in anios]
    except Exception:
        payout = None
    parcial = anios[-1] == hoy.year
    return barras_linea(
        "Dividendo por acción y payout",
        f"barras en {moneda} por acción · línea = % de la utilidad repartido",
        [f"{a}*" if (parcial and a == anios[-1]) else str(a) for a in anios],
        [("Dividendo por acción", C1, [por[a] for a in anios])],
        linea=payout, fmt=lambda v: f"{v:,.1f}".replace(",", "."),
        fmt_linea=lambda v: f"{v:.0f}%",
        leyenda=[("Dividendo por acción", C1), ("Payout sobre utilidad del año", C2)],
        nota_pie=("El año marcado con * va incompleto: solo incluye los pagos hasta hoy. "
                  if parcial else "")
                 + "El payout se calcula sobre la utilidad contable; un payout alto con flujo "
                   "de caja libre negativo significa que el dividendo lo está pagando la deuda.")


# ------------------------------------------------------------------ segmentos

def g_segmentos(spec, titulo, unidad):
    """Barras horizontales: que segmento gana y cual pierde, de un vistazo.

    Los datos por segmento no estan en ninguna API: salen del analisis razonado
    o del earnings call, asi que se pasan a mano:
        --segmentos "Energía=571;Forestal=261;Mina Justa=224;Otros=-12"
    """
    items = []
    for parte in spec.split(";"):
        if "=" not in parte:
            continue
        nom, val = parte.rsplit("=", 1)
        try:
            items.append((nom.strip(), float(val.replace(",", ".").strip())))
        except ValueError:
            continue
    if not items:
        return ""
    items.sort(key=lambda x: x[1], reverse=True)

    alto = 42 + len(items) * 34
    largo = max(len(n) for n, _ in items)
    # Los nombres de segmento son largos ("Mina Justa (40%, no consolida)"):
    # se les reserva ancho real y se achica la letra antes que dejarlos salirse.
    fuente = 11.5 if largo <= 26 else (10 if largo <= 36 else 9)
    ancho_etq = min(240, 12 + largo * fuente * 0.55)
    x0, x1 = ancho_etq, 720 - 60
    vmin = min(0, min(v for _, v in items)) * 1.1
    vmax = max(0, max(v for _, v in items)) * 1.1
    cero = escala(0, vmin, vmax, x0, x1)

    s = [f'<figure class="g"><figcaption><b>{esc(titulo)}</b> '
         f'<span>{esc(unidad)}</span></figcaption>',
         f'<svg viewBox="0 0 720 {alto}" preserveAspectRatio="xMidYMid meet" role="img">']
    for k, (nom, val) in enumerate(items):
        cy = 24 + k * 34
        x = escala(val, vmin, vmax, x0, x1)
        s.append(f'<text x="{ancho_etq-10:.0f}" y="{cy+15:.0f}" text-anchor="end" '
                 f'font-size="{fuente}" fill="{TINTA}">{esc(nom)}</text>')
        s.append(f'<rect x="{min(x,cero):.1f}" y="{cy:.0f}" width="{max(abs(x-cero),1.5):.1f}" '
                 f'height="22" fill="{C1 if val>=0 else C3}" rx="2"/>')
        s.append(f'<text x="{(x+6) if val>=0 else (x-6):.1f}" y="{cy+15:.0f}" '
                 f'text-anchor="{"start" if val>=0 else "end"}" font-size="11" '
                 f'font-weight="600" fill="{TINTA if val>=0 else C3}">'
                 f'{val:,.0f}</text>'.replace(",", "."))
    s.append(f'<line x1="{cero:.1f}" y1="14" x2="{cero:.1f}" y2="{alto-14}" '
             f'stroke="{TINTA}" stroke-width="1.2"/>')
    s.append("</svg></figure>")
    return "\n".join(s)


# ------------------------------------------------------------------ estilos

CSS = """<style>
.g{margin:1.6em 0;padding:0}
.g figcaption{font:600 .82rem/1.4 ui-sans-serif,system-ui,sans-serif;margin-bottom:.5em;
  color:var(--chart-ink,#1c1b19)}
.g figcaption span{font-weight:400;color:var(--chart-muted,#8b8781)}
.g svg{width:100%;height:auto;display:block;overflow:visible}
.g .leg{display:flex;gap:16px;flex-wrap:wrap;margin-top:.5em;
  font:400 .76rem/1 ui-sans-serif,system-ui,sans-serif;color:var(--chart-muted,#8b8781)}
.g .leg span{display:flex;align-items:center;gap:5px}
.g .leg i{width:11px;height:3px;border-radius:2px;display:inline-block}
.g .pie{margin:.6em 0 0;font:400 .78rem/1.5 ui-sans-serif,system-ui,sans-serif;
  color:var(--chart-muted,#8b8781);max-width:62ch}
:root{--chart-ink:#1c1b19;--chart-muted:#8b8781;--chart-line:#e0dcd5;
  --chart-1:#8a6a3b;--chart-2:#6b8e9f;--chart-3:#a33a2e;--chart-pos:#3d6b45;--chart-on-1:#fff;
  --chart-4:#b08968}
@media (prefers-color-scheme:dark){:root{--chart-ink:#e9e6e0;--chart-muted:#9c978e;
  --chart-line:#33313a;--chart-1:#d4a960;--chart-2:#8fb3c4;--chart-3:#e08b7d;--chart-pos:#8dbf98;
  --chart-on-1:#16151a;--chart-4:#b8916a}}
:root[data-theme="dark"]{--chart-ink:#e9e6e0;--chart-muted:#9c978e;--chart-line:#33313a;
  --chart-1:#d4a960;--chart-2:#8fb3c4;--chart-3:#e08b7d;--chart-pos:#8dbf98;--chart-on-1:#16151a;
  --chart-4:#b8916a}
:root[data-theme="light"]{--chart-ink:#1c1b19;--chart-muted:#8b8781;--chart-line:#e0dcd5;
  --chart-1:#8a6a3b;--chart-2:#6b8e9f;--chart-3:#a33a2e;--chart-pos:#3d6b45;--chart-on-1:#fff;
  --chart-4:#b08968}
</style>"""


def autotest():
    """Chequeo minimo del renderer, sin red. `python graficos.py --autotest`"""
    svg = barras_linea("t", "n", ["2024", "2025"],
                       [("a", None, [10.0, -5.0]), ("b", C2, [3.0, None])],
                       linea=[0.5, 0.25], fmt_linea=lambda v: f"{v*100:.0f}%")
    assert svg.count("<rect") == 3, "un valor None debe dejar el hueco, no pintar cero"
    assert POS in svg and C3 in svg, "color None debe pintarse segun el signo"
    assert "50%" in svg and "25%" in svg, "faltan las etiquetas de la linea"
    assert "10" in svg and "-5" in svg, "faltan las etiquetas de las barras"
    assert barras_linea("t", "", ["a"], [("x", C1, [None])]) == "", "sin datos, sin grafico"
    # el hueco de una serie no debe correr las barras de las otras
    assert barras_linea("t", "", ["a"], [("x", C1, [1.0])]).count("<rect") == 1
    print("autotest OK")


def main():
    ap = argparse.ArgumentParser()
    if "--autotest" in sys.argv:
        return autotest()
    ap.add_argument("ticker")
    ap.add_argument("--insertar", help="archivo HTML con el marcador <!--GRAFICOS-->")
    ap.add_argument("--sin-css", action="store_true", help="omite el bloque <style>")
    ap.add_argument("--segmentos", help='"Energía=571;Forestal=261;Minería=-49" — '
                                        "obligatorio en holdings: se saca del analisis razonado")
    ap.add_argument("--titulo-segmentos", default="Resultado por segmento")
    ap.add_argument("--unidad-segmentos", default="")
    ap.add_argument("--banco", action="store_true",
                    help="banco u holding bancario: omite flujo de caja y deuda neta/EBITDA "
                         "(en un banco son fondeo y cartera, no caja ni deuda)")
    a = ap.parse_args()
    utf8_stdout()

    resuelto, t = resolver(a.ticker)
    moneda = "CLP" if resuelto.endswith(".SN") else "USD"
    try:
        mc = t.info.get("financialCurrency") or moneda
    except Exception:
        mc = moneda

    segmentos = (g_segmentos(a.segmentos, a.titulo_segmentos,
                             a.unidad_segmentos or f"millones de {mc}")
                 if a.segmentos else "")
    # Orden narrativo: que paso con el precio, que gana la empresa, como le fue el
    # ultimo trimestre, si el negocio genera caja, como esta el balance y que
    # reparte. Cada uno responde la pregunta que deja abierta el anterior.
    partes = [g for g in (g_precio(t, moneda), segmentos,
                          g_anual(t, mc), g_trimestral(t, mc),
                          "" if a.banco else g_caja(t, mc),
                          "" if a.banco else g_deuda(t, mc),
                          g_dividendos(t, moneda, mc)) if g]
    if not partes:
        print("<!-- sin datos suficientes para graficar -->", file=sys.stderr)
        sys.exit(1)
    frag = ("" if a.sin_css else CSS + "\n") + "\n".join(partes)

    if a.insertar:
        p = pathlib.Path(a.insertar)
        html = p.read_text(encoding="utf-8")
        if "<!--GRAFICOS-->" not in html:
            print(f"ERROR: {p} no tiene el marcador <!--GRAFICOS-->", file=sys.stderr)
            sys.exit(1)
        p.write_text(html.replace("<!--GRAFICOS-->", frag), encoding="utf-8")
        print(f"OK: {len(partes)} graficos insertados en {p}")
    else:
        print(frag)


if __name__ == "__main__":
    main()
