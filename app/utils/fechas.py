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
