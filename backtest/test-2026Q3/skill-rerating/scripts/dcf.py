"""Valorizacion por flujos de caja descontados.

La aritmetica es siempre la misma y equivocarse en ella es facil; lo que decide
el resultado son los supuestos, y por eso los imprime todos junto al numero. Un
DCF cuyos supuestos no se publican no es un analisis, es una opinion con
decimales.

Uso tipico (empresa ciclica en la parte alta del ciclo — se proyecta caida):
    python dcf.py --fcf 630 --deuda 758 --caja 0 --acciones 149000000 \\
        --precio 14075 --tc 1 --crecimientos -30,-30,-20,-20,-10 \\
        --beta 1.1 --libre-riesgo 4.2 --premio 5.4 --riesgo-pais 2.5 \\
        --costo-deuda 5.0 --impuestos 27 --peso-deuda 20 --perpetuidad 2.5

Los montos van todos en la MISMA moneda y unidad (por ejemplo millones de USD),
salvo el precio, que va en la moneda de cotizacion; --tc convierte de la moneda
contable a la de cotizacion (para una chilena que reporta en USD, --tc 928.42).
"""
import argparse
import io
import sys


def utf8():
    enc = (getattr(sys.stdout, "encoding", "") or "").lower()
    if not enc.startswith("utf"):
        sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")


