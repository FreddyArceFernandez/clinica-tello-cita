from datetime import date, time, timedelta

import pytest
from hypothesis import given, strategies as st

from app.extensions import db
from app.services import citas_service
from app.services.citas_service import ReglaDeNegocioError, _hay_cruce


# ---------------------------------------------------------------------------
# Requisito 1 — Agendar cita
# ---------------------------------------------------------------------------

def test_agendar_cita_exitosa(app, doctor, paciente):
    cita = citas_service.agendar_cita(
        doctor_id=doctor.id,
        paciente_id=paciente.id,
        fecha=date(2026, 9, 1),
        hora_inicio=time(9, 0),
        hora_fin=time(9, 30),
        creado_por="recepcion1",
    )
    assert cita.id is not None
    assert cita.estado == "confirmada"


def test_agendar_cita_rechaza_cruce_de_horario(app, doctor, paciente):
    citas_service.agendar_cita(
        doctor_id=doctor.id, paciente_id=paciente.id, fecha=date(2026, 9, 1),
        hora_inicio=time(9, 0), hora_fin=time(9, 30), creado_por="recepcion1",
    )
    with pytest.raises(ReglaDeNegocioError):
        citas_service.agendar_cita(
            doctor_id=doctor.id, paciente_id=paciente.id, fecha=date(2026, 9, 1),
            hora_inicio=time(9, 15), hora_fin=time(9, 45), creado_por="recepcion2",
        )


def test_agendar_cita_permite_horarios_consecutivos_sin_cruce(app, doctor, paciente):
    citas_service.agendar_cita(
        doctor_id=doctor.id, paciente_id=paciente.id, fecha=date(2026, 9, 1),
        hora_inicio=time(9, 0), hora_fin=time(9, 30), creado_por="recepcion1",
    )
    # Empieza justo cuando termina la anterior: no debería cruzar.
    cita2 = citas_service.agendar_cita(
        doctor_id=doctor.id, paciente_id=paciente.id, fecha=date(2026, 9, 1),
        hora_inicio=time(9, 30), hora_fin=time(10, 0), creado_por="recepcion1",
    )
    assert cita2.id is not None


def test_agendar_cita_rechaza_fuera_de_horario_de_atencion(app, doctor, paciente):
    with pytest.raises(ReglaDeNegocioError):
        citas_service.agendar_cita(
            doctor_id=doctor.id, paciente_id=paciente.id, fecha=date(2026, 9, 1),
            hora_inicio=time(7, 0), hora_fin=time(7, 30), creado_por="recepcion1",
        )


def test_agendar_cita_doctor_inexistente(app, paciente):
    with pytest.raises(ReglaDeNegocioError):
        citas_service.agendar_cita(
            doctor_id=999, paciente_id=paciente.id, fecha=date(2026, 9, 1),
            hora_inicio=time(9, 0), hora_fin=time(9, 30), creado_por="recepcion1",
        )


# ---------------------------------------------------------------------------
# Requisito 2 — Disponibilidad
# ---------------------------------------------------------------------------

def test_disponibilidad_incluye_citas_ocupadas(app, doctor, paciente):
    citas_service.agendar_cita(
        doctor_id=doctor.id, paciente_id=paciente.id, fecha=date(2026, 9, 1),
        hora_inicio=time(9, 0), hora_fin=time(9, 30), creado_por="recepcion1",
    )
    data = citas_service.disponibilidad_doctor(doctor.id, date(2026, 9, 1))
    assert len(data["ocupados"]) == 1
    assert data["ocupados"][0]["hora_inicio"] == "09:00:00"


def test_disponibilidad_doctor_inexistente(app):
    with pytest.raises(ReglaDeNegocioError):
        citas_service.disponibilidad_doctor(999, date(2026, 9, 1))


# ---------------------------------------------------------------------------
# Requisito 3 — Cancelar / reprogramar
# ---------------------------------------------------------------------------

