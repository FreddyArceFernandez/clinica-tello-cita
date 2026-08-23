# Pruebas de software — Módulo de Gestión de Citas Médicas

## Estrategia

- **Pruebas unitarias** (`tests/test_unit_citas_service.py`): ejercitan directamente
  `app/services/citas_service.py`, sin pasar por HTTP. Cubren cada criterio de
  aceptación de los Requisitos 1, 2 y 3 (agendar, disponibilidad, cancelar,
  reprogramar), incluyendo casos de error (cruce de horario, fuera de horario
  de atención, doctor/paciente inexistente, cita ya cancelada).
- **Pruebas basadas en propiedades** (con `hypothesis`): en vez de fijar
  ejemplos puntuales, generan cientos de intervalos de horario aleatorios para
  verificar propiedades que siempre deben cumplirse en la función `_hay_cruce`:
  - un intervalo nunca se cruza con otro que empieza justo cuando termina
    (borde exacto);
  - la relación de cruce es simétrica (si A se cruza con B, B se cruza con A);
  - todo intervalo válido se cruza consigo mismo.
- **Pruebas de integración** (`tests/test_integration_citas_api.py`): usan el
  test client de Flask para probar el contrato HTTP completo de los 4
  endpoints (`POST /api/citas`, `GET /api/citas/disponibilidad/<id>`,
  `POST /api/citas/<id>/cancelar`, `POST /api/citas/<id>/reprogramar`),
  verificando tanto los casos exitosos como los códigos de error (404, 409).
- Todas las pruebas corren contra **SQLite en memoria** (`TestingConfig`), por
  lo que son rápidas y no requieren una base de datos externa.

## Resultado de la última ejecución

```
$ python -m pytest -v
tests/test_unit_citas_service.py .................. (14 pruebas)
tests/test_integration_citas_api.py ....... (7 pruebas)

21 passed in 0.73s
```

## Cómo ejecutarlas

```bash
pip install -r requirements.txt
pytest -v
```
