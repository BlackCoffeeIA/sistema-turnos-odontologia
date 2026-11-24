"""Un blueprint por rol. Todas sus rutas exigen ese rol (validado en el servidor).

Por ahora cada panel tiene solo su dashboard; las secciones de gestión
se agregan en las Fases 3 y 5.
"""
from flask import Blueprint, render_template
from flask_login import current_user

from app.models import ESTADOS_ACTIVOS, Turno
from app.services import turnos_service
from app.utils.decoradores import proteger_blueprint
from app.utils.fechas import hoy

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
    return render_template("admin/dashboard.html")


@recepcion_bp.route("/", endpoint="dashboard")
def dashboard_recepcion():
    return render_template("recepcion/dashboard.html")


@profesional_bp.route("/", endpoint="dashboard")
def dashboard_profesional():
    return render_template("profesional/dashboard.html")


@cliente_bp.route("/", endpoint="dashboard")
def dashboard_cliente():
    # Dashboard representativo de la Fase 4: próximos turnos reales del paciente.
    visibles = turnos_service.turnos_visibles(current_user)
    proximos = (
        visibles.filter(Turno.fecha >= hoy(), Turno.estado.in_(ESTADOS_ACTIVOS)).limit(6).all()
    )
    proximos = [t for t in proximos if not turnos_service.ya_empezo(t)]
    atendidos = visibles.filter(Turno.estado == "atendido").count()
    return render_template(
        "cliente/dashboard.html",
        proximo=proximos[0] if proximos else None,
        siguientes=proximos[1:],
        atendidos=atendidos,
    )


BLUEPRINTS = (admin_bp, recepcion_bp, profesional_bp, cliente_bp)
