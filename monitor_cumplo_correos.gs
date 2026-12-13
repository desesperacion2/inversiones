// Aviso por Gmail cuando lo que ha entrado al Saldo Cumplo desde el ultimo aviso suma SALDO_MIN o mas.
// Por que asi: Cumplo bloquea su API a los servidores de Google desde nov-2026, asi que el saldo no se puede leer.
// Lo que si hay son los correos de info@cumplo.com cada vez que entra plata (retornos, pagos, liquidaciones de
// Index Tokens). Como todo se reinvierte, "lo que entro desde el ultimo aviso" ~ plata disponible.
// Limitacion: Cumplo no manda correo al invertir ni al abonar plata. Es una ESTIMACION (solo entradas, no hay
// saldo total); si abonas o inviertes por fuera, el aviso no lo sabe.
// Vive en Google Apps Script en un proyecto PROPIO: instalar() borra los triggers del proyecto.
// instalar() deja a revisar() corriendo cada hora; probar() chequea la logica y manda un correo de prueba.

const SALDO_MIN = 100000; // CLP
const LINK = 'https://inversionistas.cumplo.cl/oportunidades';

// ---- Funciones puras (se prueban en Node, sin Apps Script) ----

// "$1.443.145" -> 1443145 (punto = miles)
function montoCLP(texto) {
  return Number(String(texto).replace(/[^\d]/g, ''));
}

// Cuerpo de un correo de Cumplo -> {tipo, id, monto, fecha, clave} si es una entrada de plata, o null.
function parsear(cuerpo) {
  const FECHA = '(\\d{2}-\\d{2}-\\d{4})', MONTO = '\\s+(\\$[\\d.]+)';
  const reglas = [
    ['retorno', 'Retorno\\s+recibido' + MONTO, 'Fecha\\s+del\\s+retorno\\s+' + FECHA],
    ['retorno', 'Retorno\\s+de\\s+inversi[oó]n' + MONTO, 'Fecha\\s+de\\s+pago\\s+' + FECHA],
    ['pago', 'Monto\\s+pagado' + MONTO, 'Fecha\\s+de\\s+pago\\s+' + FECHA],
    ['index', 'Total\\s+a\\s+recibir' + MONTO, 'Fecha\\s+' + FECHA],
  ];
  for (const [tipo, reMonto, reFecha] of reglas) {
    const m = new RegExp(reMonto, 'i').exec(cuerpo);
    if (!m || (tipo === 'index' && !/Index\s+Tokens/i.test(cuerpo))) continue;
    const f = new RegExp(reFecha, 'i').exec(cuerpo);
    const i = /\bID\s+(\d+)/.exec(cuerpo);
    const id = tipo === 'index' ? 'INDEX' : (i ? i[1] : '?');
    const monto = montoCLP(m[1]), fecha = f ? f[1] : '';
    return {tipo, id, monto, fecha, clave: id + '|' + monto + '|' + fecha};
  }
  return null;
}

// Suma al estado solo las entradas con clave nueva (un mismo pago puede llegar en dos correos). No muta el estado.
function acumular(estado, entradas) {
  const vistos = estado.vistos.slice(), pendientes = estado.pendientes.slice();
  for (const e of entradas) {
    if (vistos.includes(e.clave)) continue;
    vistos.push(e.clave);
    pendientes.push(e);
  }
  return {vistos: vistos.slice(-500), pendientes};
}

function total(pendientes) {
  return pendientes.reduce((s, e) => s + e.monto, 0);
}

// ---- Apps Script ----

const pesos = n => '$' + String(Math.round(n)).replace(/\B(?=(\d{3})+(?!\d))/g, '.');

// Entradas de plata de los correos de Cumplo de los ultimos 30 dias con fecha > desde (ms). Devuelve tambien la
// fecha del correo mas nuevo leido.
function leerCorreos(desde) {
  const entradas = [];
  let ultimo = desde;
  GmailApp.search('from:info@cumplo.com newer_than:30d').forEach(hilo => hilo.getMessages().forEach(msg => {
    const t = msg.getDate().getTime();
    if (t <= desde || !/cumplo/i.test(msg.getFrom())) return;
    ultimo = Math.max(ultimo, t);
    const e = parsear(msg.getPlainBody());
    if (e) entradas.push(e);
  }));
  return {entradas, ultimo};
}

function correo(asunto, titulo, entradas) {
  const filas = entradas.map(e => '<tr><td>' + e.fecha + '</td><td>' + e.id + '</td><td>' + e.tipo +
    '</td><td align="right">' + pesos(e.monto) + '</td></tr>').join('');
  MailApp.sendEmail({to: Session.getEffectiveUser().getEmail(), subject: asunto,
    htmlBody: '<p>' + titulo + '</p><table cellpadding="4" border="1" style="border-collapse:collapse">' +
      '<tr><th>Fecha</th><th>ID</th><th>Tipo</th><th>Monto</th></tr>' + filas + '</table>' +
      '<p><a href="' + LINK + '">Ver oportunidades</a></p>' +
      '<p style="color:#666">Es una estimacion por correos: las inversiones y los abonos no se informan por correo.</p>'});
}

