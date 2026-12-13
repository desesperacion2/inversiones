# Monitor de Cumplo (corre en GitHub Actions cada hora, o en el PC). Objetivo: llamar lo MENOS posible a Cumplo.
# 1. Lee los correos nuevos de info@cumplo.com y saca los PAGOS con su monto (retorno recibido, retorno de
#    inversion, monto pagado, Index Tokens liquidados). Activaciones, moras, retiros y solicitudes no cuentan.
#    Cumplo manda el mismo pago 2 veces (correo "parcial" y "total", mismo monto, distinta fecha de pago):
#    se cuenta una vez por operacion+monto+dia del correo.
# 2. Saldo estimado = ultimo saldo leido en Cumplo + pagos desde entonces. Si es < SALDO_MIN, NO entra.
#    (Invertir y retirar solo bajan el saldo; lo unico que lo sube sin correo es abonar plata: usa --forzar.)
# 3. Si alcanza, entra UNA vez: login + saldo (el RUT queda guardado, asi que son 2 llamadas). Si el saldo real
#    es >= SALDO_MIN, vitrina + ficha solo de las oportunidades que no tiene guardadas, y manda el ranking.
#
# Uso:  pythonw monitor_cumplo_pc.py --cada 1    queda corriendo, revisa Gmail cada hora (lo lanza Inicio)
#       python  monitor_cumplo_pc.py             revisa una vez
#       python  monitor_cumplo_pc.py --forzar    entra a Cumplo aunque no haya correo de pago (para probar)
#       python  monitor_cumplo_pc.py --probar    solo chequea las reglas, sin red
# Config: monitor_cumplo.local.json (no se versiona) con CUMPLO_EMAIL, CUMPLO_PASSWORD, GMAIL_USER y
# GMAIL_APP_PASSWORD (clave de aplicacion de Google). Estado en monitor_cumplo.estado.json. Log en monitor_cumplo.log.
import email, email.utils, html, imaplib, json, os, re, smtplib, sys, time, urllib.request
from datetime import datetime
from email.mime.text import MIMEText
from http.cookiejar import CookieJar
from pathlib import Path

DIR = Path(__file__).parent
CONF, ESTADO, LOG = DIR / 'monitor_cumplo.local.json', DIR / 'monitor_cumplo.estado.json', DIR / 'monitor_cumplo.log'
BFF = 'https://bff-global-app-prd-env.cumplo.cl'
API = BFF + '/inversionistas'
SALDO_MIN = 100000
PUMA = 7.15                # TIR del Puma Token: bajo esto no compensa el riesgo de un solo deudor
MORA_PAGADOR_MAX = 0.15
PAUSA_S = 2                # segundos entre llamadas a Cumplo
LINK = 'https://inversionistas.cumplo.cl/oportunidades'


def log(*a):
    linea = datetime.now().isoformat(timespec='seconds') + ' ' + ' '.join(map(str, a))
    print(linea)
    with open(LOG, 'a', encoding='utf-8') as f:
        f.write(linea + '\n')


def leer(p, defecto):
    return json.loads(p.read_text(encoding='utf-8')) if p.exists() else defecto


# ---- Reglas (puras, ver reglas_cumplo.md) ----

def dicom(desc):
    m = re.search(r'cliente (sin dicom|con dicom[^.\n]*|con alertas[^.\n]*|sin alertas)', (desc or '').lower())
    if not m:
        return 'sin dato', 'no informa DICOM'
    f = m.group(1)
    if f.startswith('sin'):
        return 'ok', 'Cliente ' + f
    if re.search(r'no relevante|sin relevancia', f):
        return 'leve', 'Cliente ' + f
    return 'grave', 'Cliente ' + f


def hist(lista, sufijo):
    return {x['tipo'].replace(sufijo, ''): x['cantidad'] for x in lista or []}


