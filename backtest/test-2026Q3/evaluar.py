"""Evalua los veredictos de analista-acciones contra lo que hizo el precio despues.

Uso:  python backtest/evaluar.py               (predicciones.md + backtest/fotos/*.json)
      python backtest/evaluar.py --autotest    (sin red)

Retorno total = (precio final + dividendos cobrados) / precio de la foto - 1.
Benchmark = promedio equiponderado del UNIVERSO en la misma ventana (Yahoo no
tiene el IPSA). Se compara contra dos rivales: el mismo modelo sin skill
(fotos con variante "sin_skill") y momentum 12m (comprar lo que mas subio).
"""
import argparse
import datetime as dt
import glob
import json
import os
import re
import sys

import pandas as pd

SKILL = os.path.expanduser("~/.claude/skills/analista-acciones")
AQUI = os.path.dirname(os.path.abspath(__file__))
# En un set de prueba congelado (backtest/test-*/) se usa el datos.py de la copia congelada.
_congelada = os.path.join(AQUI, "skill-base", "scripts")
sys.path.insert(0, _congelada if os.path.isdir(_congelada) else os.path.join(SKILL, "scripts"))

UNIVERSO = ["SQM-B", "CHILE", "BSANTANDER", "BCI", "FALABELLA", "CENCOSUD",
            "COPEC", "CMPC", "ENELCHILE", "CCU", "PARAUCO", "COLBUN"]
HORIZONTES = {"3m": 91, "6m": 182, "12m": 365}
ESCALA = {"comprar": 2, "acumular": 1, "mantener": 0, "reducir": -1, "vender": -2}
TOLERANCIA = 5  # dias: una barra real mas vieja que esto no es el precio de esa fecha
MIN_DIAS = 20   # una ventana "a hoy" mas corta es ruido: no entra al resumen


# ---------------------------------------------------------------- parseo

def num(s):
    """Primer numero en formato chileno: '1.442,10 CLP' -> 1442.1, '~80,00 USD' -> 80.0."""
    m = re.search(r"\d[\d.]*(?:,\d+)?", s or "")
    return float(m.group().replace(".", "").replace(",", ".")) if m else None


def puntaje(veredicto):
    """Primera palabra manda ('MANTENER (baja desde ACUMULAR)' es mantener); el sesgo suma medio."""
    v = veredicto.lower()
    m = re.search(r"[a-z]+", v)
    p = ESCALA.get(m.group()) if m else None
    if p is None:
        return None
    if "retirado" not in v:
        if re.search(r"sesgo (acumular|comprador)", v):
            p += 0.5
        elif re.search(r"sesgo reducir", v):
            p -= 0.5
    return p


def leer_predicciones(path):
    filas = []
    for linea in open(path, encoding="utf-8"):
        c = [x.strip() for x in linea.strip().strip("|").split("|")]
        if len(c) < 7 or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", c[0]):
            continue
        obj = re.search(r"[Oo]bjetivo(?: 12m)? (?:US)?\$?([\d.,]+)", " ".join(c[6:]))
        filas.append({"fecha": c[0], "ticker": c[1], "precio": num(c[2]), "veredicto": c[3],
                      "objetivo": num(obj.group(1)) if obj else None,
                      "brazo": "forward", "variante": "skill"})
    return filas


def leer_fotos(carpeta, incluir_fugas=False):
    filas = []
    for f in sorted(glob.glob(os.path.join(carpeta, "*.json"))):
        if os.path.basename(f).startswith("_"):  # _ejemplo.json
            continue
        j = json.load(open(f, encoding="utf-8"))
        if j.get("fuga") and not incluir_fugas:
            print(f"# EXCLUIDA por fuga: {os.path.basename(f)}", file=sys.stderr)
            continue
        filas.append({"fecha": j["fecha_corte"], "ticker": j["ticker"], "precio": j["precio_corte"],
                      "veredicto": j["veredicto"], "objetivo": j.get("objetivo_12m"),
                      "zona_compra": j.get("zona_compra"), "zona_venta": j.get("zona_venta"),
                      "prob": j.get("prob_supera_benchmark_12m"), "rango": j.get("rango_12m"),
                      "brazo": j.get("brazo", "B"), "variante": j.get("variante", "skill") + ("*" if j.get("fuga") else "")})
    return filas


