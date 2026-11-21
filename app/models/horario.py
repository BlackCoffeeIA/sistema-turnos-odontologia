from app.extensions import db
from app.models.base import OPCIONES_MYSQL

# Igual que date.weekday() de Python: 0 = lunes ... 6 = domingo.
DIAS_SEMANA = ("Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado", "Domingo")


class HorarioProfesional(db.Model):
    """Franja semanal de atención. Un profesional puede tener varias por día."""

    __tablename__ = "horarios_profesionales"
    __table_args__ = (
        db.CheckConstraint("dia_semana BETWEEN 0 AND 6", name="chk_horarios_dia"),
        db.CheckConstraint("hora_fin > hora_inicio", name="chk_horarios_rango"),
        db.Index("idx_horarios_prof_dia", "profesional_dni", "dia_semana"),
        OPCIONES_MYSQL,
    )

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    profesional_dni = db.Column(
        db.String(8),
        db.ForeignKey("profesionales.dni", ondelete="CASCADE", onupdate="CASCADE"),
        nullable=False,
    )
    dia_semana = db.Column(db.SmallInteger, nullable=False)
    hora_inicio = db.Column(db.Time, nullable=False)
    hora_fin = db.Column(db.Time, nullable=False)

    profesional = db.relationship("Profesional", back_populates="horarios")

    @property
    def nombre_dia(self) -> str:
        return DIAS_SEMANA[self.dia_semana]

    def __repr__(self):
        return f"<Horario {self.profesional_dni} {self.nombre_dia} {self.hora_inicio}-{self.hora_fin}>"
