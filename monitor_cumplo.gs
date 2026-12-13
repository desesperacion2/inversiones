// Oportunidades abiertas de Cumplo, rankeadas con las reglas que usamos a mano, con aviso por Gmail.
// Vive en Google Apps Script (script.google.com) en un proyecto PROPIO: instalar() borra los
// triggers del proyecto, asi que no lo mezcles con el monitor de IAM. Este archivo es la copia versionada.
// instalar() deja a revisar() corriendo cada 2 horas; probar() chequea las reglas y manda el reporte actual.
// Cada oportunidad se avisa una sola vez (por ID), y solo si el Saldo Cumplo es de SALDO_MIN o mas.
// Propiedades del script: CUMPLO_EMAIL y CUMPLO_PASSWORD (para leer el saldo; la vitrina es publica).
// Opcional: GEMINI_API_KEY (aistudio.google.com, plan gratis) para que la IA revise el ranking y las descripciones.

const BFF = 'https://bff-global-app-prd-env.cumplo.cl';
const API = BFF + '/inversionistas';
const PUMA = 7.15;               // TIR del Puma Token: bajo esto no compensa el riesgo de un solo deudor
const MORA_PAGADOR_MAX = 0.15;   // pagador con 15% o mas de sus operaciones vigentes en mora = evitar
const SALDO_MIN = 100000;        // CLP en Saldo Cumplo para que valga la pena avisar
// Modelos de Gemini gratis en AI Studio, en orden de preferencia (los "latest" son alias al mas nuevo).
const MODELOS = ['gemini-flash-latest', 'gemini-3.8-flash', 'gemini-flash-lite-latest'];

function getJson(path) {
  const r = UrlFetchApp.fetch(API + path, {muteHttpExceptions: true});
  if (r.getResponseCode() !== 200) throw new Error(path + ' -> ' + r.getResponseCode());
  return JSON.parse(r.getContentText());
}

// Saldo Cumplo en CLP. La sesion es una cookie que entrega auth/login; dura poco, asi que se entra cada vez.
function saldoCumplo() {
  const props = PropertiesService.getScriptProperties();
  const email = props.getProperty('CUMPLO_EMAIL'), clave = props.getProperty('CUMPLO_PASSWORD');
  if (!email || !clave) throw new Error('Faltan las propiedades CUMPLO_EMAIL y CUMPLO_PASSWORD');
  const login = UrlFetchApp.fetch(BFF + '/auth/login', {
    method: 'post', contentType: 'application/json', muteHttpExceptions: true, followRedirects: false,
    headers: {'X-Request-Origin': 'sitio inversionistas'},
    payload: JSON.stringify({identifier: email, password: clave}),
  });
  if (login.getResponseCode() !== 200) throw new Error('Login Cumplo -> ' + login.getResponseCode() + ' ' + login.getContentText().slice(0, 200));
  const sc = login.getAllHeaders()['Set-Cookie'] || [];
  const cookie = [].concat(sc).map(c => c.split(';')[0]).join('; ');
  const get = path => {
    const r = UrlFetchApp.fetch(API + path, {headers: {Cookie: cookie}, muteHttpExceptions: true});
    if (r.getResponseCode() !== 200) throw new Error(path + ' -> ' + r.getResponseCode());
    return JSON.parse(r.getContentText());
  };
  const rut = get('/session/bootstrap/CL').participants.data[0].attributes.numero_identificador;
  const clp = get('/portfolio/balances/CL/' + rut).balances.find(b => b.currencyCode === 'CLP');
  return clp ? clp.balance : 0;
}

// IDs a avisar: abiertas que nunca se avisaron, y solo con saldo suficiente. Si falta saldo quedan
// pendientes: si cargas plata mientras siguen abiertas, llegan en la siguiente revision.
function aAvisar(abiertasIds, avisadas, saldo) {
  if (saldo < SALDO_MIN) return [];
  return abiertasIds.filter(id => !avisadas.has(id));
}

// La vitrina trae tambien las ya financiadas (legacy). remainingAmount no basta: Cumplo da por completada
// una operacion con fundedPercent 100 aunque le falten pesos (Vesco, dic-2026: $137.134 de $30M).
function abiertas() {
  const v = getJson('/vitrina/CL');
  return v.active.concat(v.legacy).filter(o => o.remainingAmount >= 1000 && o.fundedPercent < 100);
}

// historial de la API: [{tipo: 'cantidad_pagadas_solicitante', cantidad: 3}, ...] -> {cantidad_pagadas: 3, ...}
function hist(lista, sufijo) {
  const h = {};
  (lista || []).forEach(x => h[x.tipo.replace(sufijo, '')] = x.cantidad);
  return h;
}