# ---------------------------------------------------------------- precios

_cache = {}
_extra = None
DISCREPANCIAS = []


def extra(ticker):
    """Cierres de stockanalysis (backtest/precios_extra.csv) para tapar el feed congelado de Yahoo .SN."""
    global _extra
    if _extra is None:
        # propio de la carpeta, o el compartido de backtest/ si esta copia vive en backtest/test-*/
        ps = [x for x in (os.path.join(AQUI, "precios_extra.csv"), os.path.join(AQUI, "..", "precios_extra.csv")) if os.path.exists(x)]
        _extra = pd.read_csv(ps[0], parse_dates=["fecha"]) if ps else pd.DataFrame(columns=["ticker", "fecha", "close"])
    e = _extra[_extra["ticker"] == ticker]
    return pd.Series(e["close"].values, index=pd.DatetimeIndex(e["fecha"]), dtype=float)


def serie(ticker):
    """Barras con transaccion real (reusa el filtro de precio fantasma de datos.py) + precios_extra."""
    if ticker not in _cache:
        from datos import barras_reales, resolver
        _, t = resolver(ticker)
        h = t.history(start="2023-06-01", auto_adjust=False)
        h.index = h.index.tz_localize(None).normalize()
        reales = barras_reales(h)[["Close"]]
        e = extra(ticker)
        comun = e.index.intersection(reales.index)
        for d in comun:  # donde las dos fuentes tienen dato, que calcen
            y, s = reales.at[d, "Close"], e[d]
            if abs(y / s - 1) > 0.01:
                DISCREPANCIAS.append(f"{ticker} {d.date()}: Yahoo {y:,.2f} vs stockanalysis {s:,.2f}")
        reales = pd.concat([reales, e.drop(comun).to_frame("Close")]).sort_index()
        _cache[ticker] = (reales, h["Dividends"] if "Dividends" in h else pd.Series(dtype=float))
    return _cache[ticker]


def precio_en(reales, fecha):
    """Ultimo cierre real <= fecha, o None si es mas viejo que TOLERANCIA (feed congelado)."""
    r = reales[reales.index <= pd.Timestamp(fecha)]
    if not len(r) or (pd.Timestamp(fecha) - r.index[-1]).days > TOLERANCIA:
        return None
    return float(r["Close"].iloc[-1])


def retorno(reales, divs, p0, f0, f1):
    p1 = precio_en(reales, f1)
    if p0 is None or p1 is None:
        return None
    d = divs[(divs.index > pd.Timestamp(f0)) & (divs.index <= pd.Timestamp(f1))].sum()
    return (p1 + d) / p0 - 1


# ---------------------------------------------------------------- evaluacion

