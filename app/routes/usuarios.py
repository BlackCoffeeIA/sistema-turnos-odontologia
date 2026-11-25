"""Gestión de cuentas: administración (todas) y recepción (solo pacientes).

El blueprint exige rol admin o recepción; qué cuentas puede tocar cada uno
lo vuelve a validar usuarios_service (ErrorPermiso -> 403).
"""
from flask import Blueprint, abort, flash, make_response, redirect, render_template, request, url_for
from flask_login import current_user

from app.forms.turnos import opciones
from app.forms.usuarios import CuentaForm, DatosForm
from app.models import NOMBRES_ROL, ROLES, Turno
from app.services import usuarios_service
from app.services.errores import ErrorNegocio, ErrorPermiso, NoEncontrado
from app.utils.decoradores import proteger_blueprint
from app.utils.fechas import hoy

bp = Blueprint("usuarios", __name__, url_prefix="/usuarios")
proteger_blueprint(bp, "admin", "recepcion")


def _servicio(funcion, *args, **kwargs):
    """Llama al servicio traduciendo permisos y faltantes a 403/404."""
    try:
        return funcion(*args, **kwargs)
    except ErrorPermiso:
        abort(403)
    except NoEncontrado:
        abort(404)


def _sin_cache(html):
    # La página muestra una contraseña temporal: que el navegador no la guarde.
    respuesta = make_response(html)
    respuesta.headers["Cache-Control"] = "no-store"
    return respuesta


@bp.route("/")
def lista():
    texto = request.args.get("q", "")
    rol = request.args.get("rol", "")
    estado = request.args.get("estado", "")
    usuarios = usuarios_service.buscar_usuarios(current_user, texto, rol, estado)
    return render_template(
        "usuarios/lista.html", usuarios=usuarios, q=texto, rol=rol, estado=estado,
        roles=[(r, NOMBRES_ROL[r]) for r in ROLES],
    )


@bp.route("/nuevo", methods=["GET", "POST"])
def nuevo():
    permitidos = usuarios_service.roles_que_puede_crear(current_user)
    form = CuentaForm()
    form.rol.choices = opciones((r, NOMBRES_ROL[r]) for r in permitidos)
    if request.method == "GET":
        pedido = request.args.get("rol")
        form.rol.data = pedido if pedido in permitidos else "cliente"

    if form.validate_on_submit():
        try:
            usuario, temporal = usuarios_service.crear_cuenta(
                current_user,
                rol=form.rol.data, dni=form.dni.data, nombre=form.nombre.data,
                apellido=form.apellido.data, email=form.email.data, telefono=form.telefono.data,
                especialidad=form.especialidad.data, matricula_ficticia=form.matricula_ficticia.data,
                descripcion=form.descripcion.data,
            )
        except ErrorPermiso:
            abort(403)
        except ErrorNegocio as error:
            flash(str(error), "error")
        else:
            return _sin_cache(render_template(
                "usuarios/clave.html", usuario=usuario, temporal=temporal, creada=True,
            ))
    return render_template("usuarios/nuevo.html", form=form, solo_pacientes=permitidos == ("cliente",))


@bp.route("/<dni>", methods=["GET", "POST"])
def detalle(dni):
    usuario = _servicio(usuarios_service.obtener_usuario, current_user, dni)
    form = DatosForm(obj=usuario)
    if request.method == "GET" and usuario.profesional is not None:
        form.especialidad.data = usuario.profesional.especialidad
        form.descripcion.data = usuario.profesional.descripcion

    if form.validate_on_submit():
        try:
            _servicio(
                usuarios_service.editar_datos, current_user, dni,
                nombre=form.nombre.data, apellido=form.apellido.data, email=form.email.data,
                telefono=form.telefono.data, especialidad=form.especialidad.data,
                descripcion=form.descripcion.data,
            )
        except ErrorNegocio as error:
            flash(str(error), "error")
        else:
            flash("Datos actualizados.", "exito")
            return redirect(url_for("usuarios.detalle", dni=dni))

    columna = Turno.profesional_dni if usuario.rol == "profesional" else Turno.cliente_dni
    proximos = usuarios_service.turnos_futuros_activos(usuario)[:5]
    recientes = (
        Turno.query.filter(columna == usuario.dni, Turno.fecha < hoy())
        .order_by(Turno.fecha.desc(), Turno.hora_inicio.desc()).limit(5).all()
    ) if usuario.rol in ("cliente", "profesional") else []
    return render_template(
        "usuarios/detalle.html", usuario=usuario, form=form, proximos=proximos,
        total_futuros=len(usuarios_service.turnos_futuros_activos(usuario)), recientes=recientes,
    )


@bp.route("/<dni>/activar", methods=["POST"], defaults={"activo": True})
@bp.route("/<dni>/desactivar", methods=["POST"], defaults={"activo": False})
def estado(dni, activo):
    try:
        usuario, futuros = _servicio(usuarios_service.cambiar_estado, current_user, dni, activo)
    except ErrorNegocio as error:
        flash(str(error), "error")
        return redirect(url_for("usuarios.detalle", dni=dni))

    if activo:
        flash(f"La cuenta de {usuario.nombre_completo} está activa otra vez.", "exito")
    else:
        flash(f"La cuenta de {usuario.nombre_completo} quedó desactivada: ya no puede iniciar sesión.", "exito")
        if futuros:
            cantidad = f"{len(futuros)} turno{'s' if len(futuros) != 1 else ''} futuro{'s' if len(futuros) != 1 else ''}"
            flash(
                f"Atención: tiene {cantidad} sin cancelar. No se cancelan solos; "
                "reprogramalos o cancelalos desde la ficha.",
                "aviso",
            )
    return redirect(url_for("usuarios.detalle", dni=dni))


@bp.route("/<dni>/restablecer", methods=["POST"])
def restablecer(dni):
    try:
        usuario, temporal = _servicio(usuarios_service.restablecer_password, current_user, dni)
    except ErrorNegocio as error:
        flash(str(error), "error")
        return redirect(url_for("usuarios.detalle", dni=dni))
    return _sin_cache(render_template("usuarios/clave.html", usuario=usuario, temporal=temporal, creada=False))
