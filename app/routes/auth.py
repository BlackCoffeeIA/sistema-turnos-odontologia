"""Inicio de sesión, registro de clientes, cierre de sesión, contraseña y datos propios."""
from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required, login_user, logout_user

from app.forms.auth import CambiarPasswordForm, LoginForm, RegistroForm
from app.forms.usuarios import ContactoForm
from app.services import usuarios_service
from app.services.errores import ErrorNegocio
from app.utils.decoradores import url_dashboard
from app.utils.navegacion import es_destino_seguro

bp = Blueprint("auth", __name__)


@bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_dashboard(current_user))

    form = LoginForm()
    if form.validate_on_submit():
        try:
            usuario = usuarios_service.autenticar(form.dni.data, form.password.data)
        except ErrorNegocio as error:
            flash(str(error), "error")
        else:
            login_user(usuario, remember=form.recordarme.data)
            if usuario.debe_cambiar_password:
                flash("Por seguridad, elegí una contraseña nueva antes de continuar.", "aviso")
                return redirect(url_for("auth.cambiar_password"))
            flash(f"Ingresaste como {usuario.nombre_completo}.", "exito")
            destino = request.args.get("next")
            return redirect(destino if es_destino_seguro(destino) else url_dashboard(usuario))

    return render_template("auth/login.html", form=form)


@bp.route("/registro", methods=["GET", "POST"])
def registro():
    if current_user.is_authenticated:
        return redirect(url_dashboard(current_user))

    form = RegistroForm()
    if form.validate_on_submit():
        try:
            usuario = usuarios_service.registrar_cliente(
                dni=form.dni.data,
                nombre=form.nombre.data,
                apellido=form.apellido.data,
                email=form.email.data,
                telefono=form.telefono.data,
                password=form.password.data,
            )
        except ErrorNegocio as error:
            flash(str(error), "error")
        else:
            login_user(usuario)
            flash("¡Tu cuenta se creó correctamente! Ya podés reservar turnos.", "exito")
            return redirect(url_dashboard(usuario))

    return render_template("auth/registro.html", form=form)


@bp.route("/logout", methods=["POST"])
@login_required
def logout():
    # Solo POST (con token CSRF): un enlace o imagen externa no puede cerrar la sesión.
    logout_user()
    flash("Cerraste sesión correctamente.", "exito")
    return redirect(url_for("publico.index"))


@bp.route("/cambiar-password", methods=["GET", "POST"])
@login_required
def cambiar_password():
    form = CambiarPasswordForm()
    if form.validate_on_submit():
        try:
            usuarios_service.cambiar_password(current_user, form.actual.data, form.nueva.data)
        except ErrorNegocio as error:
            flash(str(error), "error")
        else:
            flash("Tu contraseña se actualizó.", "exito")
            return redirect(url_dashboard(current_user))

    return render_template("auth/cambiar_password.html", form=form)


@bp.route("/mi-cuenta", methods=["GET", "POST"])
@login_required
def perfil():
    """Datos propios: todos ven los suyos y pueden cambiar email y teléfono."""
    form = ContactoForm(obj=current_user)
    if form.validate_on_submit():
        try:
            usuarios_service.editar_contacto_propio(
                current_user, email=form.email.data, telefono=form.telefono.data
            )
        except ErrorNegocio as error:
            flash(str(error), "error")
        else:
            flash("Tus datos de contacto se actualizaron.", "exito")
            return redirect(url_for("auth.perfil"))
    return render_template("auth/perfil.html", form=form, profesional=current_user.profesional)
