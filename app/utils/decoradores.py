"""Control de acceso por rol. Siempre se valida en el servidor."""
from functools import wraps

from flask import abort, url_for
from flask_login import current_user, login_required

DASHBOARD_POR_ROL = {
    "admin": "admin.dashboard",
    "recepcion": "recepcion.dashboard",
    "profesional": "profesional.dashboard",
    "cliente": "cliente.dashboard",
}


def rol_requerido(*roles):
    """Exige sesión iniciada y que el usuario tenga uno de los roles indicados.

    Sin sesión -> redirige al login. Con otro rol -> 403 Prohibido.
    """

    def decorador(vista):
        @wraps(vista)
        @login_required
        def envoltura(*args, **kwargs):
            if current_user.rol not in roles:
                abort(403)
            return vista(*args, **kwargs)

        return envoltura

    return decorador


def proteger_blueprint(bp, *roles):
    """Aplica rol_requerido a todas las rutas de un blueprint."""

    @bp.before_request
    @rol_requerido(*roles)
    def _verificar_rol():
        return None


def url_dashboard(usuario) -> str:
    return url_for(DASHBOARD_POR_ROL[usuario.rol])
