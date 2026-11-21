"""Web pública. El diseño definitivo se construye en la Fase 4."""
from flask import Blueprint, render_template

from app.models import Profesional, Servicio, Usuario

bp = Blueprint("publico", __name__)


@bp.route("/")
def index():
    servicios = Servicio.query.filter_by(activo=True).order_by(Servicio.nombre).all()
    profesionales = (
        Profesional.query.join(Usuario)
        .filter(Usuario.activo.is_(True))
        .order_by(Usuario.apellido)
        .all()
    )
    return render_template("publico/index.html", servicios=servicios, profesionales=profesionales)
