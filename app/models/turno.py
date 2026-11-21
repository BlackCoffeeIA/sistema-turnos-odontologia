import uuid

from app.extensions import db
from app.models.base import OPCIONES_MYSQL
from app.utils.fechas import ahora

ESTADOS = ("pendiente", "confirmado", "atendido", "cancelado")
# Solo estos estados ocupan el horario; un turno cancelado lo libera.
ESTADOS_ACTIVOS = ("pendiente", "confirmado")


def nuevo_uuid() -> str:
    return str(uuid.uuid4())


class Turno(db.Model):
    """Reserva de un paciente con un profesional para un servicio."""

    __tablename__ = "turnos"
    __table_args__ = (
        db.CheckConstraint("hora_fin > hora_inicio", name="chk_turnos_rango"),
        db.Index("idx_turnos_prof_fecha", "profesional_dni", "fecha"),
        db.Index("idx_turnos_cliente_fecha", "cliente_dni", "fecha"),
        OPCIONES_MYSQL,
    )

    id = db.Column(db.CHAR(36), primary_key=True, default=nuevo_uuid)
    cliente_dni = db.Column(
        db.String(8),
        db.ForeignKey("usuarios.dni", ondelete="RESTRICT", onupdate="CASCADE"),
        nullable=False,
    )
    profesional_dni = db.Column(
        db.String(8),
        db.ForeignKey("profesionales.dni", ondelete="RESTRICT", onupdate="CASCADE"),
        nullable=False,
    )
    servicio_id = db.Column(
        db.Integer,
        db.ForeignKey("servicios.id", ondelete="RESTRICT", onupdate="CASCADE"),
        nullable=False,
    )
    fecha = db.Column(db.Date, nullable=False)
    hora_inicio = db.Column(db.Time, nullable=False)
    hora_fin = db.Column(db.Time, nullable=False)
    estado = db.Column(
        db.Enum(*ESTADOS, name="estado_turno"),
        nullable=False,
        default="pendiente",
        server_default="pendiente",
    )
    fecha_creacion = db.Column(
        db.DateTime, nullable=False, default=ahora, server_default=db.func.current_timestamp()
    )

    cliente = db.relationship("Usuario", back_populates="turnos")
    profesional = db.relationship("Profesional", back_populates="turnos")
    servicio = db.relationship("Servicio", back_populates="turnos")

    @property
    def activo(self) -> bool:
        return self.estado in ESTADOS_ACTIVOS

    def __repr__(self):
        return f"<Turno {self.id} {self.fecha} {self.hora_inicio} {self.estado}>"
