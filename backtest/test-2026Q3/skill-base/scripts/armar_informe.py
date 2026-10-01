"""Arma el informe HTML desde informe.md y la plantilla, sin que un modelo convierta nada.

Convertir markdown a HTML "a mano" con un agente fallo dos veces seguidas en silencio
(parrafos vacios, alertas borradas, "<10%" tragado como etiqueta) y los chequeos de
conteo no lo vieron. Este script hace la conversion y la verifica linea por linea.

Uso:
    python armar_informe.py --md <CARPETA_TRABAJO>/informe.md --salida informes/<TICKER>-<FECHA>.html
    python graficos.py <TICKER> --insertar informes/<TICKER>-<FECHA>.html   (despues)
    python armar_informe.py --verificar --md informe.md --salida informe.html  (solo chequear, p.ej. tras graficos)
    python armar_informe.py --autotest

Markdown soportado (el que produce el orquestador): metadatos KEY: valor antes del
titulo, "## " secciones, "### " subtitulos, parrafos, **negrita**, `codigo`, listas
"- " y "1. ", tablas |...|, bloques > (alertas), bloques ``` y un "---" final que
separa el disclaimer (la plantilla ya lo trae).
"""
import argparse
import html
import re
import sys
import unicodedata
from pathlib import Path

PLANTILLA = Path(__file__).resolve().parent.parent / "assets" / "plantilla-informe.html"

SECCIONES = [  # prefijo del titulo normalizado -> marcador de la plantilla
    ("veredicto", "RESUMEN"), ("tesis", "TESIS"), ("contraste", "CONTRASTE"),
    ("datos verificados", "DATOS"), ("fundamentales", "FUNDAMENTALES"),
    ("los numeros en imagenes", "NOTA_GRAFICOS"), ("valorizacion", "VALORIZACION"),
    ("tecnico", "TECNICO"), ("riesgos", "RIESGOS"), ("catalizadores", "CATALIZADORES"),
    ("gatillos", "GATILLOS"), ("que invalidaria", "INVALIDA"), ("fuentes", "FUENTES"),
]
OPCIONALES = {"CONTRASTE"}
META = ["EMPRESA", "TICKER", "FECHA", "MERCADO", "PRECIO", "VEREDICTO", "CONVICCION", "CONFIANZA"]
INICIO_BLOQUE = re.compile(r"(```|### |>|\||\d+\.\s|-\s)")


def norm(s):
    return unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower().strip()


def inline(s):
    s = html.escape(s, quote=False)
    s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
    return re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)


def tabla(filas):
    celdas = [[c.strip() for c in f.strip().strip("|").split("|")] for f in filas]
    cab = celdas[0]
    cuerpo = [c for c in celdas[1:] if not all(re.fullmatch(r":?-{3,}:?", x) for x in c)]

    def td(c):
        neg = re.match(r"^\**\s*[(−-]\s*\$?\d", c)
        return f'<td class="neg">{inline(c)}</td>' if neg else f"<td>{inline(c)}</td>"

    th = "".join(f"<th>{inline(c)}</th>" for c in cab)
    trs = "".join("<tr>" + "".join(td(c) for c in fila) + "</tr>" for fila in cuerpo)
    return f'<div class="tablewrap"><table><thead><tr>{th}</tr></thead><tbody>{trs}</tbody></table></div>'


def bloques(texto):
    lineas, out, i = texto.split("\n"), [], 0
    while i < len(lineas):
        l = lineas[i]
        if not l.strip():
            i += 1
        elif l.startswith("```"):
            j = i + 1
            while j < len(lineas) and not lineas[j].startswith("```"):
                j += 1
            out.append("<pre>" + html.escape("\n".join(lineas[i + 1:j]), quote=False) + "</pre>")
            i = j + 1
        elif l.startswith("### "):
            out.append(f"<h3>{inline(l[4:].strip())}</h3>")
            i += 1
        elif l.startswith(">"):
            j, partes = i, []
            while j < len(lineas) and lineas[j].startswith(">"):
                partes.append(lineas[j][1:].strip())
                j += 1
            out.append(f'<div class="alert"><p>{inline(" ".join(partes))}</p></div>')
            i = j
        elif l.startswith("|"):
            j = i
            while j < len(lineas) and lineas[j].startswith("|"):
                j += 1
            out.append(tabla(lineas[i:j]))
            i = j
        elif re.match(r"(\d+\.|-)\s+", l):
            tipo = "ol" if l[0].isdigit() else "ul"
            items, j = [], i
            while j < len(lineas):
                mj = re.match(r"(\d+\.|-)\s+(.*)", lineas[j])
                if mj and ("ol" if mj.group(1)[0].isdigit() else "ul") == tipo:
                    items.append(mj.group(2))
                elif lineas[j].startswith("  ") and lineas[j].strip() and items:
                    items[-1] += " " + lineas[j].strip()
                else:
                    break
                j += 1
            out.append(f"<{tipo}>" + "".join(f"<li>{inline(t)}</li>" for t in items) + f"</{tipo}>")
            i = j
        else:
            j, partes = i, []
            while j < len(lineas) and lineas[j].strip() and (j == i or not INICIO_BLOQUE.match(lineas[j])):
                partes.append(lineas[j].strip())
                j += 1
            out.append(f"<p>{inline(' '.join(partes))}</p>")
            i = j
    return out