function revisar() {
  const props = PropertiesService.getScriptProperties();
  let estado = JSON.parse(props.getProperty('estado') || '{"vistos":[],"pendientes":[]}');
  const desde = Number(props.getProperty('desde')) || 0;
  const {entradas, ultimo} = leerCorreos(desde);
  const antes = estado.pendientes.length;
  estado = acumular(estado, entradas);
  const suma = total(estado.pendientes);
  console.log((estado.pendientes.length - antes) + ' entradas nuevas, pendiente ' + pesos(suma));
  if (suma >= SALDO_MIN) {
    correo('Cumplo: entraron ' + pesos(suma) + ' a tu Saldo Cumplo',
      'Desde el ultimo aviso entraron <b>' + pesos(suma) + '</b> a tu Saldo Cumplo (umbral ' + pesos(SALDO_MIN) + ').',
      estado.pendientes);
    estado.pendientes = [];
  }
  props.setProperty('estado', JSON.stringify(estado));
  props.setProperty('desde', String(ultimo));
}

function instalar() {
  ScriptApp.getProjectTriggers().forEach(t => ScriptApp.deleteTrigger(t));
  ScriptApp.newTrigger('revisar').timeBased().everyHours(1).create();
  const props = PropertiesService.getScriptProperties();
  if (props.getProperty('desde') === null) props.setProperty('desde', String(Date.now())); // no cuenta el historial
  props.deleteProperty('saldo_avisado'); // del monitor anterior (API)
}

function probar() {
  const ok = (c, m) => { if (!c) throw new Error('Fallo: ' + m); };
  const F1 = 'Hola EMILIO,\nRecibiste un retorno parcial en una de tus inversiones.\nRetorno parcial $24.353\n(-) Fee de salida $0\nRetorno recibido $24.353\nPagador\nNAVAS INGENIERIA Y SERVICIOS SPA\nFecha del retorno 04-12-2026\nID 1049393\nCapital invertido inicial $138.020';
  const F2 = 'Retorno parcial $101.032\nRetorno recibido\n$101.032\nPagador\nKAWASKAR SPA\nFecha del retorno 01-12-2026\nID 1053169\nCapital invertido inicial $100.000';
  const F3 = 'Una de tus inversiones fue pagada de forma anticipada.\nKAWASKAR SPA\nID 1053169\nEstado Finalizada\nRetorno de inversión $101.032\nFecha de pago 01-12-2026\nDestino Saldo Cumplo';
  const F4 = 'Una de tus inversiones fue pagada de forma parcial.\nID 1025432\nEstado Activa\nMonto pagado $22\nFecha de pago 09-12-2025\nMonto pendiente de pago $22';
  const F5 = 'Tu solicitud de liquidacion de Index Tokens fue liquidada.\nEstado Liquidada\nFecha 10-01-2026\nPrecio unitario Index Tokens $107.819\nCantidad de Index Tokens 5\nTotal a recibir $539.095';
  const F6 = 'Ya recibimos tu solicitud de retiro.\nMonto solicitado $14.277\nOrigen Saldo Cumplo\nFecha 09-12-2025';
  const F7 = 'Tu inversión ya está activa.\nActiva\nActivación 28-11-2026\nID 1055037\nCapital invertido inicial $100.352';
  const F8 = 'Tu inversión está en mora.\nID 1049393\nCapital invertido inicial $138.020';

  ok(montoCLP('$101.032') === 101032, 'montoCLP miles');
  ok(montoCLP('$22') === 22, 'montoCLP chico');
  ok(montoCLP('$1.443.145') === 1443145, 'montoCLP millones');
  const igual = (a, b) => JSON.stringify(a) === JSON.stringify(b);
  ok(igual(parsear(F1), {tipo: 'retorno', id: '1049393', monto: 24353, fecha: '04-12-2026', clave: '1049393|24353|04-12-2026'}), 'F1');
  ok(igual(parsear(F2), {tipo: 'retorno', id: '1053169', monto: 101032, fecha: '01-12-2026', clave: '1053169|101032|01-12-2026'}), 'F2');
  ok(parsear(F3).clave === parsear(F2).clave && parsear(F3).tipo === 'retorno', 'F3 misma clave que F2');
  ok(igual(parsear(F4), {tipo: 'pago', id: '1025432', monto: 22, fecha: '09-12-2025', clave: '1025432|22|09-12-2025'}), 'F4');
  ok(igual(parsear(F5), {tipo: 'index', id: 'INDEX', monto: 539095, fecha: '10-01-2026', clave: 'INDEX|539095|10-01-2026'}), 'F5');
  ok(parsear(F6) === null && parsear(F7) === null && parsear(F8) === null, 'F6-F8 no son entradas');

  const vacio = {vistos: [], pendientes: []};
  const s = acumular(vacio, [F1, F2, F3, F4].map(parsear)); // F2 y F3 son el mismo pago
  ok(s.pendientes.length === 3 && total(s.pendientes) === 24353 + 101032 + 22, 'dedup del 1-dic');
  ok(vacio.vistos.length === 0 && vacio.pendientes.length === 0, 'acumular no muta');
  ok(acumular(s, [parsear(F2)]).pendientes.length === 3, 'no repite contra vistos');

  // Correos reales de los ultimos 30 dias, sin tocar el estado guardado.
  const r = acumular(vacio, leerCorreos(0).entradas);
  correo('Prueba del monitor de saldo Cumplo',
    'Prueba: en los ultimos 30 dias habria contado <b>' + pesos(total(r.pendientes)) + '</b> (umbral ' + pesos(SALDO_MIN) + ').',
    r.pendientes);
}