def evaluar_fila(f, hoy):
    reales, divs = serie(f["ticker"])
    f0 = pd.Timestamp(f["fecha"])
    out = dict(f, puntaje=puntaje(f["veredicto"]))
    p_yahoo = precio_en(reales, f0)
    # Chequeo de unidades: el precio anotado y el de Yahoo deben ser la misma accion/moneda.
    out["alerta"] = "" if p_yahoo is None or abs(p_yahoo / f["precio"] - 1) < 0.15 else f"precio anotado vs Yahoo {p_yahoo:,.2f}"
    hace12 = precio_en(reales, f0 - pd.Timedelta(days=365))
    out["momentum_12m"] = (p_yahoo or f["precio"]) / hace12 - 1 if hace12 else None

    ventanas = {k: f0 + pd.Timedelta(days=d) for k, d in HORIZONTES.items() if f0 + pd.Timedelta(days=d) <= hoy}
    ventanas["hoy"] = min(hoy, f0 + pd.Timedelta(days=365))
    out["dias"] = (ventanas["hoy"] - f0).days
    if out["dias"] < MIN_DIAS:
        del ventanas["hoy"]
    for k, f1 in ventanas.items():
        r = retorno(reales, divs, f["precio"], f0, f1)
        bench = [retorno(*serie(u), precio_en(serie(u)[0], f0), f0, f1) for u in UNIVERSO]
        bench = [b for b in bench if b is not None]
        out[f"ret_{k}"] = r
        out[f"precio_{k}"] = precio_en(reales, f1)
        out[f"exceso_{k}"] = r - sum(bench) / len(bench) if r is not None and bench else None
        out[f"n_bench_{k}"] = len(bench)
    if f.get("objetivo") and out.get("ret_hoy") is not None:
        subida = f["objetivo"] / f["precio"] - 1
        out["objetivo_dir_ok"] = (subida > 0) == (out["ret_hoy"] > 0)
        out["avance_objetivo"] = out["ret_hoy"] / subida if subida else None
    for zona, lado in (("zona_compra", "min"), ("zona_venta", "max")):
        if f.get(zona):
            v = reales[(reales.index > f0) & (reales.index <= f0 + pd.Timedelta(days=out["dias"]))]["Close"]
            out[f"toco_{zona}"] = bool(len(v)) and (v.min() <= max(f[zona]) if lado == "min" else v.max() >= min(f[zona]))
    # Con casi todo en MANTENER el veredicto no discrimina; las zonas si. Estrategia: vender
    # al piso de la zona de venta si se toco, si no mantener hasta hoy.
    # ponytail: ignora dividendos entre la foto y la venta
    if out.get("toco_zona_venta") is not None and out.get("ret_hoy") is not None:
        out["ret_zona"] = min(f["zona_venta"]) / f["precio"] - 1 if out["toco_zona_venta"] else out["ret_hoy"]
    return out


def resumen(df, col):
    """Tabla por veredicto + IC de Spearman del puntaje y del momentum contra el exceso."""
    d = df.dropna(subset=[col, "puntaje"])
    if not len(d):
        return f"_Sin datos para {col}._"
    lineas = [f"### {col} (n={len(d)})",
              "| Veredicto | n | retorno medio | exceso medio | acierto de direccion |", "|---|---|---|---|---|"]
    for p in sorted(d["puntaje"].unique(), reverse=True):
        g = d[d["puntaje"] == p]
        ok = ((g[col] > 0) == (p > 0)).mean() if p != 0 else None
        ret = g[col.replace("exceso", "ret")]
        lineas.append(f"| {p:+.1f} | {len(g)} | {ret.mean():+.1%} | {g[col].mean():+.1%} | "
                      + (f"{ok:.0%}" if ok is not None else f"|exceso| medio {g[col].abs().mean():.1%}") + " |")
    ic = d["puntaje"].corr(d[col], method="spearman") if d["puntaje"].nunique() > 1 else float("nan")
    m = d.dropna(subset=["momentum_12m"])
    icm = m["momentum_12m"].corr(m[col], method="spearman") if len(m) > 2 else float("nan")
    lineas.append(f"\nIC Spearman puntaje vs exceso: **{ic:+.2f}** · momentum 12m vs exceso: **{icm:+.2f}** (n={len(m)})")
    return "\n".join(lineas)


