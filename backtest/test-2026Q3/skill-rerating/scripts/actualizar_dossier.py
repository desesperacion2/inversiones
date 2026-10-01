"""Actualiza el dossier, predicciones.md y fuentes.md desde conocimiento.md, y verifica.

Nacio de un fallo real (2026-09-25): el redactor edito el dossier a mano con un
buscar-reemplazar, borro el encabezado `## Historial`, dejo un caracter \\x01 (un
"\\1" de regex) y no inserto la entrada, y reporto "todo OK". Igual que el HTML,
esto no lo hace un modelo: lo hace este script.

Uso:
  python scripts/actualizar_dossier.py --ticker COPEC --empresa "Empresas Copec S.A." \
      --conocimiento <CARPETA_TRABAJO>/conocimiento.md
  python scripts/actualizar_dossier.py --autotest
"""
import argparse
import os
import re
import sys
import tempfile

# La consola de Windows usa cp1252: un "→" en la Ficha tumbaba el script a mitad de camino.
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

SKILL_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AVISO = """> **Snapshot historico, no dato vigente.** Todo precio, cifra, multiplo, tesis o
> estado de ciclo de este archivo vale solo a la fecha en que se escribio. Antes del
> Paso 4 de la skill se lee solo la `## Ficha`. El `## Historial` sirve para contrastar
> el veredicto anterior; ninguna cifra suya entra a un informe nuevo sin volver a
> obtenerla de la fuente."""


def secciones(texto):
    """{titulo: cuerpo} de los encabezados '## ' en linea completa."""
    partes = re.split(r"^## (.+?)\s*$", texto, flags=re.M)
    return {partes[i].strip(): partes[i + 1].strip() for i in range(1, len(partes), 2)}


def actualizar(dossier_path, empresa, ticker, ficha, entrada):
    if not os.path.exists(dossier_path):
        doc = f"# {ticker} — {empresa}\n\n{AVISO}\n\n## Ficha\n\n{ficha}\n\n## Historial\n\n{entrada}\n"
        open(dossier_path, "w", encoding="utf-8").write(doc)
        return
    lineas = open(dossier_path, encoding="utf-8").read().split("\n")
    i_ficha = next(i for i, l in enumerate(lineas) if l.strip() == "## Ficha")
    i_fin = next((i for i in range(i_ficha + 1, len(lineas)) if lineas[i].startswith("## ")), len(lineas))
    resto = lineas[i_fin:]
    if not any(l.strip() == "## Historial" for l in resto):
        resto = ["## Historial", ""] + resto
    i_hist = next(i for i, l in enumerate(resto) if l.strip() == "## Historial")
    if entrada not in "\n".join(resto):  # idempotente: correrlo dos veces no duplica
        resto = resto[:i_hist + 1] + ["", entrada, ""] + resto[i_hist + 1:]
    nuevo = lineas[:i_ficha + 1] + ["", ficha, ""] + resto
    open(dossier_path, "w", encoding="utf-8").write("\n".join(nuevo))


def agregar_si_falta(path, bloque):
    actual = open(path, encoding="utf-8").read() if os.path.exists(path) else ""
    if bloque and bloque not in actual:
        open(path, "a", encoding="utf-8").write(("" if actual.endswith("\n") else "\n") + bloque + "\n")


def verificar(dossier_path, ficha, entrada):
    d = open(dossier_path, encoding="utf-8").read()
    s = secciones(d)
    errores = []
    if not s.get("Ficha"):
        errores.append("## Ficha vacia o ausente")
    if "Historial" not in s:
        errores.append("falta el encabezado ## Historial")
    if entrada[:150] not in d or entrada[-150:] not in d:
        errores.append("la entrada de historial no quedo completa")
    if re.search(r"[\x00-\x08\x0b\x0c\x0e-\x1f]", d):
        errores.append("caracter de control en el dossier")
    return errores


def correr(ticker, empresa, conocimiento, base=SKILL_DIR):
    c = secciones(open(conocimiento, encoding="utf-8").read())
    ficha, entrada = c.get("Ficha", ""), c.get("Entrada de historial", "")
    if not ficha or not entrada:
        sys.exit("conocimiento.md sin '## Ficha' o sin '## Entrada de historial'")
    dossier = os.path.join(base, "knowledge", "tickers", f"{ticker}.md")
    actualizar(dossier, empresa, ticker, ficha, entrada)
    agregar_si_falta(os.path.join(base, "knowledge", "predicciones.md"), c.get("Linea de predicciones", ""))
    agregar_si_falta(os.path.join(base, "knowledge", "fuentes.md"), c.get("Fuentes", ""))
    errores = verificar(dossier, ficha, entrada)
    print(f"dossier: {dossier}")
    print("primeras 3 lineas de la Ficha:", *ficha.splitlines()[:3], sep="\n  ")
    print(f"entrada de historial: {len(entrada.splitlines())} lineas")
    if errores:
        print("VERIFICACION FALLIDA: " + "; ".join(errores))
        return 1
    print("VERIFICACION OK: Ficha reemplazada, entrada completa bajo ## Historial, sin caracteres de control")
    return 0


def autotest():
    with tempfile.TemporaryDirectory() as tmp:
        os.makedirs(os.path.join(tmp, "knowledge", "tickers"))
        dossier = os.path.join(tmp, "knowledge", "tickers", "XYZ.md")
        # dossier existente con el aviso que menciona "## Ficha" como texto suelto
        open(dossier, "w", encoding="utf-8").write(
            f"# XYZ — X\n\n{AVISO}\n\n## Ficha\n\n- vieja\n\n## Historial\n\n### 2026-01-01 — VENDER\nviejo\n\n## Otra\nx\n")
        con = os.path.join(tmp, "conocimiento.md")
        open(con, "w", encoding="utf-8").write(
            "## Ficha\n\n- nueva \\1 con backslash\n\n## Entrada de historial\n\n### 2026-02-02 — COMPRAR\n"
            + "linea\n" * 40 + "\n## Linea de predicciones\n\n| 2026-02-02 | XYZ |\n\n## Fuentes\n\n- fuente nueva\n")
        assert correr("XYZ", "X", con, base=tmp) == 0
        d = open(dossier, encoding="utf-8").read()
        assert "- vieja" not in d and "- nueva \\1 con backslash" in d
        assert d.index("2026-02-02") < d.index("2026-01-01") and "## Otra" in d
        assert correr("XYZ", "X", con, base=tmp) == 0
        assert open(dossier, encoding="utf-8").read().count("2026-02-02 — COMPRAR") == 1
        # dossier sin ## Historial (el caso del fallo real) y dossier nuevo
        open(dossier, "w", encoding="utf-8").write("# XYZ — X\n\n## Ficha\n\n- vieja\n\n## Otra\n\n\x01Seccion rota\n")
        assert correr("XYZ", "X", con, base=tmp) == 1  # el \x01 viejo se detecta
        os.remove(dossier)
        assert correr("XYZ", "X", con, base=tmp) == 0
        assert open(os.path.join(tmp, "knowledge", "predicciones.md"), encoding="utf-8").read().count("XYZ") == 1
    print("AUTOTEST OK")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--ticker")
    ap.add_argument("--empresa", default="")
    ap.add_argument("--conocimiento")
    ap.add_argument("--autotest", action="store_true")
    a = ap.parse_args()
    if a.autotest:
        autotest()
    else:
        sys.exit(correr(a.ticker, a.empresa, a.conocimiento))
