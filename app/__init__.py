"""Fábrica de la aplicación Flask."""
from flask import Flask, redirect, render_template, request, url_for
from flask_login import current_user

from flask_wtf.csrf import CSRFError

from config import CLAVES_DE_EJEMPLO, Config
from app.extensions import csrf, db, login_manager
from app.utils.decoradores import url_dashboard
from app.utils.seguridad import LimitadorIntentos, agregar_cabeceras

# Rutas accesibles mientras el usuario tiene una contraseña temporal.
_PERMITIDAS_CON_PASSWORD_TEMPORAL = {"auth.cambiar_password", "auth.logout", "static"}


def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    clave = app.config.get("SECRET_KEY") or ""
    if not app.testing and (clave in CLAVES_DE_EJEMPLO or len(clave) < 32):
        if not app.debug:
            # Con una clave conocida cualquiera podría falsificar sesiones: no se arranca.
            raise RuntimeError(
                "SECRET_KEY insegura. Generá una con "
                "python -c \"import secrets; print(secrets.token_hex(32))\" y ponela en .env."
            )
        app.logger.warning("SECRET_KEY de ejemplo: sirve solo en modo desarrollo. Definila en .env.")

    app.extensions["limitador_login"] = LimitadorIntentos(
        max_por_dni=app.config["LOGIN_MAX_POR_DNI"],
        max_por_ip=app.config["LOGIN_MAX_POR_IP"],
        ventana_segundos=app.config["LOGIN_VENTANA_SEGUNDOS"],
    )

    db.init_app(app)
    csrf.init_app(app)
    login_manager.init_app(app)
    login_manager.login_view = "auth.login"
    login_manager.login_message = "Iniciá sesión para continuar."
    login_manager.login_message_category = "aviso"
    login_manager.session_protection = "strong"

    from app import models  # noqa: F401  (registra las tablas)
    from app.routes import admin_agenda, auth, publico, turnos, usuarios  # noqa: F401
    from app.routes.paneles import BLUEPRINTS
    from app.services.turnos_service import acciones_permitidas

    app.register_blueprint(publico.bp)
    app.register_blueprint(auth.bp)
    app.register_blueprint(turnos.bp)
    app.register_blueprint(turnos.api_bp)
    app.register_blueprint(usuarios.bp)
    for bp in BLUEPRINTS:  # admin_agenda agrega sus rutas a admin_bp antes de registrarlo
        app.register_blueprint(bp)

    from app.cli import registrar_comandos
    registrar_comandos(app)

    app.jinja_env.globals["url_dashboard"] = url_dashboard
    app.jinja_env.globals["acciones_permitidas"] = acciones_permitidas
    from app.utils.fechas import dia_semana, fecha_corta, fecha_larga, hora, hoy, nombre_mes
    app.jinja_env.filters.update(
        fecha_corta=fecha_corta, fecha_larga=fecha_larga, hora=hora,
        dia_semana=dia_semana, nombre_mes=nombre_mes,
    )
    app.jinja_env.globals["hoy"] = hoy

    @app.before_request
    def forzar_cambio_de_password():
        if (
            current_user.is_authenticated
            and current_user.debe_cambiar_password
            and request.endpoint not in _PERMITIDAS_CON_PASSWORD_TEMPORAL
        ):
            return redirect(url_for("auth.cambiar_password"))
        return None

    @app.after_request
    def cabeceras_de_seguridad(respuesta):
        return agregar_cabeceras(respuesta, https=app.config["USAR_HTTPS"])

    @app.errorhandler(CSRFError)
    def csrf_invalido(_error):
        # Formulario vencido o enviado desde otro sitio: no se procesa.
        return render_template("errores/400.html"), 400

    @app.errorhandler(413)
    def demasiado_grande(_error):
        return render_template("errores/400.html"), 413

    @app.errorhandler(500)
    def error_interno(_error):
        db.session.rollback()
        return render_template("errores/500.html"), 500

    @app.errorhandler(403)
    def prohibido(_error):
        return render_template("errores/403.html"), 403

    @app.errorhandler(404)
    def no_encontrado(_error):
        return render_template("errores/404.html"), 404

    return app
