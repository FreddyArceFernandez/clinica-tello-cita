# Tasks — Gestión de Citas Médicas (Clínica Tello Core)

Tareas de implementación derivadas de `requirements.md` y `design.md`, al
estilo de la lista de tareas que genera Kiro para guiar el desarrollo.
Stack: Python 3.12 + Flask + Flask-SQLAlchemy + Flask-Migrate.

- [x] 1. Inicializar el proyecto Flask (estructura de carpetas, config para
      SQLite en desarrollo/tests y PostgreSQL en producción)
      _Requisitos: 1, 2, 3_
- [x] 2. Modelar `Doctor`, `Paciente`, `Cita` con Flask-SQLAlchemy
      _Requisitos: 1, 2, 3_
- [x] 3. Implementar caso de uso "Agendar cita" con validación de cruce de
      horario y del horario de atención del doctor
      _Requisitos: 1_
- [x] 4. Implementar endpoint de consulta de disponibilidad de un doctor
      por fecha
      _Requisitos: 2_
- [x] 5. Implementar "Cancelar cita" y "Reprogramar cita" reutilizando la
      validación de disponibilidad
      _Requisitos: 1, 3_
- [x] 6. Escribir pruebas unitarias de las reglas de negocio con pytest,
      incluyendo pruebas basadas en propiedades con hypothesis para el
      cálculo de cruces de horario
      _Requisitos: 1, 2, 3_
- [x] 7. Escribir pruebas de integración de los endpoints con el test
      client de Flask
      _Requisitos: 1, 2, 3_
- [x] 8. Documentar el módulo (README, arquitectura, testing) en el
      repositorio
      _Requisitos: 1, 2, 3_

> Nota: la generación de migraciones con Flask-Migrate y el hashing de
> contraseñas con bcrypt se planearon originalmente en `design.md`, pero
> quedan fuera de alcance de esta iteración (ver "Fuera de alcance de
> este módulo" en `design.md`); Flask-Migrate se mantiene inicializado
> en `app/extensions.py` para cuando el módulo defina su primer modelo
> con cambios de esquema versionados.
