from datetime import datetime, date, time, timezone

from app.extensions import db


class Doctor(db.Model):
    __tablename__ = "doctores"

    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(120), nullable=False)
    hora_inicio = db.Column(db.Time, nullable=False, default=time(8, 0))
    hora_fin = db.Column(db.Time, nullable=False, default=time(17, 0))

    citas = db.relationship("Cita", back_populates="doctor")


class Paciente(db.Model):
    __tablename__ = "pacientes"

    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(120), nullable=False)
    documento = db.Column(db.String(30), unique=True, nullable=False)

    citas = db.relationship("Cita", back_populates="paciente")


class EstadoCita:
    CONFIRMADA = "confirmada"
    CANCELADA = "cancelada"
    REPROGRAMADA = "reprogramada"


class Cita(db.Model):
    __tablename__ = "citas"

    id = db.Column(db.Integer, primary_key=True)
    doctor_id = db.Column(db.Integer, db.ForeignKey("doctores.id"), nullable=False)
    paciente_id = db.Column(db.Integer, db.ForeignKey("pacientes.id"), nullable=False)
    fecha = db.Column(db.Date, nullable=False)
    hora_inicio = db.Column(db.Time, nullable=False)
    hora_fin = db.Column(db.Time, nullable=False)
    estado = db.Column(db.String(20), nullable=False, default=EstadoCita.CONFIRMADA)
    creado_por = db.Column(db.String(120), nullable=False)
    creado_en = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    doctor = db.relationship("Doctor", back_populates="citas")
    paciente = db.relationship("Paciente", back_populates="citas")

    def to_dict(self):
        return {
            "id": self.id,
            "doctor_id": self.doctor_id,
            "paciente_id": self.paciente_id,
            "fecha": self.fecha.isoformat(),
            "hora_inicio": self.hora_inicio.isoformat(),
            "hora_fin": self.hora_fin.isoformat(),
            "estado": self.estado,
        }