def evaluar(f):
    s, alertas, notas = f['s'], [], []
    nivel, dtxt = dicom(f['desc'])
    pagadas = s.get('cantidad_pagadas', 0)
    if s.get('cantidad_operaciones_mora_mayor_30', 0) > 0:
        alertas.append(f"{s['cantidad_operaciones_mora_mayor_30']} ops en mora de mas de 30 dias")
    if nivel == 'grave':
        alertas.append(dtxt)
    if f['tir'] < PUMA:
        alertas.append(f"TIR {f['tir']}% bajo el Puma Token ({PUMA}%)")
    if f['p']:
        vig = f['p'].get('cantidad_vigentes', 0)
        mora = f['p'].get('cantidad_operaciones_mora_menor_30', 0) + f['p'].get('cantidad_operaciones_mora_mayor_30', 0)
        txt = f'pagador con {mora} de {vig} ops vigentes en mora'
        if vig > 0 and mora / vig >= MORA_PAGADOR_MAX:
            alertas.append(txt)
        elif mora > 0:
            notas.append(txt)
    if s.get('cantidad_operaciones_mora_menor_30', 0) > 0:
        notas.append(f"{s['cantidad_operaciones_mora_menor_30']} ops en mora de menos de 30 dias")
    if s.get('cantidad_pagadas_en_mora', 0) > 0:
        notas.append(f"{s['cantidad_pagadas_en_mora']} pagadas con mora")
    if nivel == 'leve':
        notas.append(dtxt)
    if pagadas == 0:
        notas.append('sin pagos en Cumplo' + (' (y Capital de Trabajo supone historial)' if f['codigo'] == 'CAPITAL_TRABAJO' else ''))
    tier = 3 if alertas else (1 if pagadas > 0 and not notas else 2)
    return {'tier': tier, 'alertas': alertas, 'notas': notas, 'dicom': dtxt, 'pagadas': pagadas}


def rankear(fichas):  # el plazo no pesa: manda el tier, desempata la TIR
    r = [dict(f, ev=evaluar(f)) for f in fichas]
    return sorted(r, key=lambda f: (f['ev']['tier'], -f['tir']))


def abierta(o):  # Cumplo da por completada una op al 100% aunque le falten pesos
    return o.get('remainingAmount', 0) >= 1000 and o.get('fundedPercent', 0) < 100


pesos = lambda n: '$' + f'{round(n):,}'.replace(',', '.')


# ---- Gmail ----

# Monto del pago en los correos de Cumplo, en orden (en los de retorno, "Retorno recibido" ya descuenta el fee).
MONTOS = r'(?:Retorno recibido|Retorno de inversi[oó]n|Monto pagado|Total a recibir)'


def pago(texto):
    """(id operacion, monto CLP) si el correo avisa plata que entro al Saldo Cumplo; si no, None."""
    t = re.sub(r'\s+', ' ', texto)
    if re.search(r'Index Tokens', t, re.I) and not re.search(r'fue liquidada', t, re.I):
        return None  # "Recibimos una solicitud de liquidacion": la plata aun no llega
    m = re.search(MONTOS + r' \$ ?([\d.]+)', t, re.I)
    if not m:
        return None
    if re.search(r'Index Tokens', t, re.I):
        return 'INDEX', int(m.group(1).replace('.', ''))
    i = re.search(r'\bID (\d+)', t)
    return (i.group(1) if i else '?'), int(m.group(1).replace('.', ''))


def sumar(est, pagos):
    """Suma los pagos (id, monto, dia del correo) que no estaban en est['vistos']; actualiza vistos."""
    total = 0
    for id_, monto, dia in pagos:
        clave = f'{id_}|{monto}|{dia}'
        if clave not in est['vistos']:
            est['vistos'].append(clave)
            total += monto
    est['vistos'] = est['vistos'][-300:]
    return total


def debe_entrar(saldo_base, nuevos):
    """Entra a Cumplo solo si hubo pagos y el saldo estimado podria llegar a SALDO_MIN."""
    if not nuevos:
        return False
    return saldo_base is None or saldo_base + nuevos >= SALDO_MIN


