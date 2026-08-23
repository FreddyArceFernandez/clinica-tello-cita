# Design — Gestión de Citas Médicas (borrador Etapa 1)

> Este documento se amplía en la Etapa 2 con el diagrama de arquitectura
> completo del módulo.

## Stack técnico

| Tecnología | Versión | Uso |
|---|---|---|
| Python | 3.12 | Lenguaje principal |
| Flask | 3.1.3 | Framework web |
| Flask-SQLAlchemy | 3.1.1 | ORM |
| Flask-Migrate | 4.1.0 | Migraciones de base de datos |
| PostgreSQL | — | Base de datos en producción |
| SQLite | — | Base de datos en desarrollo y pruebas |
| pytest | — | Framework de pruebas |
| hypothesis | ≥ 6.100 | Pruebas basadas en propiedades |

Se prioriza velocidad de desarrollo: el módulo se implementa como una API
independiente (Flask + SQLAlchemy), consumible desde el front de Clínica
Tello Core (React/Inertia) vía HTTP. Esto permite avanzar Etapas 2 y 3 sin
depender del monolito Laravel existente, y facilita escribir pruebas
rápidas con SQLite en memoria.

## Enfoque
Entidades principales derivadas de los requirements, modeladas como
modelos SQLAlchemy:

- `Doctor`: nombre, horario de atención (hora_inicio, hora_fin).
- `Paciente`: datos básicos del paciente.
- `Cita`: doctor_id, paciente_id, fecha, hora, estado (confirmada /
  cancelada / reprogramada), creado_por, creado_en.

## Reglas de negocio clave
- Un doctor no puede tener dos citas "confirmadas" que se crucen en
  horario.
- Cancelar una cita libera el horario pero conserva el registro (no se
  elimina, se marca como cancelada).
- Reprogramar aplica las mismas validaciones de disponibilidad que agendar.

## Fuera de alcance de este módulo
- Autenticación y autorización de usuarios (`recepcion`, `doctor`): en
  Clínica Tello Core real se resuelven con Laravel + Spatie a nivel de
  toda la aplicación. Este módulo simulado no reimplementa login ni
  roles; el campo `creado_por` en `Cita` solo registra el nombre de
  quien agenda, sin validar sesión ni permisos.

## Decisiones pendientes para Etapa 2
- Diagrama de arquitectura (capas: rutas/blueprints, servicios, modelos).
- Estructura de carpetas del proyecto Flask.
- Estrategia de pruebas: unitarias (reglas de negocio con pytest +
  hypothesis) vs. integración (endpoints con el test client de Flask).
