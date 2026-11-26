"""Reglas de validación compartidas entre formularios, servicios y comandos."""
import re

DNI_PATRON = r"^\d{7,8}$"
EMAIL_PATRON = r"^[^@\s]+@[^@\s]+\.[^@\s]+$"
TELEFONO_PATRON = r"^[0-9 +()\-]{6,20}$"
NOMBRE_PATRON = r"^[A-Za-zÁÉÍÓÚÜÑáéíóúüñ' \-]+$"
PASSWORD_MIN = 8
PASSWORD_MAX = 128

# Las más usadas en filtraciones (en minúsculas). Quien ataca las prueba primero.
PASSWORDS_COMUNES = {
    "12345678", "123456789", "1234567890", "password", "password1", "contraseña",
    "qwerty123", "abc12345", "11111111", "00000000", "iloveyou", "sonrisa1",
    "admin123", "clave123", "asdf1234", "qwertyuiop", "dentista1", "odontologia1",
}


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


def problema_password(password, dni=None):
    """Devuelve el motivo por el que la contraseña es débil, o None si sirve."""
    password = password or ""
    if len(password) < PASSWORD_MIN:
        return f"La contraseña debe tener al menos {PASSWORD_MIN} caracteres."
    if len(password) > PASSWORD_MAX:
        return f"La contraseña puede tener como máximo {PASSWORD_MAX} caracteres."
    if not re.search(r"[A-Za-zÁÉÍÓÚÜÑáéíóúüñ]", password) or not re.search(r"\d", password):
        return "La contraseña tiene que combinar letras y números."
    if password.lower() in PASSWORDS_COMUNES:
        return "Esa contraseña es demasiado común. Elegí otra."
    if dni and normalizar_dni(dni) in password:
        return "La contraseña no puede contener tu DNI."
    return None
