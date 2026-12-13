// Pruebas de monitor_cumplo.gs sin dependencias: node test_monitor_cumplo.js
const assert = require('node:assert');
const fs = require('node:fs');
const path = require('node:path');

const src = fs.readFileSync(path.join(__dirname, 'monitor_cumplo_correos.gs'), 'utf8');

// ---- stubs de Apps Script ----
function crearEntorno(hilos, desde) {
  const props = {};
  if (desde !== undefined) props.desde = String(desde);
  const store = {
    getProperty: k => (k in props ? props[k] : null),
    setProperty: (k, v) => { props[k] = String(v); },
    deleteProperty: k => { delete props[k]; },
    getProperties: () => ({ ...props }),
  };
  const correos = [];
  const triggers = [];
  const env = {
    GmailApp: { search: () => hilos.map(ms => ({ getMessages: () => ms })) },
    PropertiesService: { getScriptProperties: () => store, getUserProperties: () => store, getDocumentProperties: () => store },
    MailApp: {
      sendEmail: (...a) => {
        const o = typeof a[0] === 'object' ? a[0] : { to: a[0], subject: a[1], body: a[2], ...(a[3] || {}) };
        correos.push(o);
      },
    },
    Session: { getEffectiveUser: () => ({ getEmail: () => 'test@example.com' }) },
    ScriptApp: {
      getProjectTriggers: () => triggers.slice(),
      deleteTrigger: t => { triggers.splice(triggers.indexOf(t), 1); },
      newTrigger: fn => { const t = { fn }; const b = { timeBased: () => b, everyHours: () => b, everyMinutes: () => b, create: () => { triggers.push(t); return t; } }; return b; },
    },
    Utilities: { formatDate: d => String(d), sleep: () => {} },
    console: { log: () => {}, error: () => {}, warn: () => {} },
  };
  const m = new Function('GmailApp', 'PropertiesService', 'MailApp', 'Session', 'ScriptApp', 'Utilities', 'console',
    src + ';return {montoCLP, parsear, acumular, total, revisar, instalar}')(
    env.GmailApp, env.PropertiesService, env.MailApp, env.Session, env.ScriptApp, env.Utilities, env.console);
  return { m, props, correos, triggers };
}
const { m } = crearEntorno([]);
const { montoCLP, parsear, acumular, total } = m;

// ---- fixtures literales de la spec ----
const F1 = `Hola EMILIO ESTEBAN SUAZO,
Recibiste un retorno parcial en una de tus inversiones.
Detalle del retorno
Retorno parcial $24.353
(-) Fee de salida $0
Retorno recibido $24.353
Pagador
NAVAS INGENIERIA Y SERVICIOS SPA
En mora
Empresa solicitante NAVAS INGENIERIA Y SERVICIOS SPA
Fecha del retorno 04-12-2026
ID 1049393
Capital invertido inicial $138.020
Capital insoluto (falta por retornar) $24.353
Moneda CLP`;
const F2 = `Recibiste un retorno parcial en una de tus inversiones.
Detalle del retorno
Retorno parcial $101.032
(-) Fee de salida $0
Retorno recibido $101.032
Pagador
KAWASKAR SPA
Activa
Empresa solicitante KAWASKAR SPA
Fecha del retorno 01-12-2026
ID 1053169
Capital invertido inicial $100.000
Capital insoluto (falta por retornar) $101.032
Moneda CLP`;
const F3 = `Escribimos para contarte que una de tus inversiones fue pagada de forma anticipada. Revisa el detalle del pago:
KAWASKAR SPA
ID 1053169
Estado Finalizada
Retorno de inversión $101.032
Fecha de pago 01-12-2026
Destino Saldo Cumplo EMILIO ESTEBAN SUAZO
Aunque el pago se hizo con anticipación, en Cumplo te aseguramos rentabilidad:`;
const F4 = `Escribimos para contarte que una de tus inversiones fue pagada de forma parcial. Revisa el detalle del pago:
SERVICIO DE VIVIENDA Y URBANIZACION IX REGION
ID 1025432
Estado Activa
Monto pagado $22
Fecha de pago 09-12-2025
Destino Saldo Cumplo EMILIO ESTEBAN SUAZO
Monto pendiente de pago $22`;
const F5 = `Te escribimos para contarte que una de tus solicitudes de liquidación de Index Tokens fue liquidada exitosamente. Revisa el detalle:
Estado Liquidada
Fecha 10-01-2026
Precio unitario Index Tokens $107.819
Cantidad de Index Tokens 5
Total a recibir $539.095`;
const F6 = `Ya recibimos tu solicitud de retiro. El dinero fue descontado de tu Saldo Cumplo.
Detalle de la solicitud de retiro
Monto solicitado $14.277
Origen Saldo Cumplo EMILIO ESTEBAN SUAZO
Fecha 09-12-2025`;
const F7 = `Tu inversión ya está activa y comenzó a generar rentabilidad.
Pagador
PISCICOLA ENTRE RIOS SPA
Activa
Activación 28-11-2026
Vencimiento 08-02-2027
ID 1055037
Capital invertido inicial $100.352
Moneda CLP`;
const F8 = `Tu inversión está en mora. Nuestro equipo ya está gestionando la cobranza.
ID 1049393
Capital invertido inicial $138.020`;