def test_cancelar_cita_libera_horario(app, doctor, paciente):
    cita = citas_service.agendar_cita(
        doctor_id=doctor.id, paciente_id=paciente.id, fecha=date(2026, 9, 1),
        hora_inicio=time(9, 0), hora_fin=time(9, 30), creado_por="recepcion1",
    )
    citas_service.cancelar_cita(cita.id)

    # Al estar cancelada, ese mismo horario ya debería poder reutilizarse.
    nueva = citas_service.agendar_cita(
        doctor_id=doctor.id, paciente_id=paciente.id, fecha=date(2026, 9, 1),
        hora_inicio=time(9, 0), hora_fin=time(9, 30), creado_por="recepcion2",
    )
    assert nueva.id is not None


def test_cancelar_cita_ya_cancelada_falla(app, doctor, paciente):
    cita = citas_service.agendar_cita(
        doctor_id=doctor.id, paciente_id=paciente.id, fecha=date(2026, 9, 1),
        hora_inicio=time(9, 0), hora_fin=time(9, 30), creado_por="recepcion1",
    )
    citas_service.cancelar_cita(cita.id)
    with pytest.raises(ReglaDeNegocioError):
        citas_service.cancelar_cita(cita.id)


def test_reprogramar_cita_exitosa(app, doctor, paciente):
    cita = citas_service.agendar_cita(
        doctor_id=doctor.id, paciente_id=paciente.id, fecha=date(2026, 9, 1),
        hora_inicio=time(9, 0), hora_fin=time(9, 30), creado_por="recepcion1",
    )
    actualizada = citas_service.reprogramar_cita(
        cita.id, date(2026, 9, 2), time(10, 0), time(10, 30)
    )
    assert actualizada.fecha == date(2026, 9, 2)
    assert actualizada.estado == "reprogramada"


def test_reprogramar_cita_rechaza_cruce_en_nuevo_horario(app, doctor, paciente):
    cita1 = citas_service.agendar_cita(
        doctor_id=doctor.id, paciente_id=paciente.id, fecha=date(2026, 9, 1),
        hora_inicio=time(9, 0), hora_fin=time(9, 30), creado_por="recepcion1",
    )
    citas_service.agendar_cita(
        doctor_id=doctor.id, paciente_id=paciente.id, fecha=date(2026, 9, 1),
        hora_inicio=time(10, 0), hora_fin=time(10, 30), creado_por="recepcion1",
    )
    with pytest.raises(ReglaDeNegocioError):
        citas_service.reprogramar_cita(cita1.id, date(2026, 9, 1), time(10, 15), time(10, 45))


# ---------------------------------------------------------------------------
# Pruebas basadas en propiedades (hypothesis) sobre la detección de cruces
# ---------------------------------------------------------------------------

horas = st.integers(min_value=0, max_value=23)
minutos = st.integers(min_value=0, max_value=59)


@st.composite
def intervalo(draw):
    h1, m1 = draw(horas), draw(minutos)
    inicio = time(h1, m1)
    # Duración entre 1 y 120 minutos, para asegurar fin > inicio dentro del día.
    duracion = draw(st.integers(min_value=1, max_value=120))
    total_min = h1 * 60 + m1 + duracion
    total_min = min(total_min, 23 * 60 + 59)
    fin = time(total_min // 60, total_min % 60)
    return inicio, fin


@given(intervalo())
def test_propiedad_intervalo_no_se_cruza_consigo_mismo_con_borde_exacto(intervalo_a):
    """Un intervalo [a, b) nunca se cruza con otro que empieza exactamente en b."""
    inicio, fin = intervalo_a
    assert _hay_cruce(inicio, fin, fin, fin) is False


@given(intervalo(), intervalo())
def test_propiedad_cruce_es_simetrico(intervalo_a, intervalo_b):
    """Si A se cruza con B, entonces B se cruza con A (la relación es simétrica)."""
    (ia, fa) = intervalo_a
    (ib, fb) = intervalo_b
    assert _hay_cruce(ia, fa, ib, fb) == _hay_cruce(ib, fb, ia, fa)


@given(intervalo())
def test_propiedad_intervalo_se_cruza_consigo_mismo(intervalo_a):
    """Todo intervalo válido (inicio < fin) se cruza consigo mismo."""
    inicio, fin = intervalo_a
    assert _hay_cruce(inicio, fin, inicio, fin) is True