def calibracion(g, k):
    """Metricas que no dependen de si el mercado subio o bajo: Brier e IC de la probabilidad
    de superar al benchmark, y cobertura del rango P10-P90 (definido a 12 meses)."""
    d = g.dropna(subset=["prob", f"exceso_{k}"]) if "prob" in g else g.iloc[:0]
    if not len(d):
        return None
    gano = (d[f"exceso_{k}"] > 0).astype(float)
    brier = ((d["prob"] - gano) ** 2).mean()
    ic = d["prob"].corr(d[f"exceso_{k}"], method="spearman") if d["prob"].nunique() > 1 else float("nan")
    r = d[d["rango"].notna() & d[f"precio_{k}"].notna()]
    cob = (sum(min(x) <= p <= max(x) for x, p in zip(r["rango"], r[f"precio_{k}"])) / len(r)) if len(r) else float("nan")
    return brier, ic, cob, len(d)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--autotest", action="store_true")
    ap.add_argument("--incluir-fugas", action="store_true", help="incluye fotos con fuga (variante marcada con *)")
    ap.add_argument("--hoy", type=pd.Timestamp, default=pd.Timestamp(dt.date.today()))
    ap.add_argument("--carpeta", help="set de prueba aislado: lee <carpeta>/fotos y universo.txt, escribe en <carpeta>/resultados")
    a = ap.parse_args()
    if a.autotest:
        return autotest()
    from datos import utf8_stdout
    utf8_stdout()

    global UNIVERSO
    if a.carpeta:
        UNIVERSO = open(os.path.join(a.carpeta, "universo.txt"), encoding="utf-8").read().split()
        filas = leer_fotos(os.path.join(a.carpeta, "fotos"), a.incluir_fugas)
        os.makedirs(os.path.join(a.carpeta, "resultados"), exist_ok=True)
        salida = os.path.join(a.carpeta, "resultados", f"resultados-{a.hoy.date()}.csv")
    else:
        filas = leer_predicciones(os.path.join(SKILL, "knowledge", "predicciones.md"))
        filas += leer_fotos(os.path.join(AQUI, "fotos"), a.incluir_fugas)
        salida = os.path.join(AQUI, "resultados.csv")
    df = pd.DataFrame([evaluar_fila(f, a.hoy) for f in filas if f["precio"]])
    df.to_csv(salida, index=False, encoding="utf-8")

    print(f"# Evaluacion de veredictos — {a.hoy.date()}\n")
    print("Benchmark: equiponderado de " + ", ".join(UNIVERSO) + ". Retorno total con dividendos.\n")
    for (brazo, var), g in df.groupby(["brazo", "variante"]):
        print(f"## Brazo {brazo} · {var}\n")
        for k in ["hoy", *HORIZONTES]:
            if f"exceso_{k}" in g and g[f"exceso_{k}"].notna().any():
                print(resumen(g, f"exceso_{k}"), "\n")
                c = calibracion(g, k)
                if c:
                    print(f"Probabilidad de superar al benchmark ({k}): Brier **{c[0]:.3f}** (0,250 = no saber nada) · "
                          f"IC **{c[1]:+.2f}** · cobertura del rango P10-P90 **{c[2]:.0%}** (ideal 80%, valido a 12m) · n={c[3]}\n")
        if "objetivo_dir_ok" in g and g["objetivo_dir_ok"].notna().any():
            o = g.dropna(subset=["objetivo_dir_ok"])
            print(f"Precio objetivo: direccion correcta en {o['objetivo_dir_ok'].mean():.0%} (n={len(o)}), "
                  f"avance mediano hacia el objetivo {o['avance_objetivo'].median():+.0%}\n")
        if "ret_zona" in g and g["ret_zona"].notna().any():
            z = g.dropna(subset=["ret_zona"])
            print(f"Vender al tocar la zona de venta: {z['ret_zona'].mean():+.1%} promedio contra "
                  f"mantener {z['ret_hoy'].mean():+.1%} (n={len(z)}, tocaron {int(z['toco_zona_venta'].astype(bool).sum())})\n")
    if DISCREPANCIAS:
        print("## Yahoo vs stockanalysis (>1% el mismo dia)\n" + "\n".join(f"- {x}" for x in DISCREPANCIAS) + "\n")
    al = df[df["alerta"].fillna("") != ""]
    if len(al):
        print("## Alertas de datos\n" + "\n".join(f"- {r.fecha} {r.ticker}: {r.alerta}" for r in al.itertuples()))
    print(f"\nDetalle por fila: {salida}. Ojo: filas de la misma fecha estan correlacionadas; "
          f"con n chico esto es diagnostico, no significancia.")


