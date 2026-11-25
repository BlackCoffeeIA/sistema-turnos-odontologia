"""Fábrica de la aplicación Flask."""
from flask import Flask, redirect, render_template, request, url_for
from flask_login import current_user

from config import CLAVE_INSEGURA, Config
from app.extensions import csrf, db, login_manager
from app.utils.decoradores import url_dashboard

# Rutas accesibles mientras el usuario tiene una contraseña temporal.
_PERMITIDAS_CON_PASSWORD_TEMPORAL = {"auth.cambiar_password", "auth.logout", "static"}


def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    if app.config["SECRET_KEY"] == CLAVE_INSEGURA and not app.testing:
        app.logger.warning("SECRET_KEY no configurada: definila en el archivo .env.")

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

    @app.errorhandler(403)
    def prohibido(_error):
        return render_template("errores/403.html"), 403

    @app.errorhandler(404)
    def no_encontrado(_error):
        return render_template("errores/404.html"), 404

    return app
