"""Rutas de turnos (los cuatro roles) y API de disponibilidad.

Los permisos finos (quién puede tocar qué turno) los valida turnos_service.
"""
from datetime import date, datetime

from flask import Blueprint, abort, flash, jsonify, redirect, render_template, request, url_for
from flask_login import current_user, login_required

from app.forms.turnos import NuevoTurnoForm, ReprogramarForm, opciones
from app.models import ESTADOS, Turno
from app.services import agenda_service, turnos_service
from app.services.errores import ErrorNegocio, ErrorPermiso, NoEncontrado
from app.utils.fechas import hoy
from app.utils.navegacion import es_destino_seguro

bp = Blueprint("turnos", __name__, url_prefix="/turnos")
api_bp = Blueprint("api", __name__, url_prefix="/api")


@bp.before_request
@login_required
def _requiere_sesion():
    return None


def _a_hora(texto):
    return datetime.strptime(texto, "%H:%M").time()


def _volver():
    destino = request.form.get("volver") or request.args.get("volver")
    return destino if es_destino_seguro(destino) else url_for("turnos.lista")


def _obtener_o_abortar(turno_id):
    try:
        return turnos_service.obtener_turno(current_user, turno_id)
    except ErrorPermiso:
        abort(403)
    except NoEncontrado:
        abort(404)


# ---------------------------------------------------------------------------
# Listado
# ---------------------------------------------------------------------------

@bp.route("/")
def lista():
    consulta = turnos_service.turnos_visibles(current_user)
    periodo = request.args.get("periodo", "proximos")
    if periodo == "proximos":
        consulta = consulta.filter(Turno.fecha >= hoy())
    elif periodo == "pasados":
        consulta = consulta.filter(Turno.fecha < hoy()).order_by(None).order_by(
            Turno.fecha.desc(), Turno.hora_inicio.desc()
        )
    estado = request.args.get("estado", "")
    if estado in ESTADOS:
        consulta = consulta.filter(Turno.estado == estado)

    return render_template(
        "turnos/lista.html", turnos=consulta.limit(200).all(),
        periodo=periodo, estado=estado, estados=ESTADOS,
    )


# ---------------------------------------------------------------------------
# Crear y reprogramar
# ---------------------------------------------------------------------------

def _preparar_form_nuevo(form):
    if current_user.rol == "profesional":
        profesionales = [agenda_service.obtener_profesional(current_user.dni)]
    else:
        profesionales = agenda_service.listar_profesionales(solo_activos=True)
    form.profesional_dni.choices = opciones(
        (p.dni, f"{p.usuario.nombre_completo} · {p.especialidad}") for p in profesionales
    )
    form.servicio_id.choices = opciones(
        (s.id, f"{s.nombre} ({s.duracion_minutos} min)")
        for s in agenda_service.listar_servicios(solo_activos=True)
    )


@bp.route("/nuevo", methods=["GET", "POST"])
def nuevo():
    form = NuevoTurnoForm()
    _preparar_form_nuevo(form)
    pide_paciente = current_user.rol != "cliente"
    if request.method == "GET":
        # Viene de "Reservar con…" en la web pública: preselecciona si el valor es válido.
        elegido = request.args.get("profesional")
        if elegido in {c.value for c in form.profesional_dni.choices}:
            form.profesional_dni.data = elegido

    if form.validate_on_submit():
        cliente_dni = form.cliente_dni.data if pide_paciente else current_user.dni
        if not cliente_dni:
            form.cliente_dni.errors.append("Ingresá el DNI del paciente.")
        else:
            try:
                turno = turnos_service.reservar(
                    current_user,
                    cliente_dni=cliente_dni,
                    profesional_dni=form.profesional_dni.data,
                    servicio_id=form.servicio_id.data,
                    fecha=form.fecha.data,
                    hora_inicio=_a_hora(form.hora.data),
                )
            except ErrorPermiso:
                abort(403)
            except ErrorNegocio as error:
                flash(str(error), "error")
            else:
                flash(
                    f"Turno reservado para el {turno.fecha:%d/%m/%Y} a las {turno.hora_inicio:%H:%M}. "
                    "Queda pendiente de confirmación.",
                    "exito",
                )
                return redirect(url_for("turnos.lista"))

    return render_template("turnos/nuevo.html", form=form, pide_paciente=pide_paciente, fecha_minima=hoy())


@bp.route("/<turno_id>/reprogramar", methods=["GET", "POST"])
def reprogramar(turno_id):
    turno = _obtener_o_abortar(turno_id)
    form = ReprogramarForm()
    if request.method == "GET":
        form.fecha.data = turno.fecha

    if form.validate_on_submit():
        try:
            turnos_service.reprogramar(
                current_user, turno.id, fecha=form.fecha.data, hora_inicio=_a_hora(form.hora.data)
            )
        except ErrorPermiso:
            abort(403)
        except ErrorNegocio as error:
            flash(str(error), "error")
        else:
            flash("Turno reprogramado. Queda pendiente de confirmación.", "exito")
            return redirect(url_for("turnos.lista"))

    return render_template("turnos/reprogramar.html", form=form, turno=turno, fecha_minima=hoy())


# ---------------------------------------------------------------------------
# Cambios de estado (solo POST con token CSRF)
# ---------------------------------------------------------------------------

_ACCIONES = {
    "cancelar": (turnos_service.cancelar, "Turno cancelado. El horario quedó libre."),
    "confirmar": (turnos_service.confirmar, "Turno confirmado."),
    "atender": (turnos_service.marcar_atendido, "Turno marcado como atendido."),
}


@bp.route("/<turno_id>/<accion>", methods=["POST"])
def cambiar_estado(turno_id, accion):
    if accion not in _ACCIONES:
        abort(404)
    funcion, mensaje = _ACCIONES[accion]
    try:
        funcion(current_user, turno_id)
    except ErrorPermiso:
        abort(403)
    except NoEncontrado:
        abort(404)
    except ErrorNegocio as error:
        flash(str(error), "error")
    else:
        flash(mensaje, "exito")
    return redirect(_volver())


# ---------------------------------------------------------------------------
# API JSON
# ---------------------------------------------------------------------------

@api_bp.route("/disponibilidad")
@login_required
def disponibilidad():
    """GET /api/disponibilidad?profesional=DNI&servicio=ID&fecha=AAAA-MM-DD[&excluir=TURNO]"""
    try:
        fecha = date.fromisoformat(request.args.get("fecha", ""))
    except ValueError:
        return jsonify(error="Fecha inválida."), 400

    excluir = request.args.get("excluir")
    if excluir:
        # Al reprogramar se usan el profesional y el servicio del turno, si el usuario puede verlo.
        turno = _obtener_o_abortar(excluir)
        profesional_dni, servicio_id = turno.profesional_dni, turno.servicio_id
    else:
        profesional_dni = request.args.get("profesional", "")
        servicio_id = request.args.get("servicio", type=int)
        if not profesional_dni or servicio_id is None:
            return jsonify(error="Faltan el profesional o el servicio."), 400

    horas = turnos_service.horarios_disponibles(profesional_dni, servicio_id, fecha, excluir)
    return jsonify(fecha=fecha.isoformat(), horarios=[h.strftime("%H:%M") for h in horas])
