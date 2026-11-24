"""Fecha y hora en la zona horaria de la clínica.

MySQL guarda DATETIME sin zona horaria, así que trabajamos con fechas "naive"
que siempre representan la hora local de Buenos Aires.
"""
from datetime import datetime
from zoneinfo import ZoneInfo

from flask import current_app, has_app_context

ZONA_POR_DEFECTO = "America/Argentina/Buenos_Aires"


def zona_horaria() -> ZoneInfo:
    nombre = ZONA_POR_DEFECTO
    if has_app_context():
        nombre = current_app.config.get("TIMEZONE", ZONA_POR_DEFECTO)
    return ZoneInfo(nombre)


def ahora() -> datetime:
    """Fecha y hora actual de la clínica, sin información de zona."""
    return datetime.now(zona_horaria()).replace(tzinfo=None)


def hoy():
    return ahora().date()


# Formatos en español sin depender del locale del sistema operativo.
_DIAS_CORTOS = ("lun", "mar", "mié", "jue", "vie", "sáb", "dom")
_DIAS_LARGOS = ("lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo")
_MESES = ("enero", "febrero", "marzo", "abril", "mayo", "junio", "julio",
          "agosto", "septiembre", "octubre", "noviembre", "diciembre")


def fecha_corta(fecha) -> str:
    """'jue 26/11'"""
    return f"{_DIAS_CORTOS[fecha.weekday()]} {fecha:%d/%m}"


def fecha_larga(fecha) -> str:
    """'jueves 26 de noviembre'"""
    return f"{_DIAS_LARGOS[fecha.weekday()]} {fecha.day} de {_MESES[fecha.month - 1]}"


def dia_semana(fecha) -> str:
    """'jueves'"""
    return _DIAS_LARGOS[fecha.weekday()]


def nombre_mes(fecha) -> str:
    """'noviembre'"""
    return _MESES[fecha.month - 1]


def hora(valor) -> str:
    """'09:30'"""
    return valor.strftime("%H:%M")
