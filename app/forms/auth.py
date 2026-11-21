"""Formularios de autenticación. Flask-WTF agrega el token CSRF a cada uno."""
from flask_wtf import FlaskForm
from wtforms import BooleanField, EmailField, PasswordField, StringField, TelField
from wtforms.validators import DataRequired, EqualTo, Length, Optional, Regexp

from app.utils.validadores import (
    DNI_PATRON, EMAIL_PATRON, NOMBRE_PATRON, PASSWORD_MIN, TELEFONO_PATRON,
    limpiar, normalizar_dni,
)

MSJ_DNI = "El DNI debe tener 7 u 8 dígitos."


class LoginForm(FlaskForm):
    dni = StringField(
        "DNI",
        filters=[normalizar_dni],
        validators=[DataRequired("Ingresá tu DNI."), Regexp(DNI_PATRON, message=MSJ_DNI)],
    )
    password = PasswordField("Contraseña", validators=[DataRequired("Ingresá tu contraseña.")])
    recordarme = BooleanField("Mantener la sesión iniciada")


class RegistroForm(FlaskForm):
    dni = StringField(
        "DNI",
        filters=[normalizar_dni],
        validators=[DataRequired("Ingresá tu DNI."), Regexp(DNI_PATRON, message=MSJ_DNI)],
    )
    nombre = StringField(
        "Nombre",
        filters=[limpiar],
        validators=[
            DataRequired("Ingresá tu nombre."),
            Length(2, 60, message="Entre 2 y 60 caracteres."),
            Regexp(NOMBRE_PATRON, message="Usá solo letras y espacios."),
        ],
    )
    apellido = StringField(
        "Apellido",
        filters=[limpiar],
        validators=[
            DataRequired("Ingresá tu apellido."),
            Length(2, 60, message="Entre 2 y 60 caracteres."),
            Regexp(NOMBRE_PATRON, message="Usá solo letras y espacios."),
        ],
    )
    email = EmailField(
        "Email",
        filters=[limpiar],
        validators=[
            DataRequired("Ingresá tu email."),
            Length(max=120),
            Regexp(EMAIL_PATRON, message="El email no es válido."),
        ],
    )
    telefono = TelField(
        "Teléfono (opcional)",
        filters=[limpiar],
        validators=[Optional(), Regexp(TELEFONO_PATRON, message="Usá solo números, espacios y guiones.")],
    )
    password = PasswordField(
        "Contraseña",
        validators=[
            DataRequired("Elegí una contraseña."),
            Length(PASSWORD_MIN, 128, message=f"Mínimo {PASSWORD_MIN} caracteres."),
        ],
    )
    confirmar = PasswordField(
        "Repetir contraseña",
        validators=[DataRequired("Repetí la contraseña."), EqualTo("password", "Las contraseñas no coinciden.")],
    )


class CambiarPasswordForm(FlaskForm):
    actual = PasswordField("Contraseña actual", validators=[DataRequired("Ingresá tu contraseña actual.")])
    nueva = PasswordField(
        "Contraseña nueva",
        validators=[
            DataRequired("Elegí una contraseña nueva."),
            Length(PASSWORD_MIN, 128, message=f"Mínimo {PASSWORD_MIN} caracteres."),
        ],
    )
    confirmar = PasswordField(
        "Repetir contraseña nueva",
        validators=[DataRequired("Repetí la contraseña nueva."), EqualTo("nueva", "Las contraseñas no coinciden.")],
    )
