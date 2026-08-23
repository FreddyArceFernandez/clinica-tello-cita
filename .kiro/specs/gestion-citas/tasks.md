# Tasks — Gestión de Citas Médicas (Clínica Tello Core)

Tareas de implementación derivadas de `requirements.md` y `design.md`, al
estilo de la lista de tareas que genera Kiro para guiar el desarrollo.
Stack: Python 3.12 + Flask + Flask-SQLAlchemy + Flask-Migrate.

- [ ] 1. Inicializar el proyecto Flask (estructura de carpetas, config para
      SQLite en desarrollo/tests y PostgreSQL en producción)
      _Requisitos: 1, 2, 3_
- [ ] 2. Modelar `Doctor`, `Paciente`, `Cita` con Flask-SQLAlchemy y
      generar migraciones con Flask-Migrate
      _Requisitos: 1, 2, 3_
- [ ] 3. Implementar hashing de contraseñas con bcrypt para usuarios del
      módulo (recepción, doctor)
      _Requisitos: 1, 2, 3_
- [ ] 4. Implementar caso de uso "Agendar cita" con validación de cruce de
      horario y del horario de atención del doctor
      _Requisitos: 1_
- [ ] 5. Implementar endpoint de consulta de disponibilidad de un doctor
      por fecha
      _Requisitos: 2_
- [ ] 6. Implementar "Cancelar cita" y "Reprogramar cita" reutilizando la
      validación de disponibilidad
      _Requisitos: 1, 3_
- [ ] 7. Escribir pruebas unitarias de las reglas de negocio con pytest,
      incluyendo pruebas basadas en propiedades con hypothesis para el
      cálculo de cruces de horario
      _Requisitos: 1, 2, 3_
- [ ] 8. Escribir pruebas de integración de los endpoints con el test
      client de Flask
      _Requisitos: 1, 2, 3_
- [ ] 9. Documentar el módulo en el README del repositorio
      _Requisitos: 1, 2, 3_
