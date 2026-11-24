"""Configuración de la aplicación. Los valores sensibles se leen del archivo .env."""
import os

from dotenv import load_dotenv

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
load_dotenv(os.path.join(BASE_DIR, ".env"))

CLAVE_INSEGURA = "dev-clave-insegura"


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


class TestConfig(Config):
    """Configuración para pytest: base SQLite en memoria y CSRF desactivado."""

    TESTING = True
    SECRET_KEY = "clave-de-pruebas"
    SQLALCHEMY_DATABASE_URI = "sqlite://"
    SQLALCHEMY_ENGINE_OPTIONS = {}
    WTF_CSRF_ENABLED = False
    # Hash rápido solo para que los tests no tarden; la app real usa scrypt.
    PASSWORD_HASH_METHOD = "pbkdf2:sha256:1000"
