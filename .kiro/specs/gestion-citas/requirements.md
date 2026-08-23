# Requirements — Gestión de Citas Médicas (Clínica Tello Core)

Generado siguiendo el flujo de especificación de Kiro (spec-driven
development): a partir de la definición del problema se derivan los
requisitos en formato EARS, cada uno con sus criterios de aceptación.

## Requisito 1 — Agendar cita médica

**Historia de usuario:** Como recepcionista, quiero agendar una cita para
un paciente con un doctor disponible, para asegurar que la atención quede
reservada sin cruces de horario.

**Criterios de aceptación:**
1. CUANDO recepción agenda una cita con un doctor, paciente, fecha y hora
   válidos, ENTONCES el sistema DEBERÁ crear la cita con estado
   "confirmada" solo si el doctor no tiene otra cita activa en ese mismo
   horario.
2. CUANDO recepción intenta agendar una cita en un horario que el doctor ya
   tiene ocupado, ENTONCES el sistema DEBERÁ rechazar la operación e
   informar el conflicto de horario.
3. CUANDO se agenda una cita, ENTONCES el sistema DEBERÁ registrar quién la
   creó y la fecha de creación, para trazabilidad.

## Requisito 2 — Consultar disponibilidad del doctor

**Historia de usuario:** Como recepcionista, quiero consultar la
disponibilidad de un doctor en un rango de fechas, para ofrecer horarios
válidos al paciente antes de agendar.

**Criterios de aceptación:**
1. CUANDO se consulta la disponibilidad de un doctor para una fecha,
   ENTONCES el sistema DEBERÁ retornar los horarios ya ocupados y los
   libres dentro del horario de atención definido para ese doctor.
2. CUANDO se consulta la disponibilidad de un doctor que no existe,
   ENTONCES el sistema DEBERÁ retornar un error indicando que el doctor no
   fue encontrado.

## Requisito 3 — Cancelar o reprogramar cita

**Historia de usuario:** Como recepcionista, quiero cancelar o reprogramar
una cita existente, para reflejar cambios solicitados por el paciente o el
doctor sin perder el historial.

**Criterios de aceptación:**
1. CUANDO se cancela una cita con estado "confirmada", ENTONCES el sistema
   DEBERÁ cambiar su estado a "cancelada" y liberar el horario del doctor,
   conservando el registro original.
2. CUANDO se reprograma una cita a un nuevo horario, ENTONCES el sistema
   DEBERÁ validar disponibilidad en el nuevo horario (mismas reglas del
   Requisito 1) antes de confirmar el cambio.
3. CUANDO se intenta cancelar o reprogramar una cita que ya está
   "cancelada", ENTONCES el sistema DEBERÁ rechazar la operación.
