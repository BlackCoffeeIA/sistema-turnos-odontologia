from flask import current_app
from flask_login import UserMixin
from werkzeug.security import check_password_hash, generate_password_hash

from app.extensions import db, login_manager
from app.models.base import OPCIONES_MYSQL
from app.utils.fechas import ahora

ROLES = ("admin", "recepcion", "profesional", "cliente")

NOMBRES_ROL = {
    "admin": "Administración",
    "recepcion": "Atención al cliente",
    "profesional": "Profesional",
    "cliente": "Paciente",
}


class Usuario(UserMixin, db.Model):
    """Persona del sistema. Se identifica por su DNI, sin ID autoincremental."""

    __tablename__ = "usuarios"
    __table_args__ = (
        # REGEXP solo existe en MySQL; en SQLite (tests) el DNI se valida en Python.
        db.CheckConstraint(
            "dni REGEXP '^[0-9]{7,8}$'", name="chk_usuarios_dni"
        ).ddl_if(dialect="mysql"),
        OPCIONES_MYSQL,
    )

    dni = db.Column(db.String(8), primary_key=True)
    nombre = db.Column(db.String(60), nullable=False)
    apellido = db.Column(db.String(60), nullable=False)
    email = db.Column(db.String(120), nullable=False, unique=True)
    telefono = db.Column(db.String(20))
    password_hash = db.Column(db.String(255), nullable=False)
    rol = db.Column(db.Enum(*ROLES, name="rol_usuario"), nullable=False)
    activo = db.Column(db.Boolean, nullable=False, default=True, server_default=db.text("1"))
    debe_cambiar_password = db.Column(
        db.Boolean, nullable=False, default=False, server_default=db.text("0")
    )
    fecha_creacion = db.Column(
        db.DateTime, nullable=False, default=ahora, server_default=db.func.current_timestamp()
    )

    profesional = db.relationship("Profesional", back_populates="usuario", uselist=False)
    turnos = db.relationship("Turno", back_populates="cliente", lazy="dynamic")

    # --- Flask-Login ---
    def get_id(self):
        return self.dni

    @property
    def is_active(self):
        return self.activo

    # --- Contraseñas (hash seguro de Werkzeug, nunca texto plano) ---
    def set_password(self, password: str) -> None:
        metodo = current_app.config.get("PASSWORD_HASH_METHOD", "scrypt")
        self.password_hash = generate_password_hash(password, method=metodo)

    def check_password(self, password: str) -> bool:
        return check_password_hash(self.password_hash, password)

    @property
    def nombre_completo(self) -> str:
        return f"{self.nombre} {self.apellido}"

    @property
    def nombre_rol(self) -> str:
        return NOMBRES_ROL[self.rol]

    def __repr__(self):
        return f"<Usuario {self.dni} ({self.rol})>"


@login_manager.user_loader
def cargar_usuario(dni):
    """Recupera al usuario de la sesión. Si fue desactivado, la sesión se corta."""
    usuario = db.session.get(Usuario, dni)
    return usuario if usuario is not None and usuario.activo else None