// Ultimo parrafo de la descripcion: 'Cliente sin dicom.', 'Cliente con dicom no relevante.', 'Cliente con alertas.'...
function dicom(desc) {
  const t = (desc || '').toLowerCase();
  const m = t.match(/cliente (sin dicom|con dicom[^.\n]*|con alertas[^.\n]*|sin alertas)/);
  if (!m) return {nivel: 'sin dato', texto: 'no informa DICOM'};
  const f = m[1];
  if (f.startsWith('sin')) return {nivel: 'ok', texto: 'Cliente ' + f};
  if (/no relevante|sin relevancia/.test(f)) return {nivel: 'leve', texto: 'Cliente ' + f};
  return {nivel: 'grave', texto: 'Cliente ' + f};
}

function ficha(o) {
  const a = getJson('/investments/opportunity/' + o.operationId + '/CL/history').data.attributes;
  const sol = a.solicitante || {};
  const pag = (a.pagadores || []).find(p => p.nombre_pagador !== sol.nombre_solicitante);
  return {
    id: o.operationId,
    // sin nombre = persona natural con giro; no usar payerName, que es el pagador y confunde
    nombre: (sol.nombre_solicitante || '').trim() || '(solicitante sin nombre publicado)',
    pagador: pag ? pag.nombre_pagador : null,
    producto: a.producto.nombre, codigo: a.codigo_producto,
    tasa: a.tasa_anual, tir: a.tir, plazo: a.plazo.value, cuotas: a.cuotas,
    falta: Math.round(o.remainingAmount),
    desde: (sol.fecha_primera_operacion || '').slice(0, 7),
    s: hist(sol.historial, '_solicitante'),
    p: pag ? hist(pag.historial, '_pagador') : null,
    desc: a.vitrina_descripcion_empresa_solicitante || '',
  };
}

function moraPagador(p) {
  const vig = p.cantidad_vigentes || 0;
  const mora = (p.cantidad_operaciones_mora_menor_30 || 0) + (p.cantidad_operaciones_mora_mayor_30 || 0);
  const pct = vig ? Math.round(mora / vig * 1000) / 10 : 0;
  return {mora: mora, vigentes: vig, pct: pct, sobre_umbral: vig > 0 && mora / vig >= MORA_PAGADOR_MAX,
    texto: 'pagador con ' + mora + ' de ' + vig + ' ops vigentes en mora (' + pct + '%)'};
}

// tier 1 = historial limpio, 2 = sin historial o con manchas menores, 3 = evitar.
function evaluar(f) {
  const s = f.s, alertas = [], notas = [];
  const d = dicom(f.desc);
  const pagadas = s.cantidad_pagadas || 0;

  if ((s.cantidad_operaciones_mora_mayor_30 || 0) > 0) alertas.push(s.cantidad_operaciones_mora_mayor_30 + ' ops en mora >30 dias');
  if (d.nivel === 'grave') alertas.push(d.texto);
  if (f.tir < PUMA) alertas.push('TIR ' + f.tir + '% bajo el Puma Token (' + PUMA + '%)');
  if (f.p) {
    const m = moraPagador(f.p);
    if (m.sobre_umbral) alertas.push(m.texto);
    else if (m.mora > 0) notas.push(m.texto);
  }
  if ((s.cantidad_operaciones_mora_menor_30 || 0) > 0) notas.push(s.cantidad_operaciones_mora_menor_30 + ' ops en mora <30 dias');
  if ((s.cantidad_pagadas_en_mora || 0) > 0) notas.push(s.cantidad_pagadas_en_mora + ' pagadas con mora >30 (' + s.porcentaje_pagado_mora + ')');
  if (d.nivel === 'leve') notas.push(d.texto);
  if (pagadas === 0) notas.push('sin pagos en Cumplo' + (f.codigo === 'CAPITAL_TRABAJO' ? ' (y la etiqueta Capital de Trabajo supone historial)' : ''));

  const tier = alertas.length ? 3 : (pagadas > 0 && !notas.length ? 1 : 2);
  return {tier: tier, alertas: alertas, notas: notas, dicom: d.texto, pagadas: pagadas};
}

// El plazo no pesa (asi lo pidio Emilio): manda el tier y desempata la TIR.
function rankear(fichas) {
  return fichas.map(f => Object.assign({}, f, {ev: evaluar(f)}))
    .sort((a, b) => a.ev.tier - b.ev.tier || b.tir - a.tir);
}

