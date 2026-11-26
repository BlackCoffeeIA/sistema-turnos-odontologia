"""Configuración de la aplicación. Los valores sensibles se leen del archivo .env."""
import os

from dotenv import load_dotenv

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
load_dotenv(os.path.join(BASE_DIR, ".env"))

CLAVE_INSEGURA = "dev-clave-insegura"
# Valores de ejemplo que nunca deben usarse fuera del modo desarrollo.
CLAVES_DE_EJEMPLO = {CLAVE_INSEGURA, "cambiar-esta-clave", ""}


def _activado(nombre):
    return os.environ.get(nombre, "").strip().lower() in ("1", "true", "si", "sí", "yes")


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY") or CLAVE_INSEGURA

    SQLALCHEMY_DATABASE_URI = os.environ.get(
        "DATABASE_URL",
        "mysql+pymysql://root:@localhost:3306/sonrisa_dental?charset=utf8mb4",
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    # pool_pre_ping evita errores cuando MySQL cierra conexiones inactivas.
    SQLALCHEMY_ENGINE_OPTIONS = {"pool_pre_ping": True, "pool_recycle": 280}

    TIMEZONE = os.environ.get("TIMEZONE", "America/Argentina/Buenos_Aires")

    # Cookies de sesión: no accesibles desde JavaScript y sin envío entre sitios.
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    REMEMBER_COOKIE_HTTPONLY = True
    REMEMBER_COOKIE_SAMESITE = "Lax"
    # Con HTTPS (USAR_HTTPS=1 en .env) las cookies solo viajan cifradas y se envía HSTS.
    USAR_HTTPS = _activado("USAR_HTTPS")
    SESSION_COOKIE_SECURE = USAR_HTTPS
    REMEMBER_COOKIE_SECURE = USAR_HTTPS

    # La app no recibe archivos: ninguna petición necesita más de 1 MB.
    MAX_CONTENT_LENGTH = 1024 * 1024

    # Límite de logins fallidos (ver app/utils/seguridad.py).
    LOGIN_MAX_POR_DNI = 5
    LOGIN_MAX_POR_IP = 20
    LOGIN_VENTANA_SEGUNDOS = 15 * 60


class TestConfig(Config):
    """Configuración para pytest: base SQLite en memoria y CSRF desactivado."""

    TESTING = True
    SECRET_KEY = "clave-de-pruebas"
    SQLALCHEMY_DATABASE_URI = "sqlite://"
    SQLALCHEMY_ENGINE_OPTIONS = {}
    WTF_CSRF_ENABLED = False
    # Hash rápido solo para que los tests no tarden; la app real usa scrypt.
    PASSWORD_HASH_METHOD = "pbkdf2:sha256:1000"
