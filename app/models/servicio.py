from app.extensions import db
from app.models.base import OPCIONES_MYSQL

DURACIONES_PERMITIDAS = (30, 60, 90)


class Servicio(db.Model):
    """Prestación odontológica. Dura uno, dos o tres bloques de 30 minutos."""

    __tablename__ = "servicios"
    __table_args__ = (
        db.CheckConstraint(
            "duracion_minutos IN (30, 60, 90)", name="chk_servicios_duracion"
        ),
        OPCIONES_MYSQL,
    )

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    nombre = db.Column(db.String(80), nullable=False, unique=True)
    descripcion = db.Column(db.Text)
    duracion_minutos = db.Column(
        db.SmallInteger, nullable=False, default=30, server_default=db.text("30")
    )
    activo = db.Column(db.Boolean, nullable=False, default=True, server_default=db.text("1"))

    turnos = db.relationship("Turno", back_populates="servicio", lazy="dynamic")

    def __repr__(self):
        return f"<Servicio {self.id} - {self.nombre}>"