const ETIQUETA = {1: '🟢 Historial limpio', 2: '🟡 Apuesta', 3: '🔴 Evitar'};
const pesos = n => '$' + Math.round(n).toLocaleString('es-CL');

function tablaHtml(r) {
  const filas = r.map((f, i) => {
    const s = f.s;
    const histTxt = f.ev.pagadas ? pesos(s.monto_pagadas || 0) + ' pagados en ' + f.ev.pagadas + ' ops, ' + (s.cantidad_operaciones_activas || 0) + ' activas'
                                 : 'sin pagos (en Cumplo desde ' + f.desde + ')';
    return '<tr><td>' + (i + 1) + '</td><td><b>' + f.nombre + '</b>' +
      '<br><small>ID ' + f.id + ' · ' + f.producto + (f.pagador ? ' · paga ' + f.pagador : '') + '</small></td>' +
      '<td><b>' + f.tir + '%</b><br><small>tasa ' + f.tasa + '%</small></td>' +
      '<td>' + f.plazo + ' d, ' + f.cuotas + ' cuota(s)<br><small>faltan ' + pesos(f.falta) + '</small></td>' +
      '<td>' + histTxt + '<br><small>' + f.ev.dicom + '</small></td>' +
      '<td>' + ETIQUETA[f.ev.tier] + '<br><small>' + f.ev.alertas.concat(f.ev.notas).join('; ') + '</small></td></tr>';
  }).join('');
  return '<table border="1" cellpadding="6" cellspacing="0" style="border-collapse:collapse;font-family:sans-serif;font-size:13px">' +
    '<tr><th>#</th><th>Empresa</th><th>TIR</th><th>Plazo</th><th>Historial · DICOM</th><th>Veredicto</th></tr>' + filas + '</table>';
}

// Reglas en texto para la IA: copia de reglas_cumplo.md (si cambias el .md, pega aqui la version nueva).
const REGLAS = `# Reglas para analizar oportunidades de Cumplo

Criterios que debe seguir cualquier revisión, sea a mano o con IA. \`monitor_cumplo.gs\` los copia en la constante REGLAS.
Abiertas = \`remainingAmount\` ≥ 1.000 **y** \`fundedPercent\` < 100 (Cumplo da por completada una operación al 100% aunque le falten pesos).

## Qué se mira de cada oportunidad

- **Historial del solicitante:** operaciones pagadas, activas, en mora de menos de 30 días, en mora de más de 30 días y pagadas con mora.
- **Historial del pagador** (factoring y confirming): cuántas de sus operaciones vigentes están en mora.
- **Último párrafo de la descripción:** dice "Cliente sin dicom", "con dicom no relevante", "con dicom" o "con alertas". Hay que leerlo siempre.
- **TIR**, comparada con la del Puma Token (7,15%).
- **El plazo no pesa.** Se informa, pero no cambia el orden.

## Clasificación

**🔴 Evitar.** Basta con una de estas condiciones:
- El solicitante tiene operaciones en mora de más de 30 días.
- La descripción dice "Cliente con dicom" (sin "no relevante" ni "sin relevancia") o "Cliente con alertas".
- El pagador tiene el 15% o más de sus operaciones vigentes en mora.
- La TIR es menor que la del Puma Token (7,15%): no compensa el riesgo de un solo deudor.

**🟡 Apuesta.** No hay ninguna alerta, pero aparece al menos una de estas notas:
- Sin pagos previos en Cumplo. Es peor si el producto es "Capital de Trabajo", porque esa etiqueta supone historial.
- Operaciones en mora de menos de 30 días.
- Operaciones pagadas con mora.
- DICOM no relevante.
- El pagador tiene algo de mora, pero menos del 15%.

**🟢 Historial limpio.** Tiene al menos una operación pagada y ninguna alerta ni nota.

## Orden

1. Primero por clasificación: historial limpio, luego apuesta y al final evitar.
2. Dentro de cada grupo, de mayor a menor TIR.

## Lectura de la descripción (juicio, no regla automática)

- **Concreta o vaga:** si da años de operación, ventas, clientes con nombre y número de trabajadores, o solo frases genéricas.
- **Para qué es el crédito:** si lo dice o no.
- **Incoherencias**, por ejemplo:
  - El cliente que se nombra es distinto del pagador.
  - La etiqueta supone historial que no existe.
  - El lenguaje promocional contradice la mora o el DICOM.
- La IA comenta estos puntos, pero no cambia la clasificación de las reglas. Como mucho, marca "revisar a mano".

## Avisos

- Cada ID de oportunidad se avisa una sola vez.
- Solo se avisa si el Saldo Cumplo es de 100.000 CLP o más.
`;

