"""Web pública: presentación de la clínica, servicios, profesionales y contacto."""
from flask import Blueprint, render_template, url_for
from flask_login import current_user

from app.services import agenda_service, turnos_service

bp = Blueprint("publico", __name__)

# Datos de contacto FICTICIOS (la clínica no existe; trabajo práctico escolar).
CLINICA = {
    "direccion": "Av. Las Heras 2150, Recoleta",
    "ciudad": "Ciudad Autónoma de Buenos Aires",
    "telefono": "11 5555-0100",
    "telefono_link": "+541155550100",
    "email": "turnos@sonrisadental.test",
    "horario": [("Lunes a viernes", "9 a 19 h"), ("Sábados", "9 a 13 h")],
}


@bp.app_context_processor
def datos_clinica():
    # El pie de todas las páginas públicas (también login y registro) muestra el contacto.
    return {"clinica": CLINICA}


def url_reserva(**parametros):
    """Destino del botón Reservar: el formulario si hay sesión, el login si no."""
    destino = url_for("turnos.nuevo", **parametros)
    if current_user.is_authenticated:
        return destino
    return url_for("auth.login", next=destino)


@bp.route("/")
def index():
    servicios = agenda_service.listar_servicios(solo_activos=True)
    # Para "próximo horario libre" se usa el servicio más corto: es el primer hueco real.
    mas_corto = min(servicios, key=lambda s: s.duracion_minutos, default=None)

    profesionales = []
    for p in agenda_service.listar_profesionales(solo_activos=True):
        proximo = turnos_service.proximo_horario_libre(p.dni, mas_corto.id) if mas_corto else None
        profesionales.append({
            "datos": p,
            "dias": agenda_service.resumen_dias(p),
            "horas": agenda_service.rango_horario(p),
            "proximo": proximo,
            "url_reserva": url_reserva(profesional=p.dni),
        })

    return render_template(
        "publico/index.html",
        servicios=servicios,
        profesionales=profesionales,
        clinica=CLINICA,
        url_reservar=url_reserva(),
    )
