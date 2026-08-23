from datetime import datetime

from flask import Blueprint, jsonify, request

from app.services import citas_service
from app.services.citas_service import ReglaDeNegocioError

bp = Blueprint("citas", __name__, url_prefix="/api/citas")


def _parse_time(value: str):
    return datetime.strptime(value, "%H:%M").time()


def _parse_date(value: str):
    return datetime.strptime(value, "%Y-%m-%d").date()


@bp.post("")
def agendar():
    data = request.get_json(force=True)
    try:
        cita = citas_service.agendar_cita(
            doctor_id=data["doctor_id"],
            paciente_id=data["paciente_id"],
            fecha=_parse_date(data["fecha"]),
            hora_inicio=_parse_time(data["hora_inicio"]),
            hora_fin=_parse_time(data["hora_fin"]),
            creado_por=data.get("creado_por", "recepcion"),
        )
    except ReglaDeNegocioError as exc:
        return jsonify({"error": str(exc)}), 409
    return jsonify(cita.to_dict()), 201


@bp.get("/disponibilidad/<int:doctor_id>")
def disponibilidad(doctor_id):
    fecha = _parse_date(request.args["fecha"])
    try:
        data = citas_service.disponibilidad_doctor(doctor_id, fecha)
    except ReglaDeNegocioError as exc:
        return jsonify({"error": str(exc)}), 404
    return jsonify(data), 200


@bp.post("/<int:cita_id>/cancelar")
def cancelar(cita_id):
    try:
        cita = citas_service.cancelar_cita(cita_id)
    except ReglaDeNegocioError as exc:
        status = 404 if "no encontrada" in str(exc) else 409
        return jsonify({"error": str(exc)}), status
    return jsonify(cita.to_dict()), 200


@bp.post("/<int:cita_id>/reprogramar")
def reprogramar(cita_id):
    data = request.get_json(force=True)
    try:
        cita = citas_service.reprogramar_cita(
            cita_id=cita_id,
            nueva_fecha=_parse_date(data["fecha"]),
            nueva_hora_inicio=_parse_time(data["hora_inicio"]),
            nueva_hora_fin=_parse_time(data["hora_fin"]),
        )
    except ReglaDeNegocioError as exc:
        status = 404 if "no encontrada" in str(exc) else 409
        return jsonify({"error": str(exc)}), status
    return jsonify(cita.to_dict()), 200