def main():
    p = argparse.ArgumentParser(description="DCF con supuestos explicitos")
    # punto de partida
    p.add_argument("--fcf", type=float, required=True, help="flujo de caja libre del ultimo periodo")
    p.add_argument("--crecimientos", required=True,
                   help="crecimiento %% por anio proyectado, separado por comas: -30,-30,-20,-20,-10")
    p.add_argument("--perpetuidad", type=float, default=2.5, help="crecimiento perpetuo %% (def 2.5)")
    # costo de capital
    p.add_argument("--libre-riesgo", type=float, required=True, help="%% bono Tesoro EEUU 10 anios")
    p.add_argument("--premio", type=float, default=5.4, help="%% premio por riesgo de mercado")
    p.add_argument("--riesgo-pais", type=float, default=2.5, help="%% riesgo pais (Chile ~2.5)")
    p.add_argument("--beta", type=float, default=1.0)
    p.add_argument("--costo-deuda", type=float, required=True, help="%% costo de deuda antes de impuestos")
    p.add_argument("--impuestos", type=float, default=27.0, help="%% tasa efectiva (Chile 27)")
    p.add_argument("--peso-deuda", type=float, required=True, help="%% deuda sobre valor de empresa")
    # del valor de empresa al precio por accion
    p.add_argument("--deuda", type=float, required=True, help="deuda financiera total")
    p.add_argument("--caja", type=float, default=0.0)
    p.add_argument("--acciones", type=float, required=True, help="numero de acciones, en unidades")
    p.add_argument("--precio", type=float, required=True, help="precio verificado por accion")
    p.add_argument("--tc", type=float, default=1.0, help="moneda contable -> moneda de cotizacion")
    p.add_argument("--unidad", type=float, default=1e6,
                   help="escala de los montos: 1e6 si van en millones (por defecto), 1 si en unidades")
    a = p.parse_args()
    utf8()

    # --- costo de capital
    ke = (a.libre_riesgo + a.beta * a.premio + a.riesgo_pais) / 100
    kd = a.costo_deuda / 100 * (1 - a.impuestos / 100)
    wd = a.peso_deuda / 100
    wacc = ke * (1 - wd) + kd * wd
    g = a.perpetuidad / 100
    if wacc <= g:
        print(f"ERROR: el WACC ({wacc*100:.2f}%) no puede ser menor o igual al crecimiento "
              f"perpetuo ({g*100:.2f}%): el valor terminal se vuelve infinito.", file=sys.stderr)
        sys.exit(1)

    crec = [float(x) / 100 for x in a.crecimientos.split(",")]

    # --- flujos proyectados y su valor presente
    filas, fcf, vp_flujos = [], a.fcf, 0.0
    for i, c in enumerate(crec, 1):
        fcf *= (1 + c)
        vp = fcf / (1 + wacc) ** i
        vp_flujos += vp
        filas.append((i, c * 100, fcf, vp))

    vt = fcf * (1 + g) / (wacc - g)          # valor terminal a perpetuidad
    vp_vt = vt / (1 + wacc) ** len(crec)
    valor_empresa = vp_flujos + vp_vt
    patrimonio = valor_empresa - a.deuda + a.caja
    intrinseco = patrimonio * a.unidad / a.acciones * a.tc
    upside = (intrinseco / a.precio - 1) * 100
    if intrinseco < a.precio / 100 or intrinseco > a.precio * 100:
        print(f"AVISO: el valor por accion ({intrinseco:,.4f}) esta muy lejos del precio "
              f"({a.precio:,.1f}). Revisa --unidad (montos en millones = 1e6) y --tc.\n",
              file=sys.stderr)

    m = lambda x: f"{x:,.0f}".replace(",", ".")
    print("## VALORIZACION POR FLUJOS DE CAJA DESCONTADOS\n")
    print("### Supuestos (discutibles, y por eso van explicitos)\n")
    print(f"- Tasa libre de riesgo: {a.libre_riesgo:.2f}% · premio por riesgo: {a.premio:.2f}% · "
          f"riesgo pais: {a.riesgo_pais:.2f}% · beta: {a.beta:.2f}")
    print(f"- **Costo del capital (CAPM): {ke*100:.2f}%**")
    print(f"- Costo de deuda: {a.costo_deuda:.2f}% antes de impuestos, {kd*100:.2f}% despues "
          f"(tasa {a.impuestos:.0f}%)")
    print(f"- Estructura: {a.peso_deuda:.0f}% deuda / {100-a.peso_deuda:.0f}% patrimonio")
    print(f"- **WACC (tasa de descuento): {wacc*100:.2f}%**")
    print(f"- Crecimiento a perpetuidad: {g*100:.2f}%")
    print(f"- Flujo de caja libre de partida: {m(a.fcf)}\n")

    print("### Flujos proyectados\n")
    print("| Año | Crecimiento | FCF | Valor presente |")
    print("|---|---|---|---|")
    for i, c, f, vp in filas:
        print(f"| {i} | {c:+.0f}% | {m(f)} | {m(vp)} |")
    print(f"| Terminal | {g*100:.1f}% perp. | {m(vt)} | {m(vp_vt)} |")
    print(f"\n- Valor presente de los flujos explicitos: {m(vp_flujos)} "
          f"({vp_flujos/valor_empresa*100:.0f}% del total)")
    print(f"- Valor presente del valor terminal: {m(vp_vt)} "
          f"({vp_vt/valor_empresa*100:.0f}% del total)")
    if vp_vt / valor_empresa > 0.75:
        print("  - **Ojo: mas de tres cuartos del valor viene de la perpetuidad.** "
              "El resultado depende mas del supuesto terminal que del negocio proyectado; "
              "dilo en el informe.")

    print(f"\n### Resultado\n")
    print(f"- Valor de empresa: {m(valor_empresa)}")
    print(f"- Menos deuda {m(a.deuda)}" + (f" mas caja {m(a.caja)}" if a.caja else "")
          + f" → patrimonio: {m(patrimonio)}")
    print(f"- **Valor intrinseco por accion: {intrinseco:,.1f}**".replace(",", "."))
    print(f"- Precio actual: {a.precio:,.1f}".replace(",", "."))
    print(f"- **Upside: {upside:+.1f}%**")

    print(f"\n### Sensibilidad al WACC y al crecimiento perpetuo\n")
    print("| WACC \\ g | " + " | ".join(f"{(g+d)*100:.1f}%" for d in (-0.01, 0, 0.01)) + " |")
    print("|---|---|---|---|")
    for dw in (-0.01, 0, 0.01):
        w2 = wacc + dw
        celdas = []
        for dg in (-0.01, 0, 0.01):
            g2 = g + dg
            if w2 <= g2:
                celdas.append("n/d")
                continue
            vt2 = fcf * (1 + g2) / (w2 - g2)
            vp2 = sum(f / (1 + w2) ** i for i, _, f, _ in filas) + vt2 / (1 + w2) ** len(crec)
            pa = (vp2 - a.deuda + a.caja) * a.unidad / a.acciones * a.tc
            celdas.append(f"{pa:,.0f}".replace(",", "."))
        print(f"| **{w2*100:.2f}%** | " + " | ".join(celdas) + " |")
    print("\n_Un punto porcentual de WACC mueve la valorizacion mas que casi cualquier "
          "supuesto operativo: por eso el DCF orienta, no dictamina._")


if __name__ == "__main__":
    main()
