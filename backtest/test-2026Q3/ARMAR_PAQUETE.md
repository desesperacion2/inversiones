# Armar un paquete point-in-time

Eres quien arma el material de una foto de backtest. **No analizas ni opinas.** Otro agente va a
analizar SOLO lo que dejes en la carpeta, sin acceso a la web. Todo lo que dejes debe estar
publicado **en o antes de FECHA_CORTE**. Tú sí vas a ver cosas posteriores al buscar: no las copies,
no las resumas, no las menciones en ningún archivo.

Carpeta: `backtest/test-2026Q3/paquetes/<TICKER>-2026-12-01/` (ya existe, con `datos.txt`; no lo toques).

## Qué dejar

1. **EEFF del último periodo publicado antes del corte** (para 2026-12-01 es el de 30-sep-2026, 3T26; si la empresa aun no lo publica al corte, el de 30-jun-2026, y se anota)
   y, si existe, el **análisis razonado** del mismo periodo. También el EEFF anual del año anterior
   (31-dic) para comparar. Convertidos a markdown (`markitdown x.pdf > x.md`); deja PDF y .md.
   - Vía: CMF por periodo. Ficha:
     `https://www.cmfchile.cl/institucional/mercados/entidad.php?mercado=V&rut=<RUT_SIN_DV>&grupo=&tipoentidad=RVEMI&row=&vig=VI&control=svs&pestania=3`,
     formulario con los selects `mm`, `aa`, `tipo`, `tipo_norma`; los links traen token de un solo
     uso, bájalos con `curl -sL -A "Mozilla/5.0"` en la misma tarea. cmfchile.cl falla por WebFetch
     (certificado): usa curl.
   - Alternativa: sitio de inversionistas de la empresa (presentación y press release del periodo).
   - **NO uses** `apiws.bolsadesantiago.com/ifrs/newobtenerpdf.asp`: entrega el último EEFF, que es posterior al corte.
   - Verifica en la primera página que el periodo sea el correcto.
2. **Bancos:** además, los reportes mensuales propios del banco o de la CMF publicados antes del corte
   (anota la fecha de publicación de cada uno; si no la puedes verificar, no lo incluyas).
3. **`contexto.md`**: una lista de hechos fechados ≤ FECHA_CORTE, cada uno con fecha, fuente y URL,
   1-2 líneas factuales copiadas del propio artículo (sin interpretación):
   - resultados del último trimestre en prensa, guía de la empresa, hechos esenciales, dividendos
     anunciados, cambios de controlador o de gerencia;
   - si vende un commodity (celulosa, cobre, energía, combustibles): su precio y tendencia hasta el corte;
   - macro chilena al corte solo si toca a la empresa (TPM, IPC, UF, dólar observado);
   - 2-4 pares cotizados con su P/U o P/VL a la fecha si lo encuentras fechado.
   Descarta todo ítem cuya fecha no puedas verificar.
4. **`manifiesto.md`**: tabla `archivo | qué es | periodo | fecha de publicación | URL`, y al final
   `fecha_fuente_mas_reciente: AAAA-MM-DD` y una línea "Descartado por fecha: N ítems" (solo el número).

## Reglas de yfinance (si lo usas para pares)

`history(start=..., end=<FECHA_CORTE + 1 día>, auto_adjust=False)`. Nada de `.info` ni estados
financieros sin recortar: traen datos de hoy.

## Entrega

Mensaje final breve: por ticker, qué quedó, qué no se consiguió y por qué, y fecha de la fuente más reciente.