def texto_de(crudo):
    """Texto plano de un correo: la parte text/plain, o el HTML sin etiquetas."""
    msg, plano, htm = email.message_from_bytes(crudo), '', ''
    for parte in msg.walk():
        tipo = parte.get_content_type()
        if tipo in ('text/plain', 'text/html'):
            t = parte.get_payload(decode=True).decode(parte.get_content_charset() or 'utf-8', 'replace')
            if tipo == 'text/plain':
                plano += t
            else:
                htm += t
    return plano or html.unescape(re.sub(r'<[^>]+>', ' ', htm))


def leer_pagos(conf, ultimo_uid):
    """([(id, monto, dia del correo)] de los correos de info@cumplo.com con UID > ultimo_uid, UID mas alto)."""
    with imaplib.IMAP4_SSL('imap.gmail.com') as m:
        m.login(conf['GMAIL_USER'], conf['GMAIL_APP_PASSWORD'])
        caja = next(l.rsplit(b' "/" ', 1)[1] for l in m.list()[1] if rb'\All' in l)  # "[Gmail]/Todos", segun idioma
        m.select(caja, readonly=True)
        uids = [int(u) for u in m.uid('search', None, 'X-GM-RAW', '"from:info@cumplo.com"')[1][0].split()]
        pagos = []
        for u in (u for u in uids if u > ultimo_uid) if ultimo_uid else []:  # primera vez: no cuenta el historial
            crudo = m.uid('fetch', str(u), '(BODY.PEEK[])')[1][0][1]
            p = pago(texto_de(crudo))
            if p:
                dia = email.utils.parsedate_to_datetime(email.message_from_bytes(crudo)['Date']).date().isoformat()
                pagos.append((*p, dia))
    return pagos, max(uids, default=ultimo_uid)


def enviar(conf, asunto, cuerpo_html):
    msg = MIMEText(cuerpo_html, 'html', 'utf-8')
    msg['Subject'], msg['From'], msg['To'] = asunto, conf['GMAIL_USER'], conf['GMAIL_USER']
    with smtplib.SMTP_SSL('smtp.gmail.com', 465, timeout=60) as s:
        s.login(conf['GMAIL_USER'], conf['GMAIL_APP_PASSWORD'])
        s.send_message(msg)
    log('correo enviado:', asunto)


# ---- Cumplo ----

class Cumplo:
    def __init__(self):
        self.web = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(CookieJar()))
        self.llamadas = 0

    def pedir(self, url, datos=None, headers=None):
        if self.llamadas:
            time.sleep(PAUSA_S)
        self.llamadas += 1
        req = urllib.request.Request(url, data=datos, headers=headers or {})
        with self.web.open(req, timeout=60) as r:
            return json.loads(r.read().decode('utf-8'))

    def entrar(self, conf):
        self.pedir(BFF + '/auth/login', json.dumps({'identifier': conf['CUMPLO_EMAIL'], 'password': conf['CUMPLO_PASSWORD']}).encode(),
                   {'Content-Type': 'application/json', 'X-Request-Origin': 'sitio inversionistas'})

    def rut(self):
        return self.pedir(API + '/session/bootstrap/CL')['participants']['data'][0]['attributes']['numero_identificador']

    def saldo(self, rut):
        clp = next((b for b in self.pedir(f'{API}/portfolio/balances/CL/{rut}')['balances'] if b['currencyCode'] == 'CLP'), None)
        return clp['balance'] if clp else 0

    def abiertas(self):
        v = self.pedir(API + '/vitrina/CL')
        return [o for o in v.get('active', []) + v.get('legacy', []) if abierta(o)]

    def ficha(self, o):
        a = self.pedir(f"{API}/investments/opportunity/{o['operationId']}/CL/history")['data']['attributes']
        sol = a.get('solicitante') or {}
        pag = next((p for p in a.get('pagadores') or [] if p.get('nombre_pagador') != sol.get('nombre_solicitante')), None)
        return {'id': o['operationId'], 'nombre': sol.get('nombre_solicitante') or o.get('payerName'),
                'pagador': pag and pag.get('nombre_pagador'), 'producto': a['producto']['nombre'],
                'codigo': a.get('codigo_producto'), 'tir': a['tir'], 'plazo': a['plazo']['value'],
                'falta': round(o['remainingAmount']), 's': hist(sol.get('historial'), '_solicitante'),
                'p': pag and hist(pag.get('historial'), '_pagador'), 'desc': a.get('vitrina_descripcion_empresa_solicitante') or ''}