def partir(md):
    """Devuelve (metadatos, {marcador: markdown de la seccion})."""
    lineas, meta, k = md.split("\n"), {}, 0
    while k < len(lineas) and not lineas[k].startswith("# "):
        for parte in lineas[k].split(" | "):
            m = re.match(r"\s*([A-Z_]+):\s*(.*)", parte)
            if m:
                meta[m.group(1)] = m.group(2).strip().strip('"')
        k += 1
    if k == len(lineas):
        raise SystemExit("No encontre el titulo '# ...' del informe.")
    resto = re.split(r"\n---\s*\n", "\n".join(lineas[k + 1:]))[0]
    secciones = {}
    for bloque in re.split(r"\n(?=## )", "\n" + resto):
        if not bloque.startswith("## "):
            continue
        titulo, _, cuerpo = bloque[3:].partition("\n")
        clave = next((mk for pref, mk in SECCIONES if norm(titulo).startswith(pref)), None)
        if clave is None:
            raise SystemExit(f"Seccion no reconocida: '## {titulo}'")
        secciones[clave] = cuerpo
    faltan = [mk for _, mk in SECCIONES if mk not in secciones and mk not in OPCIONALES]
    if faltan:
        raise SystemExit(f"Faltan secciones en el informe: {faltan}")
    return meta, secciones


def armar(md, plantilla):
    meta, secciones = partir(md)
    cuerpo = {}
    alertas = ""
    for mk, texto in secciones.items():
        bl = bloques(texto)
        if mk == "RESUMEN":
            bl = [b for b in bl if not re.match(r"<p><strong>(COMPRAR|ACUMULAR|MANTENER|REDUCIR|VENDER)", b)]
            alertas = "".join(b for b in bl if b.startswith('<div class="alert"'))
            bl = [b for b in bl if not b.startswith('<div class="alert"')]
        h = "".join(bl)
        if mk == "TESIS":
            h = re.sub(r"^<ol>|</ol>$", "", h)
        cuerpo[mk] = h

    out = plantilla
    if "CONTRASTE" not in cuerpo:
        out = re.sub(r"<h2>Contraste[^<]*</h2>\s*\{\{CONTRASTE\}\}", "", out)
    for k in META:
        out = out.replace("{{%s}}" % k, html.escape(meta.get(k, ""), quote=False))
    for mk, h in cuerpo.items():
        out = out.replace("{{%s}}" % mk, h)
    out = out.replace("{{ALERTAS}}", alertas)
    clase = meta.get("CLASE", "mantener").lower()
    if clase in ("comprar", "vender"):
        out = out.replace('<div class="verdict">', f'<div class="verdict {clase}">', 1)
    return out