const pruebas = [];
const prueba = (n, f) => pruebas.push([n, f]);
const e = (tipo, id, monto, fecha) => ({ tipo, id, monto, fecha, clave: `${id}|${monto}|${fecha}` });

// ---- montoCLP ----
prueba('montoCLP: $101.032 -> 101032', () => assert.strictEqual(montoCLP('$101.032'), 101032));
prueba('montoCLP: $22 -> 22', () => assert.strictEqual(montoCLP('$22'), 22));
prueba('montoCLP: $1.443.145 -> 1443145', () => assert.strictEqual(montoCLP('$1.443.145'), 1443145));
prueba('montoCLP: $0 -> 0', () => assert.strictEqual(montoCLP('$0'), 0));

// ---- parsear con fixtures ----
const esperados = [
  ['F1 retorno parcial', F1, e('retorno', '1049393', 24353, '04-12-2026')],
  ['F2 retorno parcial 1053169', F2, e('retorno', '1053169', 101032, '01-12-2026')],
  ['F3 retorno de inversion', F3, e('retorno', '1053169', 101032, '01-12-2026')],
  ['F4 pago parcial', F4, e('pago', '1025432', 22, '09-12-2025')],
  ['F5 index tokens', F5, e('index', 'INDEX', 539095, '10-01-2026')],
  ['F6 retiro', F6, null],
  ['F7 inversion activa', F7, null],
  ['F8 inversion en mora', F8, null],
];
for (const [n, f, esp] of esperados)
  prueba(`parsear: ${n} -> ${esp ? esp.tipo : 'null'}`, () => assert.deepStrictEqual(parsear(f), esp));

prueba('parsear: F2 y F3 tienen la misma clave', () => assert.strictEqual(parsear(F2).clave, parsear(F3).clave));
prueba('parsear: espacios y saltos extra entre etiqueta y monto', () => {
  const r = parsear(F1.replace('Retorno recibido $24.353', 'Retorno recibido \n\n   $24.353'));
  assert.deepStrictEqual(r, e('retorno', '1049393', 24353, '04-12-2026'));
});
prueba('parsear: "Monto pagado" con saltos extra', () => {
  assert.deepStrictEqual(parsear(F4.replace('Monto pagado $22', 'Monto pagado\r\n  $22')), e('pago', '1025432', 22, '09-12-2025'));
});
prueba('parsear: "Total a recibir" con saltos extra', () => {
  assert.strictEqual(parsear(F5.replace('Total a recibir $539.095', 'Total a recibir\n\n$539.095')).monto, 539095);
});
prueba('parsear: "Retorno de inversion" sin tilde', () => {
  assert.deepStrictEqual(parsear(F3.replace('inversión $', 'inversion $')), e('retorno', '1053169', 101032, '01-12-2026'));
});
prueba('parsear: "Retorno de inversion" con espacios extra', () => {
  assert.strictEqual(parsear(F3.replace('Retorno de inversión $101.032', 'Retorno  de   inversion\n $101.032')).monto, 101032);
});
prueba('parsear: texto vacio o irrelevante -> null', () => {
  assert.strictEqual(parsear(''), null);
  assert.strictEqual(parsear('Oferta especial de Cumplo, invierte hoy'), null);
});

// ---- acumular / total ----
const vacio = () => ({ vistos: [], pendientes: [] });
prueba('acumular: F2+F3 en el mismo lote cuentan una vez', () => {
  const s = acumular(vacio(), [parsear(F2), parsear(F3)]);
  assert.strictEqual(s.pendientes.length, 1);
  assert.strictEqual(total(s.pendientes), 101032);
  assert.deepStrictEqual(s.vistos, ['1053169|101032|01-12-2026']);
});
prueba('acumular: repetir un lote ya visto no suma', () => {
  const s1 = acumular(vacio(), [parsear(F1), parsear(F4)]);
  const s2 = acumular(s1, [parsear(F1), parsear(F4)]);
  assert.strictEqual(s2.pendientes.length, 2);
  assert.strictEqual(total(s2.pendientes), 24375);
});
prueba('acumular: un lote nuevo se suma a los pendientes', () => {
  const s = acumular(acumular(vacio(), [parsear(F1)]), [parsear(F4)]);
  assert.strictEqual(s.pendientes.length, 2);
});
prueba('acumular: no muta el estado de entrada', () => {
  const ent = { vistos: ['x|1|01-01-2026'], pendientes: [] };
  const copia = JSON.parse(JSON.stringify(ent));
  const lote = [parsear(F1)];
  const loteCopia = JSON.parse(JSON.stringify(lote));
  acumular(ent, lote);
  assert.deepStrictEqual(ent, copia);
  assert.deepStrictEqual(lote, loteCopia);
});
prueba('acumular: vistos se recorta a las ultimas 500', () => {
  const lote = [];
  for (let i = 0; i < 520; i++) lote.push(e('pago', String(i), 1, '01-01-2026'));
  const s = acumular(vacio(), lote);
  assert.strictEqual(s.vistos.length, 500);
  assert.strictEqual(s.vistos[499], '519|1|01-01-2026');
  assert.strictEqual(s.vistos[0], '20|1|01-01-2026');
  assert.strictEqual(s.pendientes.length, 520);
});
prueba('total: suma montos y lista vacia da 0', () => {
  assert.strictEqual(total([]), 0);
  assert.strictEqual(total([parsear(F1), parsear(F5)]), 24353 + 539095);
});

