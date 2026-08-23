"""Casos de uso del módulo de citas.

Esta capa contiene las reglas de negocio (Requisitos 1, 2 y 3) sin depender
de Flask ni de la capa HTTP, para que puedan probarse de forma unitaria.
"""
from datetime import date, time

from app.extensions import db
from app.models import Cita, Doctor, Paciente, EstadoCita


class ReglaDeNegocioError(Exception):
    """Error de validación de una regla de negocio del módulo de citas."""


def _hay_cruce(hora_inicio_a: time, hora_fin_a: time, hora_inicio_b: time, hora_fin_b: time) -> bool:
    """True si el intervalo [hora_inicio_a, hora_fin_a) se cruza con
    [hora_inicio_b, hora_fin_b)."""
    return hora_inicio_a < hora_fin_b and hora_inicio_b < hora_fin_a


def _citas_activas_del_doctor(doctor_id: int, fecha: date, excluir_cita_id: int | None = None):
    query = Cita.query.filter_by(
        doctor_id=doctor_id, fecha=fecha, estado=EstadoCita.CONFIRMADA
    )
    if excluir_cita_id is not None:
        query = query.filter(Cita.id != excluir_cita_id)
    return query.all()


def _validar_dentro_de_horario(doctor: Doctor, hora_inicio: time, hora_fin: time):
    if hora_inicio < doctor.hora_inicio or hora_fin > doctor.hora_fin:
        raise ReglaDeNegocioError(
            "El horario solicitado está fuera del horario de atención del doctor"
        )


def _validar_sin_cruce(doctor_id: int, fecha: date, hora_inicio: time, hora_fin: time,
                        excluir_cita_id: int | None = None):
    for cita in _citas_activas_del_doctor(doctor_id, fecha, excluir_cita_id):
        if _hay_cruce(hora_inicio, hora_fin, cita.hora_inicio, cita.hora_fin):
            raise ReglaDeNegocioError("El doctor ya tiene una cita en ese horario")


def agendar_cita(doctor_id: int, paciente_id: int, fecha: date, hora_inicio: time,
                  hora_fin: time, creado_por: str) -> Cita:
    """Requisito 1: agendar cita médica."""
    doctor = db.session.get(Doctor, doctor_id)
    if doctor is None:
        raise ReglaDeNegocioError("Doctor no encontrado")
    paciente = db.session.get(Paciente, paciente_id)
    if paciente is None:
        raise ReglaDeNegocioError("Paciente no encontrado")
    if hora_inicio >= hora_fin:
        raise ReglaDeNegocioError("La hora de inicio debe ser anterior a la hora de fin")

    _validar_dentro_de_horario(doctor, hora_inicio, hora_fin)
    _validar_sin_cruce(doctor_id, fecha, hora_inicio, hora_fin)

    cita = Cita(
        doctor_id=doctor_id,
        paciente_id=paciente_id,
        fecha=fecha,
        hora_inicio=hora_inicio,
        hora_fin=hora_fin,
        estado=EstadoCita.CONFIRMADA,
        creado_por=creado_por,
    )
    db.session.add(cita)
    db.session.commit()
    return cita


def disponibilidad_doctor(doctor_id: int, fecha: date) -> dict:
    """Requisito 2: consultar disponibilidad del doctor en una fecha."""
    doctor = db.session.get(Doctor, doctor_id)
    if doctor is None:
        raise ReglaDeNegocioError("Doctor no encontrado")

    ocupados = [
        {"hora_inicio": c.hora_inicio.isoformat(), "hora_fin": c.hora_fin.isoformat()}
        for c in _citas_activas_del_doctor(doctor_id, fecha)
    ]
    return {
        "doctor_id": doctor_id,
        "fecha": fecha.isoformat(),
        "horario_atencion": {
            "hora_inicio": doctor.hora_inicio.isoformat(),
            "hora_fin": doctor.hora_fin.isoformat(),
        },
        "ocupados": ocupados,
    }


def cancelar_cita(cita_id: int) -> Cita:
    """Requisito 3: cancelar una cita confirmada."""
    cita = db.session.get(Cita, cita_id)
    if cita is None:
        raise ReglaDeNegocioError("Cita no encontrada")
    if cita.estado == EstadoCita.CANCELADA:
        raise ReglaDeNegocioError("La cita ya está cancelada")

    cita.estado = EstadoCita.CANCELADA
    db.session.commit()
    return cita


def reprogramar_cita(cita_id: int, nueva_fecha: date, nueva_hora_inicio: time,
                      nueva_hora_fin: time) -> Cita:
    """Requisito 3: reprogramar una cita a un nuevo horario."""
    cita = db.session.get(Cita, cita_id)
    if cita is None:
        raise ReglaDeNegocioError("Cita no encontrada")
    if cita.estado == EstadoCita.CANCELADA:
        raise ReglaDeNegocioError("No se puede reprogramar una cita cancelada")
    if nueva_hora_inicio >= nueva_hora_fin:
        raise ReglaDeNegocioError("La hora de inicio debe ser anterior a la hora de fin")

    doctor = db.session.get(Doctor, cita.doctor_id)
    _validar_dentro_de_horario(doctor, nueva_hora_inicio, nueva_hora_fin)
    _validar_sin_cruce(cita.doctor_id, nueva_fecha, nueva_hora_inicio, nueva_hora_fin,
                        excluir_cita_id=cita.id)

    cita.fecha = nueva_fecha
    cita.hora_inicio = nueva_hora_inicio
    cita.hora_fin = nueva_hora_fin
    cita.estado = EstadoCita.REPROGRAMADA
    db.session.commit()
    return cita
