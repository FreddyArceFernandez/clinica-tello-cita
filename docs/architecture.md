# Arquitectura — Módulo de Gestión de Citas Médicas

## Componentes y responsabilidades

| Componente | Ubicación | Responsabilidad |
|---|---|---|
| Rutas HTTP (`citas` blueprint) | `app/routes/citas.py` | Recibe peticiones HTTP, parsea/valida el formato de entrada (JSON, fechas, horas) y traduce las respuestas del servicio a códigos HTTP (201, 200, 404, 409). No contiene lógica de negocio. |
| Servicio de citas | `app/services/citas_service.py` | Contiene las reglas de negocio de los Requisitos 1, 2 y 3: validar cruces de horario, validar horario de atención del doctor, calcular disponibilidad, cancelar y reprogramar. Es independiente de Flask: se puede probar sin levantar un servidor HTTP. |
| Modelos (SQLAlchemy) | `app/models.py` | Definen las entidades `Doctor`, `Paciente` y `Cita`, sus columnas y relaciones. Responsables solo de la persistencia y forma de los datos. |
| Extensiones (`db`, `migrate`) | `app/extensions.py` | Instancias compartidas de Flask-SQLAlchemy y Flask-Migrate, inicializadas por la app factory. |
| App factory | `app/__init__.py` | Ensambla la aplicación: carga configuración, inicializa extensiones, registra el blueprint. |
| Configuración | `config.py` | Define `DevelopmentConfig` (SQLite en archivo), `TestingConfig` (SQLite en memoria) y `ProductionConfig` (PostgreSQL vía variable de entorno). |
| Cliente (React/Inertia) | Fuera de este módulo (Clínica Tello Core) | Consume la API vía HTTP; no forma parte de este repositorio. |

## Relaciones e interacciones

1. El **cliente** (React/Inertia) envía una petición HTTP (agendar, consultar, cancelar o reprogramar) al blueprint de **rutas**.
2. Las **rutas** parsean el payload y llaman a la función correspondiente del **servicio de citas**, sin conocer detalles de SQLAlchemy.
3. El **servicio de citas** aplica las reglas de negocio, consultando y modificando los **modelos** a través de la sesión de `db`.
4. Los **modelos** persisten en la **base de datos** (SQLite en desarrollo/pruebas, PostgreSQL en producción).
5. El resultado (objeto `Cita` o una `ReglaDeNegocioError`) vuelve del servicio a la ruta, que lo traduce a una respuesta JSON con el código HTTP apropiado.

Esta separación en capas permite:
- Probar las reglas de negocio (Requisitos 1–3) sin depender de HTTP (pruebas unitarias).
- Probar el contrato HTTP completo por separado (pruebas de integración).
- Cambiar de framework web en el futuro sin tocar las reglas de negocio.

## Diagrama de arquitectura

Ver [`architecture-diagram.svg`](./architecture-diagram.svg): cliente → rutas HTTP → servicio de citas → modelos → base de datos, todo dentro del módulo Flask, con el flujo de respuesta (objeto `Cita` o `ReglaDeNegocioError` traducido a código HTTP) representado en sentido inverso.