ETIQUETA = {1: '🟢 Historial limpio', 2: '🟡 Apuesta', 3: '🔴 Evitar'}


def reporte(saldo, r):
    filas = ''.join(
        f"<tr><td>{ETIQUETA[f['ev']['tier']]}</td><td><a href=\"https://inversionistas.cumplo.cl/oportunidades/{f['id']}\">{f['id']}</a> "
        f"{html.escape(str(f['nombre']))}</td><td>{f['tir']}%</td><td>{f['plazo']}</td><td>{pesos(f['falta'])}</td>"
        f"<td>{html.escape('; '.join(f['ev']['alertas'] + f['ev']['notas']) or f['ev']['dicom'])}</td></tr>" for f in r)
    return (f'<p>Saldo Cumplo: <b>{pesos(saldo)}</b>. Oportunidades abiertas, rankeadas con reglas_cumplo.md:</p>'
            '<table cellpadding="4" border="1" style="border-collapse:collapse"><tr><th>Clase</th><th>Operacion</th>'
            f'<th>TIR</th><th>Plazo</th><th>Falta</th><th>Motivo</th></tr>{filas}</table><p><a href="{LINK}">Ver oportunidades</a></p>')


# ---- Revision ----

def revisar(forzar=False):
    claves = ('CUMPLO_EMAIL', 'CUMPLO_PASSWORD', 'GMAIL_USER', 'GMAIL_APP_PASSWORD')
    conf = {**leer(CONF, {}), **{k: os.environ[k] for k in claves if os.environ.get(k)}}  # env = secretos de GitHub Actions
    faltan = [k for k in claves if not conf.get(k)]
    if faltan:
        return log('ERROR faltan en', CONF.name + ':', ', '.join(faltan))
    est = {'ultimo_uid': 0, 'saldo': None, 'rut': None, 'vistos': [], 'fichas': {}, **leer(ESTADO, {})}
    guardar = lambda: ESTADO.write_text(json.dumps(est), encoding='utf-8')
    pagos, est['ultimo_uid'] = leer_pagos(conf, est['ultimo_uid'])
    nuevos = sumar(est, pagos)
    estimado = None if est['saldo'] is None else est['saldo'] + nuevos
    if not (forzar or debe_entrar(est['saldo'], nuevos)):
        if estimado is not None:
            est['saldo'] = estimado
        guardar()
        return log(f'{len(pagos)} pagos ({pesos(nuevos)}); saldo estimado '
                   f'{pesos(estimado) if estimado is not None else "?"}; no entro a Cumplo')
    est['saldo'] = None  # si algo falla al entrar, la proxima vez vuelve a intentar
    guardar()

    c = Cumplo()
    c.entrar(conf)
    est['rut'] = est['rut'] or c.rut()
    saldo = est['saldo'] = c.saldo(est['rut'])
    msg = f'{len(pagos)} pagos ({pesos(nuevos)}); saldo {pesos(saldo)}'
    if saldo >= SALDO_MIN:
        ops = c.abiertas()
        fichas = {str(o['operationId']): est['fichas'].get(str(o['operationId'])) or c.ficha(o) for o in ops}
        est['fichas'] = fichas  # ponytail: la ficha guardada no se refresca mientras la op siga abierta (dias)
        if ops:
            r = rankear([dict(fichas[str(o['operationId'])], falta=round(o['remainingAmount'])) for o in ops])
            enviar(conf, f'Cumplo: {pesos(saldo)} de saldo y {len(r)} oportunidades abiertas', reporte(saldo, r))
        msg += f', {len(ops)} oportunidades abiertas'
    guardar()
    log(msg + f' ({c.llamadas} llamadas a Cumplo)')


