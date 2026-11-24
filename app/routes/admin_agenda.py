"""Gestión de servicios y horarios. Solo administración (protegido por admin_bp)."""
from flask import abort, flash, redirect, render_template, url_for

from app.extensions import db
from app.forms.turnos import FranjaForm, ServicioForm
from app.models import HorarioProfesional
from app.services import agenda_service
from app.services.errores import ErrorNegocio, NoEncontrado
from app.routes.paneles import admin_bp


def _o_404(funcion, *args):
    try:
        return funcion(*args)
    except NoEncontrado:
        abort(404)


# ---------------------------------------------------------------------------
# Servicios
# ---------------------------------------------------------------------------

@admin_bp.route("/servicios", methods=["GET", "POST"])
def servicios():
    form = ServicioForm()
    if form.validate_on_submit():
        try:
            agenda_service.crear_servicio(
                nombre=form.nombre.data, descripcion=form.descripcion.data,
                duracion_minutos=form.duracion_minutos.data,
            )
        except ErrorNegocio as error:
            flash(str(error), "error")
        else:
            flash("Servicio creado.", "exito")
            return redirect(url_for("admin.servicios"))
    return render_template("admin/servicios.html", servicios=agenda_service.listar_servicios(), form=form)


@admin_bp.route("/servicios/<int:servicio_id>/editar", methods=["GET", "POST"])
def editar_servicio(servicio_id):
    servicio = _o_404(agenda_service.obtener_servicio, servicio_id)
    form = ServicioForm(obj=servicio)
    if form.validate_on_submit():
        try:
            agenda_service.editar_servicio(
                servicio_id, nombre=form.nombre.data, descripcion=form.descripcion.data,
                duracion_minutos=form.duracion_minutos.data,
            )
        except ErrorNegocio as error:
            flash(str(error), "error")
        else:
            flash("Servicio actualizado.", "exito")
            return redirect(url_for("admin.servicios"))
    return render_template("admin/servicio_editar.html", servicio=servicio, form=form)


@admin_bp.route("/servicios/<int:servicio_id>/activar", methods=["POST"], defaults={"activo": True})
@admin_bp.route("/servicios/<int:servicio_id>/desactivar", methods=["POST"], defaults={"activo": False})
def estado_servicio(servicio_id, activo):
    servicio = _o_404(agenda_service.cambiar_estado_servicio, servicio_id, activo)
    flash(f"Servicio «{servicio.nombre}» {'activado' if activo else 'desactivado'}.", "exito")
    return redirect(url_for("admin.servicios"))


# ---------------------------------------------------------------------------
# Horarios de profesionales
# ---------------------------------------------------------------------------

@admin_bp.route("/horarios")
def horarios():
    return render_template("admin/horarios.html", profesionales=agenda_service.listar_profesionales())


@admin_bp.route("/horarios/<dni>", methods=["GET", "POST"])
def horarios_profesional(dni):
    profesional = _o_404(agenda_service.obtener_profesional, dni)
    form = FranjaForm()
    if form.validate_on_submit():
        try:
            agenda_service.agregar_franja(
                dni, dia_semana=form.dia_semana.data,
                hora_inicio=form.hora_inicio.data, hora_fin=form.hora_fin.data,
            )
        except ErrorNegocio as error:
            flash(str(error), "error")
        else:
            flash("Franja agregada.", "exito")
            return redirect(url_for("admin.horarios_profesional", dni=dni))
    return render_template("admin/horarios_profesional.html", profesional=profesional, form=form)


@admin_bp.route("/horarios/franja/<int:franja_id>/eliminar", methods=["POST"])
def eliminar_franja(franja_id):
    franja = db.session.get(HorarioProfesional, franja_id)
    if franja is None:
        abort(404)
    dni = franja.profesional_dni
    try:
        agenda_service.eliminar_franja(franja_id)
    except ErrorNegocio as error:
        flash(str(error), "error")
    else:
        flash("Franja eliminada.", "exito")
    return redirect(url_for("admin.horarios_profesional", dni=dni))
