"""Formularios de turnos, servicios y franjas horarias."""
from flask_wtf import FlaskForm
from wtforms import DateField, SelectField, StringField, TextAreaField, TimeField
from wtforms.fields.choices import SelectChoice
from wtforms.validators import DataRequired, Length, Optional, Regexp

from app.models import DIAS_SEMANA
from app.utils.validadores import DNI_PATRON, limpiar, normalizar_dni

HORA_PATRON = r"^\d{2}:\d{2}$"


def opciones(pares):
    """Convierte pares (valor, texto) en opciones de un SelectField."""
    return [SelectChoice(valor, texto) for valor, texto in pares]


class NuevoTurnoForm(FlaskForm):
    # Solo lo completa el personal o el profesional; para un paciente se usa su propio DNI.
    cliente_dni = StringField(
        "DNI del paciente",
        filters=[normalizar_dni],
        validators=[Optional(), Regexp(DNI_PATRON, message="El DNI debe tener 7 u 8 dígitos.")],
    )
    profesional_dni = SelectField("Profesional", validators=[DataRequired("Elegí un profesional.")])
    servicio_id = SelectField("Servicio", coerce=int, validators=[DataRequired("Elegí un servicio.")])
    fecha = DateField("Fecha", validators=[DataRequired("Elegí una fecha.")])
    hora = StringField(
        "Horario",
        validators=[DataRequired("Elegí un horario disponible."), Regexp(HORA_PATRON, message="Horario inválido.")],
    )


class ReprogramarForm(FlaskForm):
    fecha = DateField("Nueva fecha", validators=[DataRequired("Elegí una fecha.")])
    hora = StringField(
        "Nuevo horario",
        validators=[DataRequired("Elegí un horario disponible."), Regexp(HORA_PATRON, message="Horario inválido.")],
    )


class ServicioForm(FlaskForm):
    nombre = StringField(
        "Nombre",
        filters=[limpiar],
        validators=[DataRequired("Ingresá un nombre."), Length(2, 80, message="Entre 2 y 80 caracteres.")],
    )
    descripcion = TextAreaField("Descripción", filters=[limpiar], validators=[Optional(), Length(max=500)])
    duracion_minutos = SelectField(
        "Duración", coerce=int, choices=opciones([(30, "30 minutos"), (60, "60 minutos"), (90, "90 minutos")])
    )


class FranjaForm(FlaskForm):
    dia_semana = SelectField("Día", coerce=int, choices=opciones(enumerate(DIAS_SEMANA)))
    hora_inicio = TimeField("Desde", validators=[DataRequired("Indicá la hora de inicio.")])
    hora_fin = TimeField("Hasta", validators=[DataRequired("Indicá la hora de fin.")])
