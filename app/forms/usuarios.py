"""Formularios de gestión de cuentas (personal) y de datos propios."""
from flask_wtf import FlaskForm
from wtforms import EmailField, SelectField, StringField, TelField, TextAreaField
from wtforms.validators import DataRequired, Length, Optional, Regexp

from app.forms.auth import MSJ_DNI
from app.utils.validadores import (
    DNI_PATRON, EMAIL_PATRON, NOMBRE_PATRON, TELEFONO_PATRON, limpiar, normalizar_dni,
)


def _nombre(etiqueta):
    return StringField(
        etiqueta,
        filters=[limpiar],
        validators=[
            DataRequired(f"Ingresá el {etiqueta.lower()}."),
            Length(2, 60, message="Entre 2 y 60 caracteres."),
            Regexp(NOMBRE_PATRON, message="Usá solo letras y espacios."),
        ],
    )


def _email():
    return EmailField(
        "Email",
        filters=[limpiar],
        validators=[
            DataRequired("Ingresá el email."),
            Length(max=120),
            Regexp(EMAIL_PATRON, message="El email no es válido."),
        ],
    )


def _telefono():
    return TelField(
        "Teléfono (opcional)",
        filters=[limpiar],
        validators=[Optional(), Regexp(TELEFONO_PATRON, message="Usá solo números, espacios y guiones.")],
    )


class DatosForm(FlaskForm):
    """Edición de una cuenta por el personal. El DNI y el rol no se cambian."""
    nombre = _nombre("Nombre")
    apellido = _nombre("Apellido")
    email = _email()
    telefono = _telefono()
    # Solo se usan si la cuenta es de un profesional (y edita el admin).
    especialidad = StringField("Especialidad", filters=[limpiar], validators=[Optional(), Length(max=80)])
    descripcion = TextAreaField("Presentación", filters=[limpiar], validators=[Optional(), Length(max=500)])


class CuentaForm(DatosForm):
    """Alta de una cuenta por el personal (contraseña temporal automática)."""
    dni = StringField(
        "DNI",
        filters=[normalizar_dni],
        validators=[DataRequired("Ingresá el DNI."), Regexp(DNI_PATRON, message=MSJ_DNI)],
    )
    rol = SelectField("Rol", validators=[DataRequired("Elegí un rol.")])
    matricula_ficticia = StringField("Matrícula", filters=[limpiar], validators=[Optional(), Length(max=20)])


class ContactoForm(FlaskForm):
    """Datos de contacto propios."""
    email = _email()
    telefono = _telefono()
