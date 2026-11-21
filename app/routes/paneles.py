"""Un blueprint por rol. Todas sus rutas exigen ese rol (validado en el servidor).

Por ahora cada panel tiene solo su dashboard; las secciones de gestión
se agregan en las Fases 3 y 5.
"""
from flask import Blueprint, render_template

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
    return render_template("admin/dashboard.html")


@recepcion_bp.route("/", endpoint="dashboard")
def dashboard_recepcion():
    return render_template("recepcion/dashboard.html")


@profesional_bp.route("/", endpoint="dashboard")
def dashboard_profesional():
    return render_template("profesional/dashboard.html")


@cliente_bp.route("/", endpoint="dashboard")
def dashboard_cliente():
    return render_template("cliente/dashboard.html")


BLUEPRINTS = (admin_bp, recepcion_bp, profesional_bp, cliente_bp)
