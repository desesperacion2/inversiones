# Reglas para analizar oportunidades de Cumplo

Criterios que debe seguir cualquier revisión, sea a mano o con IA. `monitor_cumplo.gs` los copia en la constante REGLAS.
Abiertas = `remainingAmount` ≥ 1.000 **y** `fundedPercent` < 100 (Cumplo da por completada una operación al 100% aunque le falten pesos).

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