// ---- revisar() de punta a punta ----
const DESDE = Date.UTC(2026, 11, 1, 0, 0, 0);
const msg = (cuerpo, ms, de = 'Cumplo <info@cumplo.com>') =>
  ({ getDate: () => new Date(ms), getFrom: () => de, getPlainBody: () => cuerpo });
const despues = DESDE + 3600e3;
const estadoDe = props => JSON.parse(props.estado || '{"pendientes":[],"vistos":[]}');

prueba('revisar: mensajes anteriores a desde se ignoran', () => {
  const { m, props, correos } = crearEntorno([[msg(F5, DESDE - 1000), msg(F2, DESDE)]], DESDE);
  m.revisar();
  assert.strictEqual(correos.length, 0);
  assert.strictEqual(estadoDe(props).pendientes.length, 0);
});
prueba('revisar: bajo 100000 no manda correo pero queda pendiente', () => {
  const { m, props, correos } = crearEntorno([[msg(F1, despues), msg(F4, despues)]], DESDE);
  m.revisar();
  assert.strictEqual(correos.length, 0);
  const st = estadoDe(props);
  assert.strictEqual(st.pendientes.length, 2);
  assert.strictEqual(st.pendientes.reduce((a, x) => a + x.monto, 0), 24375);
});
prueba('revisar: al llegar a 100000 manda UN correo con el total y vacia pendientes', () => {
  const mensajes = [msg(F1, despues)];
  const { m, props, correos } = crearEntorno([mensajes], DESDE);
  m.revisar();
  assert.strictEqual(correos.length, 0);
  mensajes.push(msg(F2, despues + 1000)); // 24.353 + 101.032 = 125.385
  m.revisar();
  assert.strictEqual(correos.length, 1);
  assert.match(correos[0].subject, /125[.,]385/);
  assert.match(correos[0].subject, /Cumplo/);
  assert.strictEqual(correos[0].to, 'test@example.com');
  assert.strictEqual(estadoDe(props).pendientes.length, 0);
});
prueba('revisar: repetir con los mismos mensajes no manda otro correo', () => {
  const { m, correos } = crearEntorno([[msg(F5, despues)]], DESDE);
  m.revisar();
  assert.strictEqual(correos.length, 1);
  m.revisar();
  m.revisar();
  assert.strictEqual(correos.length, 1);
});
prueba('revisar: F2+F3 juntos (101.032) cuentan una sola vez', () => {
  const { m, props, correos } = crearEntorno([[msg(F2, despues)], [msg(F3, despues)]], DESDE);
  m.revisar();
  assert.strictEqual(correos.length, 1);
  assert.match(correos[0].subject, /101[.,]032/);
  assert.doesNotMatch(correos[0].subject, /202[.,]064/);
  assert.strictEqual(estadoDe(props).pendientes.length, 0);
});
prueba('revisar: remitentes que no son de cumplo se ignoran', () => {
  const { m, props, correos } = crearEntorno([[msg(F5, despues, 'Estafa <promo@otro.com>')]], DESDE);
  m.revisar();
  assert.strictEqual(correos.length, 0);
  assert.strictEqual(estadoDe(props).pendientes.length, 0);
});
prueba('revisar: correos que no son entrada (F6-F8) no suman', () => {
  const { m, props, correos } = crearEntorno([[msg(F6, despues), msg(F7, despues), msg(F8, despues)]], DESDE);
  m.revisar();
  assert.strictEqual(correos.length, 0);
  assert.strictEqual(estadoDe(props).pendientes.length, 0);
});

// ---- ejecutar ----
let n = 0;
for (const [nombre, f] of pruebas) {
  try { f(); n++; } catch (err) {
    console.error(`FALLA: ${nombre}\n  ${String(err.message).split('\n').join('\n  ')}`);
    process.exitCode = 1;
  }
}
if (!process.exitCode) console.log(`OK ${n} pruebas`);
else console.error(`${n}/${pruebas.length} pruebas pasaron`);