def probar():
    base = {'tir': 12, 'codigo': 'FACTORING', 'p': None, 'desc': 'Cliente sin dicom.',
            's': {'cantidad_pagadas': 3}}
    assert evaluar(base)['tier'] == 1
    assert evaluar(dict(base, tir=7))['tier'] == 3
    assert evaluar(dict(base, desc='Cliente con dicom.'))['tier'] == 3
    assert evaluar(dict(base, desc='Cliente con dicom no relevante.'))['tier'] == 2
    assert evaluar(dict(base, s={'cantidad_pagadas': 3, 'cantidad_operaciones_mora_mayor_30': 1}))['tier'] == 3
    assert evaluar(dict(base, s={}))['tier'] == 2
    assert evaluar(dict(base, p={'cantidad_vigentes': 10, 'cantidad_operaciones_mora_menor_30': 2}))['tier'] == 3
    assert evaluar(dict(base, p={'cantidad_vigentes': 10, 'cantidad_operaciones_mora_menor_30': 1}))['tier'] == 2
    assert [f['tir'] for f in rankear([dict(base, tir=13, s={}), dict(base, tir=10), dict(base, tir=14)])] == [14, 10, 13]
    assert abierta({'remainingAmount': 5000, 'fundedPercent': 90}) and not abierta({'remainingAmount': 137134, 'fundedPercent': 100})
    assert not abierta({'remainingAmount': 500, 'fundedPercent': 99})
    assert pesos(1443145) == '$1.443.145'
    # correos reales de Cumplo (Gmail, 2025-2026)
    P = 'Detalle del retorno Retorno parcial $25.772 (-) Fee de salida $0 Retorno recibido $25.772 Pagador ULTRAPOLY SA Activa ID 1040357'
    T = ('una de tus inversiones fue pagada de forma anticipada. ULTRAPOLY SA ID 1040357 Estado Finalizada '
         'Retorno de inversión $25.772 Fecha de pago 11-12-2026')
    assert pago(P) == ('1040357', 25772) and pago(T) == ('1040357', 25772)
    assert pago('pagada de forma parcial. FLESAN S.A. ID 1025448 Estado Mora Monto pagado $129.383 '
                'Fecha de pago 16-12-2025 Monto pendiente de pago $129.383') == ('1025448', 129383)
    assert pago('Recibiste el retorno total. Retorno parcial $128.502 Retorno recibido $128.502 ID 1034032') == ('1034032', 128502)
    assert pago('Tu solicitud de liquidacion de Index Tokens fue liquidada exitosamente. Total a recibir $539.095') == ('INDEX', 539095)
    assert pago('Ya recibimos tu solicitud de liquidación de Index Tokens y la estamos gestionando. Total a recibir $539.095') is None
    assert pago('Recibimos tu solicitud de retiro. Monto solicitado $14.277') is None
    assert pago('Tu inversión ya está activa. ID 1055037 Capital invertido inicial $100.352') is None
    assert pago('Tu inversión está en mora. ID 1049393 Capital invertido inicial $138.020') is None
    assert 'Monto pagado' in texto_de(b'Content-Type: text/html; charset=utf-8\n\n<p>Monto&nbsp;pagado</p>').replace('\xa0', ' ')
    # parcial + total del mismo pago el mismo dia = 1; mismo monto otro mes (1043981, oct y nov) = 2
    e = {'vistos': []}
    assert sumar(e, [('1040357', 25772, '2026-12-11'), ('1040357', 25772, '2026-12-11')]) == 25772
    assert sumar(e, [('1043981', 36436, '2026-10-08'), ('1043981', 36436, '2026-11-05')]) == 72872
    assert sumar(e, [('1040357', 25772, '2026-12-11')]) == 0
    assert debe_entrar(None, 1) and not debe_entrar(None, 0)        # sin saldo conocido: entra si hubo pago
    assert not debe_entrar(40000, 59999) and debe_entrar(40000, 60000)
    print('OK reglas')


def main():
    if '--probar' in sys.argv:
        return probar()
    cada = sys.argv[sys.argv.index('--cada') + 1] if '--cada' in sys.argv else None
    while True:
        try:
            revisar('--forzar' in sys.argv)
        except Exception as e:
            log('ERROR', type(e).__name__, e)
        if not cada:
            break
        time.sleep(float(cada) * 3600)


if __name__ == '__main__':
    main()
