"""Reglas de validación compartidas entre formularios, servicios y comandos."""
import re

DNI_PATRON = r"^\d{7,8}$"
EMAIL_PATRON = r"^[^@\s]+@[^@\s]+\.[^@\s]+$"
TELEFONO_PATRON = r"^[0-9 +()\-]{6,20}$"
NOMBRE_PATRON = r"^[A-Za-zÁÉÍÓÚÜÑáéíóúüñ' \-]+$"
PASSWORD_MIN = 8


def normalizar_dni(valor):
    """Quita puntos, espacios y guiones: '12.345.678' -> '12345678'."""
    if valor is None:
        return None
    return re.sub(r"[.\s\-]", "", str(valor))


def dni_valido(dni) -> bool:
    return bool(dni) and re.fullmatch(DNI_PATRON, dni) is not None


def email_valido(email) -> bool:
    return bool(email) and re.fullmatch(EMAIL_PATRON, email) is not None


def limpiar(valor):
    """Filtro para formularios: quita espacios al principio y al final."""
    return valor.strip() if isinstance(valor, str) else valor