// Gemini (plan gratis de Google AI Studio) revisa cada oportunidad contra las reglas y lee las descripciones.
// No cambia el ranking: confirma o marca "revisar a mano". Si falla, el correo sale igual con el aviso.
// Solo recibe datos publicos de la vitrina (nunca el saldo ni las credenciales).
function comentarioIA(r) {
  const key = PropertiesService.getScriptProperties().getProperty('GEMINI_API_KEY');
  if (!key) return '';
  const datos = r.map(f => ({id: f.id, empresa: f.nombre, pagador: f.pagador, producto: f.producto, tir: f.tir,
    plazo_dias: f.plazo, historial_solicitante: f.s, historial_pagador: f.p,
    // calculado aqui: el modelo gratis se equivoca al dividir (dijo que 72 de 524 superaba el 15%)
    mora_pagador: f.p ? moraPagador(f.p) : null,
    veredicto_reglas: ETIQUETA[f.ev.tier], alertas: f.ev.alertas, notas: f.ev.notas, descripcion: f.desc}));
  const prompt = 'Eres analista de deuda privada en Cumplo (Chile). Estas son las reglas del inversionista:\n\n' + REGLAS +
    '\n\nAbajo van las oportunidades, ya clasificadas por esas reglas en codigo. Por cada una (en el mismo orden, con su nombre en negrita): ' +
    '1) di si confirmas el veredicto o si hay que "revisar a mano", y por que, revisando que las reglas se aplicaron bien a los datos; ' +
    '2) 1-2 frases sobre la descripcion segun la seccion "Lectura de la descripcion". No cambies el ranking. ' +
    'Usa el campo mora_pagador tal cual, no recalcules porcentajes. Se critico, no complaciente: no elogies el sistema ni ' +
    'llames "concreta" a una descripcion solo por ser larga; senala lo que un humano deberia mirar (historial corto en Cumplo, ' +
    'mora de pagadores estatales que suele ser por tramites, lenguaje promocional, montos o fechas que no cuadran). ' +
    'Cierra con 2-3 frases de conclusion: cual miraria primero y por que. Responde solo HTML simple (<p>, <ul>, <li>, <b>), sin markdown ni bloque de codigo.\n\n' +
    JSON.stringify(datos);
  // El plan gratis a veces responde 503 (alta demanda) o 429 (limite): reintenta y baja a modelos de respaldo.
  let res, j, modelo;
  for (modelo of MODELOS) {
    for (let intento = 0; intento < 2; intento++) {
      res = UrlFetchApp.fetch('https://generativelanguage.googleapis.com/v1beta/models/' + modelo + ':generateContent', {
        method: 'post', contentType: 'application/json', muteHttpExceptions: true,
        headers: {'x-goog-api-key': key},
        payload: JSON.stringify({contents: [{parts: [{text: prompt}]}]}),
      });
      j = JSON.parse(res.getContentText());
      if (res.getResponseCode() === 200) break;
      console.log('Gemini ' + modelo + ' ' + res.getResponseCode() + ': ' + (j.error ? j.error.message : '').slice(0, 200));
      if ([429, 500, 503].indexOf(res.getResponseCode()) < 0) break; // otro error (clave, modelo inexistente): no reintentar
      Utilities.sleep(10000);
    }
    if (res.getResponseCode() === 200) break;
  }
  if (res.getResponseCode() !== 200)
    return '<p><i>La IA no respondio (' + res.getResponseCode() + '): ' + (j.error ? j.error.message : '') + '</i></p>';
  const partes = (((j.candidates || [])[0] || {}).content || {}).parts || [];
  const html = partes.filter(p => p.text && !p.thought).map(p => p.text).join('').replace(/^```(html)?\s*|\s*```$/g, '');
  console.log('Gemini ' + modelo + ' OK, ' + html.length + ' caracteres');
  return html ? '<h3>Revision IA (' + modelo + ')</h3>' + html : '<p><i>La IA respondio vacio.</i></p>';
}

function reporte(r, saldo) {
  return '<p>' + r.length + ' oportunidad(es) nueva(s) en Cumplo. Saldo Cumplo: <b>' + pesos(saldo) + '</b>. ' +
    'Orden: historial limpio, luego apuestas, luego evitar; dentro de cada grupo por TIR (el plazo no pesa).</p>' +
    tablaHtml(r) + comentarioIA(r) +
    '<p><a href="https://inversionistas.cumplo.cl/oportunidades">Abrir Cumplo</a> · ' +
    '<small>Analisis automatico de lo que publica Cumplo, no asesoria de inversion.</small></p>';
}