def verificar(md, out):
    """Chequeo mecanico. Devuelve lista de problemas (vacia = bien)."""
    problemas = []
    faltan = re.findall(r"\{\{[A-Z_]+\}\}", out)
    if faltan:
        problemas.append(f"marcadores sin reemplazar: {faltan}")
    for tag in ["strong", "p", "li", "td", "tr", "table", "ul", "ol", "div", "h2", "h3", "pre", "code"]:
        o, c = len(re.findall(f"<{tag}[ >]", out)), len(re.findall(f"</{tag}>", out))
        if o != c:
            problemas.append(f"desbalance <{tag}>: abre {o} cierra {c}")
    for mal in re.findall(r"<p>\s*<p>|<p>\s*</p>|<li>\s*</li>|<p>\s*<div", out):
        problemas.append(f"anidamiento o vacio: {mal!r}")

    _, secciones = partir(md)
    n_alertas_md = sum(len([b for b in bloques(s) if b.startswith('<div class="alert"')]) for s in secciones.values())
    n_alertas_html = out.count('class="alert"')
    if n_alertas_md != n_alertas_html:
        problemas.append(f"alertas: informe.md {n_alertas_md} vs html {n_alertas_html}")

    sin_svg = re.sub(r"<svg.*?</svg>", " ", out, flags=re.S)
    sin_inline = re.sub(r"</?(strong|code|em|b|i)>", "", sin_svg)  # en linea: sin espacio, o "x</code>." no calza
    plano = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", sin_inline)))
    for mk, texto in secciones.items():
        for linea in texto.split("\n"):
            l = linea.strip()
            if not l or l.startswith("```") or re.fullmatch(r"\|?[\s:|-]+\|?", l):
                continue
            if mk == "RESUMEN" and re.match(r"\*\*(COMPRAR|ACUMULAR|MANTENER|REDUCIR|VENDER)", l):
                continue
            l = re.sub(r"^(>|###|\d+\.|-)\s*", "", l).replace("**", "").replace("`", "")
            fragmentos = [c.strip() for c in l.strip("|").split("|")] if linea.strip().startswith("|") else [l]
            for f in fragmentos:
                f = re.sub(r"\s+", " ", f)
                if f and f not in plano:
                    problemas.append(f"[{mk}] texto ausente en el html: {f[:90]!r}")
    return problemas


def autotest():
    md = """EMPRESA: Prueba S.A.
TICKER: PRB
FECHA: 2026-01-01
MERCADO: Bolsa de Santiago
PRECIO: $1.000
VEREDICTO: COMPRAR
CONVICCION: alta
CONFIANZA: media
CLASE: comprar

# Prueba (PRB) — 2026-01-01

## Veredicto
**COMPRAR** · Conviccion: alta · Confianza en datos: media

Parrafo del veredicto con **negrita** y `codigo`.

> **ALERTA — precio dudoso.** El feed esta congelado.

## Tesis en 3 puntos

1. **Uno.** crece <10% a TC constante.
2. Dos.

## Datos verificados

| Dato | Valor |
|---|---|
| Deuda | (1.234) |
| Caja | 5 & 6 |

## Fundamentales

### Sub
Linea uno
linea dos del mismo parrafo.

```
1T 50 + 2T 60 = 110
```

> **ALERTA** segunda alerta.

## Los numeros en imagenes
Nota.

## Valorizacion
Barata.

## Tecnico
Referencial.

## Riesgos
- Riesgo A
- Riesgo B que sigue
  en otra linea

## Catalizadores
Ninguno.

## Gatillos
**Sube** con:
- P/U >22x o <10%

## Que invalidaria este veredicto
Nada.

## Fuentes y fecha de los datos
- Fuente 1
**No conseguido:**
- Algo

---

> disclaimer que no va
"""
    out = armar(md, PLANTILLA.read_text(encoding="utf-8"))
    probs = verificar(md, out)
    assert not probs, probs
    assert '<div class="verdict comprar">' in out
    assert out.count('class="alert"') == 2
    assert "&lt;10%" in out and "&gt;22x" in out and "5 &amp; 6" in out
    assert '<td class="neg">(1.234)</td>' in out
    assert "<h2>Contraste" not in out
    assert "disclaimer que no va" not in out
    assert "Riesgo B que sigue en otra linea" in out
    assert "<pre>1T 50 + 2T 60 = 110</pre>" in out
    # un informe al que le falta texto tiene que fallar
    roto = out.replace("Parrafo del veredicto", "")
    assert verificar(md, roto), "la verificacion no detecto texto borrado"
    print("autotest OK")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--md")
    ap.add_argument("--salida")
    ap.add_argument("--plantilla", default=str(PLANTILLA))
    ap.add_argument("--verificar", action="store_true", help="solo verifica un html ya armado")
    ap.add_argument("--autotest", action="store_true")
    a = ap.parse_args()
    if a.autotest:
        return autotest()
    if not (a.md and a.salida):
        ap.error("--md y --salida son obligatorios")
    md = Path(a.md).read_text(encoding="utf-8")
    if not a.verificar:
        out = armar(md, Path(a.plantilla).read_text(encoding="utf-8"))
        Path(a.salida).parent.mkdir(parents=True, exist_ok=True)
        Path(a.salida).write_text(out, encoding="utf-8")
        print(f"escrito {a.salida}")
    probs = verificar(md, Path(a.salida).read_text(encoding="utf-8"))
    if probs:
        print(f"VERIFICACION FALLIDA ({len(probs)} problemas):")
        for p in probs:
            print(" -", p)
        sys.exit(1)
    print("VERIFICACION OK: sin marcadores, etiquetas balanceadas, sin vacios, alertas completas, todo el texto del informe presente")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