# ---------------------------------------------------------------- autotest

def autotest():
    assert num("1.442,10 CLP (verificado)") == 1442.10
    assert num("~80,00 USD/ADR") == 80.0
    assert num("$66.890") == 66890
    assert num("5,258 CLP") == 5.258
    assert puntaje("MANTENER (no comprar)") == 0
    assert puntaje("Acumular (en debilidad)") == 1
    assert puntaje("MANTENER (baja desde ACUMULAR)") == 0
    assert puntaje("Mantener (sesgo reducir)") == -0.5
    assert puntaje("Mantener (sesgo comprador RETIRADO)") == 0
    assert puntaje("REDUCIR (baja desde MANTENER)") == -1

    idx = pd.to_datetime(["2026-01-02", "2026-01-05", "2026-02-02", "2026-04-01"])
    reales = pd.DataFrame({"Close": [100.0, 101.0, 110.0, 120.0]}, index=idx)
    divs = pd.Series([5.0], index=pd.to_datetime(["2026-03-01"]))
    assert precio_en(reales, "2026-01-06") == 101.0
    assert precio_en(reales, "2026-01-20") is None          # 15 dias sin barra real = congelado
    assert abs(retorno(reales, divs, 100.0, "2026-01-02", "2026-04-01") - 0.25) < 1e-9  # (120+5)/100-1

    import io, tempfile
    tabla = ("| Fecha | Ticker | Precio | Veredicto | C | D | Gatillo | Resultado |\n|---|---|---|---|---|---|---|---|\n"
             "| 2026-09-24 | CHILE | 203,00 CLP | MANTENER | media | alta | Objetivo 12m 207 (+2%) = ... | pendiente |\n")
    with tempfile.NamedTemporaryFile("w", suffix=".md", delete=False, encoding="utf-8") as t:
        t.write(tabla)
    p = leer_predicciones(t.name)
    os.unlink(t.name)
    assert p == [{"fecha": "2026-09-24", "ticker": "CHILE", "precio": 203.0, "veredicto": "MANTENER",
                  "objetivo": 207.0, "brazo": "forward", "variante": "skill"}], p

    df = pd.DataFrame({"puntaje": [2, 1, 0, -1], "exceso_hoy": [0.1, 0.05, 0.0, -0.1],
                       "ret_hoy": [0.1, 0.05, 0.0, -0.1], "momentum_12m": [0.1, 0.2, 0.3, 0.4]})
    r = resumen(df, "exceso_hoy")
    assert "IC Spearman puntaje vs exceso: **+1.00**" in r and "momentum 12m vs exceso: **-1.00**" in r, r
    g = pd.DataFrame({"prob": [0.9, 0.1, 0.6, 0.4], "exceso_12m": [0.2, -0.1, -0.05, 0.03],
                      "precio_12m": [110.0, 80.0, 100.0, 130.0], "rango": [[90, 120], [85, 100], [95, 105], [90, 120]]})
    b, ic, cob, n = calibracion(g, "12m")
    assert abs(b - (0.01 + 0.01 + 0.36 + 0.36) / 4) < 1e-9 and n == 4, b   # aciertos seguros, fallos tibios
    assert abs(cob - 0.5) < 1e-9, cob                                      # 110 y 100 dentro; 80 y 130 fuera
    assert calibracion(pd.DataFrame({"exceso_12m": [0.1]}), "12m") is None  # fotos viejas sin probabilidad
    print("AUTOTEST OK")


if __name__ == "__main__":
    main()