function revisar() {
  const ops = abiertas();
  const props = PropertiesService.getScriptProperties();
  const avisadas = JSON.parse(props.getProperty('avisadas') || '[]');
  const ids = ops.map(o => String(o.operationId));
  if (!ids.some(id => avisadas.indexOf(id) < 0)) return console.log(ops.length + ' abiertas, ninguna sin avisar');

  const saldo = saldoCumplo(); // solo se entra a Cumplo cuando hay algo que avisar
  const ids_ = aAvisar(ids, new Set(avisadas), saldo);
  console.log(ops.length + ' abiertas, saldo ' + pesos(saldo) + ', a avisar: ' + ids_.length);
  if (!ids_.length) return;

  const r = rankear(ops.filter(o => ids_.indexOf(String(o.operationId)) >= 0).map(ficha));
  const top = r[0];
  MailApp.sendEmail({to: Session.getEffectiveUser().getEmail(),
    subject: 'Cumplo: ' + r.length + ' nueva(s) · mejor: ' + top.nombre + ' ' + top.tir + '% (' + ETIQUETA[top.ev.tier].slice(3) + ')',
    htmlBody: reporte(r, saldo)});
  // Los IDs de Cumplo no se repiten: se guardan para siempre (los ultimos 500 bastan).
  props.setProperty('avisadas', JSON.stringify(avisadas.concat(ids_).slice(-500)));
}

function instalar() {
  ScriptApp.getProjectTriggers().forEach(t => ScriptApp.deleteTrigger(t));
  ScriptApp.newTrigger('revisar').timeBased().everyHours(2).create();
}

function probar() {
  const ok = (c, m) => { if (!c) throw new Error('Fallo: ' + m); };
  ok(dicom('...\n\nCliente sin dicom.').nivel === 'ok', 'sin dicom');
  ok(dicom('Cliente con dicom no relevante.').nivel === 'leve', 'dicom no relevante');
  ok(dicom('Cliente con dicom considerado NO relevante.').nivel === 'leve', 'dicom considerado no relevante');
  ok(dicom('Cliente con dicom sin relevancia.').nivel === 'leve', 'dicom sin relevancia');
  ok(dicom('Cliente con dicom.').nivel === 'grave', 'con dicom');
  ok(dicom('Cliente con alertas.\n\nDeudor sin alertas.').nivel === 'grave', 'con alertas');
  const base = {tir: 18, codigo: 'CREDITO_CONTRATO', desc: 'Cliente sin dicom.', p: null};
  ok(evaluar(Object.assign({}, base, {s: {cantidad_pagadas: 5}})).tier === 1, 'historial limpio');
  ok(evaluar(Object.assign({}, base, {s: {}})).tier === 2, 'sin historial = apuesta');
  ok(evaluar(Object.assign({}, base, {s: {cantidad_pagadas: 80, cantidad_operaciones_mora_mayor_30: 8}})).tier === 3, 'mora >30 = evitar (Chile BPO)');
  ok(evaluar(Object.assign({}, base, {tir: 6.4, s: {cantidad_pagadas: 5}})).tier === 3, 'TIR bajo Puma = evitar');
  ok(evaluar(Object.assign({}, base, {s: {cantidad_pagadas: 5}, p: {cantidad_vigentes: 46, cantidad_operaciones_mora_menor_30: 10, cantidad_operaciones_mora_mayor_30: 3}})).tier === 3, 'pagador con 28% en mora = evitar');
  ok(rankear([Object.assign({id: 1}, base, {tir: 25, s: {}}), Object.assign({id: 2}, base, {tir: 15, s: {cantidad_pagadas: 3}})])[0].id === 2, 'historial limpio gana a mas TIR');
  ok(aAvisar(['1', '2'], new Set(['1']), 150000).join() === '2', 'cada ID se avisa una sola vez');
  ok(aAvisar(['1', '2'], new Set(), 99999).length === 0, 'con menos de 100.000 no avisa');
  ok(aAvisar(['1'], new Set(), 100000).join() === '1', 'con 100.000 justo avisa');

  // Prueba real: entra a Cumplo (valida CUMPLO_EMAIL/PASSWORD) y manda el reporte de todas las abiertas,
  // sin marcarlas como avisadas.
  const saldo = saldoCumplo(), ops = abiertas(), r = rankear(ops.map(ficha));
  MailApp.sendEmail({to: Session.getEffectiveUser().getEmail(), subject: 'Prueba del monitor Cumplo (' + ops.length + ' abiertas)',
    htmlBody: reporte(r, saldo)});
}
