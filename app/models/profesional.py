from app.extensions import db
from app.models.base import OPCIONES_MYSQL


class Profesional(db.Model):
    """Datos profesionales de un usuario con rol 'profesional'.

    Comparte la clave primaria con usuarios: el mismo DNI es PK y FK (relación 1 a 0..1).
    """

    __tablename__ = "profesionales"
    __table_args__ = (OPCIONES_MYSQL,)

    dni = db.Column(
        db.String(8),
        db.ForeignKey("usuarios.dni", ondelete="RESTRICT", onupdate="CASCADE"),
        primary_key=True,
    )
    especialidad = db.Column(db.String(80), nullable=False)
    descripcion = db.Column(db.Text)
    matricula_ficticia = db.Column(db.String(20), nullable=False, unique=True)
    foto_perfil = db.Column(db.String(255))

    usuario = db.relationship("Usuario", back_populates="profesional")
    horarios = db.relationship(
        "HorarioProfesional",
        back_populates="profesional",
        cascade="all, delete-orphan",
        order_by="[HorarioProfesional.dia_semana, HorarioProfesional.hora_inicio]",
    )
    turnos = db.relationship("Turno", back_populates="profesional", lazy="dynamic")

    def __repr__(self):
        return f"<Profesional {self.dni} - {self.especialidad}>"
