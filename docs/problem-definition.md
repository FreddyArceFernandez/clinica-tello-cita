# Definición del Problema

## Proyecto
Módulo de Gestión de Citas Médicas — Clínica Tello Core

## Contexto
Clínica Tello Core es el sistema base (Laravel + React/Inertia) que ya
maneja usuarios, roles y permisos (Spatie) para el personal de la clínica.
Sobre esa base falta un módulo que resuelva un problema operativo real: el
agendamiento de citas médicas se coordina hoy de forma manual (llamadas
telefónicas, agenda física o mensajes sueltos entre recepción y doctores),
lo que genera:

- Citas duplicadas o cruzadas para un mismo doctor en el mismo horario.
- Falta de visibilidad de la disponibilidad real de cada doctor.
- Dificultad para que recepción confirme, reprograme o cancele una cita de
  forma centralizada y trazable.

## Necesidad identificada
Se requiere un módulo dentro de Clínica Tello Core que permita:
1. Agendar citas médicas para un paciente con un doctor, sin que se
   crucen horarios.
2. Consultar la disponibilidad de cada doctor antes de agendar.
3. Cancelar o reprogramar citas ya agendadas, dejando registro del cambio.

## Alcance de la simulación
Esta tarea académica se enfoca en el backend del módulo (modelos, reglas de
negocio y API REST) y sus pruebas automatizadas. Se implementa como una API
Python/Flask independiente que simula el módulo nuevo dentro de Clínica
Tello Core (ver justificación de stack en el README); la integración real
con el monolito Laravel y sus roles vía Spatie queda fuera de alcance de
esta simulación.

## Usuarios objetivo
- Personal de recepción (agenda, reprograma y cancela citas).
- Doctor (consulta su propia disponibilidad y agenda).
