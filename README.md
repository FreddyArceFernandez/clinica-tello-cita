
# Gestión de Citas Médicas — Clínica Tello Core

Módulo académico desarrollado con metodología de especificación dirigida
(Spec-Driven Development con Kiro). Simula un módulo nuevo de **Clínica
Tello Core** (el sistema real de la clínica corre en Laravel 13 + React
19 + Inertia), implementado aquí como una **API independiente en
Python/Flask** para priorizar velocidad de desarrollo sobre reutilizar
el stack del monolito.

El módulo resuelve el agendamiento de citas médicas: agendar, consultar
disponibilidad de un doctor y cancelar/reprogramar citas, evitando
cruces de horario y dejando trazabilidad de quién agenda cada cita.

## Contenido del repositorio

| Carpeta | Contenido |
|---|---|
| `.kiro/specs/gestion-citas/` | Artefactos de especificación (Kiro): `requirements.md`, `design.md`, `tasks.md`. |
| `docs/` | Definición del problema, arquitectura (con diagrama) y estrategia de pruebas. |
| `app/` | Código de la aplicación Flask (modelos, servicio, rutas). |
| `tests/` | Pruebas unitarias, de integración y basadas en propiedades. |

## Especificación (Etapa 1)

- **Problema:** [`docs/problem-definition.md`](docs/problem-definition.md)
- **Requisitos (formato EARS) y criterios de aceptación:**
  [`.kiro/specs/gestion-citas/requirements.md`](.kiro/specs/gestion-citas/requirements.md)
- **Diseño de la solución:**
  [`.kiro/specs/gestion-citas/design.md`](.kiro/specs/gestion-citas/design.md)
- **Tareas de implementación:**
  [`.kiro/specs/gestion-citas/tasks.md`](.kiro/specs/gestion-citas/tasks.md)

Los tres requisitos cubiertos son:

1. **Agendar cita médica** — sin cruce de horario, dentro del horario de
   atención del doctor, registrando quién la creó.
2. **Consultar disponibilidad del doctor** — horarios libres/ocupados
   por fecha.
3. **Cancelar o reprogramar cita** — conservando historial y validando
   disponibilidad al reprogramar.

## Arquitectura (Etapa 2)

Arquitectura en capas, documentada en
[`docs/architecture.md`](docs/architecture.md) con diagrama en
[`docs/architecture-diagram.svg`](docs/architecture-diagram.svg):

```
Cliente (React/Inertia) → Rutas HTTP (Flask blueprint) → Servicio de citas → Modelos (SQLAlchemy) → Base de datos
```

- **Rutas** (`app/routes/citas.py`): solo parsean el request y traducen
  el resultado del servicio a códigos HTTP. Sin lógica de negocio.
- **Servicio** (`app/services/citas_service.py`): concentra toda la
  regla de negocio, independiente de Flask, para poder probarse sin
  levantar un servidor.
- **Modelos** (`app/models.py`): `Doctor`, `Paciente`, `Cita` (con
  `EstadoCita`: confirmada / cancelada / reprogramada).

## Stack técnico

| Tecnología | Versión | Uso |
|---|---|---|
| Python | 3.12 | Lenguaje principal |
| Flask | 3.1.3 | Framework web |
| Flask-SQLAlchemy | 3.1.1 | ORM |
| Flask-Migrate | 4.1.0 | Migraciones |
| PostgreSQL | — | Base de datos en producción |
| SQLite | — | Base de datos en desarrollo y pruebas |
| pytest | — | Pruebas |
| hypothesis | ≥6.100 | Pruebas basadas en propiedades |

## Instalación y ejecución

```bash
python3 -m venv venv
source venv/bin/activate        # en Windows: venv\Scripts\activate
pip install -r requirements.txt

# Variable de entorno para producción (opcional en desarrollo):
# export DATABASE_URL=postgresql://user:password@host:5432/clinica_tello

python -c "from app import create_app; from app.extensions import db; \
app = create_app(); app.app_context().push(); db.create_all()"

flask --app "app:create_app" run
```

## API REST

Base path: `/api/citas`

| Método | Ruta | Descripción | Respuestas |
|---|---|---|---|
| `POST` | `/api/citas` | Agenda una cita (`doctor_id`, `paciente_id`, `fecha`, `hora_inicio`, `hora_fin`, `creado_por`). | `201` creada · `409` conflicto de horario |
| `GET` | `/api/citas/disponibilidad/<doctor_id>?fecha=YYYY-MM-DD` | Horarios libres y ocupados del doctor en esa fecha. | `200` OK · `404` doctor no existe |
| `POST` | `/api/citas/<id>/cancelar` | Cancela una cita existente. | `200` OK · `404` no existe · `409` ya cancelada |
| `POST` | `/api/citas/<id>/reprogramar` | Reprograma a nuevo `fecha`/`hora_inicio`/`hora_fin`, validando disponibilidad. | `200` OK · `404` no existe · `409` conflicto |

## Pruebas

```bash
pytest -v
```

Suite actual: **21 pruebas** (detalle en
[`docs/testing.md`](docs/testing.md)):

- `tests/test_unit_citas_service.py` — una prueba unitaria por cada
  criterio de aceptación de los 3 requisitos, más 3 pruebas basadas en
  propiedades (`hypothesis`) sobre la detección de cruce de horarios.
- `tests/test_integration_citas_api.py` — pruebas de integración de los
  4 endpoints con el test client de Flask, casos de éxito y de error.
- `tests/conftest.py` — fixtures compartidos sobre SQLite en memoria.

## Flujo de trabajo del repositorio (Etapa 3)

El historial de `main` se construyó integrando ramas de feature una por
una mediante pull requests, en el orden en que se fue completando cada
capa del sistema:

1. `feature/modelos` — entidades del dominio y application factory.
2. `feature/servicio-citas` — reglas de negocio.
3. `feature/endpoints` — API REST.
4. `feature/tests` — pruebas unitarias/integración + documentación de
   arquitectura y testing.
5. `feature/docs-diagram` — diagrama de arquitectura versionado.
6. `feature/readme` — README final del proyecto.
7. `fix/pulido-pre-entrega` — corrección de inconsistencias detectadas
   en la revisión final (dependencia sin usar, deprecation warning,
   documentación desalineada con el código).

Cada rama se integró a `main` con `git merge --no-ff`, dejando en el
historial un commit de merge equivalente a un pull request, con la capa
que agrega y qué requisito de la especificación cubre.

## Autor

Freddy Arce Fernandez — Ingeniero de Sistemas, encargado del área de
soporte y desarrollo de Clínica Tello Core.
