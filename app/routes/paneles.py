"""Un blueprint por rol. Todas sus rutas exigen ese rol (validado en el servidor).

Cada panel arma su resumen con estadisticas_service; la gestión de servicios y
horarios está en admin_agenda.py y la de cuentas en usuarios.py.
"""
from flask import Blueprint, render_template, request
from flask_login import current_user

from app.models import Turno
from app.services import agenda_service, estadisticas_service, turnos_service
from app.utils.decoradores import proteger_blueprint

admin_bp = Blueprint("admin", __name__, url_prefix="/admin")
recepcion_bp = Blueprint("recepcion", __name__, url_prefix="/recepcion")
profesional_bp = Blueprint("profesional", __name__, url_prefix="/profesional")
cliente_bp = Blueprint("cliente", __name__, url_prefix="/cliente")

proteger_blueprint(admin_bp, "admin")
proteger_blueprint(recepcion_bp, "recepcion")
proteger_blueprint(profesional_bp, "profesional")
proteger_blueprint(cliente_bp, "cliente")


@admin_bp.route("/")
def dashboard():
    return render_template(
        "admin/dashboard.html",
        resumen=estadisticas_service.resumen_admin(),
        agenda=estadisticas_service.agenda_del_dia(current_user),
    )


@recepcion_bp.route("/", endpoint="dashboard")
def dashboard_recepcion():
    cantidad, pendientes = estadisticas_service.pendientes_de_confirmar(current_user)
    return render_template(
        "recepcion/dashboard.html",
        agenda=estadisticas_service.agenda_del_dia(current_user),
        pendientes=pendientes, total_pendientes=cantidad,
    )


@profesional_bp.route("/", endpoint="dashboard")
def dashboard_profesional():
    rango = request.args.get("rango", "hoy")
    if rango not in estadisticas_service.RANGOS:
        rango = "hoy"
    agenda = estadisticas_service.agenda_rango(current_user, rango)
    proximos = estadisticas_service.proximos(current_user, limite=1)
    cantidad, pendientes = estadisticas_service.pendientes_de_confirmar(current_user)
    profesional = agenda_service.obtener_profesional(current_user.dni)
    return render_template(
        "profesional/dashboard.html",
        agenda=agenda, proximo=proximos[0] if proximos else None,
        pendientes=pendientes, total_pendientes=cantidad,
        dias=agenda_service.resumen_dias(profesional), rango_horas=agenda_service.rango_horario(profesional),
        rango=rango, rangos=estadisticas_service.RANGOS,
    )


@cliente_bp.route("/", endpoint="dashboard")
def dashboard_cliente():
    proximos = estadisticas_service.proximos(current_user)
    atendidos = turnos_service.turnos_visibles(current_user).filter(Turno.estado == "atendido").count()
    return render_template(
        "cliente/dashboard.html",
        proximo=proximos[0] if proximos else None,
        siguientes=proximos[1:],
        atendidos=atendidos,
    )


BLUEPRINTS = (admin_bp, recepcion_bp, profesional_bp, cliente_bp)
