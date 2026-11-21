"""Alta, autenticación y contraseñas de usuarios."""
import secrets

from sqlalchemy import func
from sqlalchemy.exc import IntegrityError

from app.extensions import db
from app.models import ROLES, Profesional, Usuario
from app.services.errores import ErrorNegocio
from app.utils.validadores import PASSWORD_MIN, dni_valido, email_valido, normalizar_dni

# Sin caracteres que se confunden al dictarlos (0/O, 1/l/I).
_ALFABETO_TEMPORAL = "abcdefghijkmnpqrstuvwxyzABCDEFGHJKLMNPQRSTUVWXYZ23456789"


def generar_password_temporal(largo: int = 10) -> str:
    return "".join(secrets.choice(_ALFABETO_TEMPORAL) for _ in range(largo))


def buscar_por_dni(dni):
    return db.session.get(Usuario, normalizar_dni(dni))


def _nuevo_usuario(*, dni, nombre, apellido, email, telefono, rol, password=None):
    """Valida y agrega un usuario a la sesión, sin confirmar la transacción.

    Si no se indica contraseña, genera una temporal que el usuario deberá cambiar.
    Devuelve (usuario, password_temporal_o_None).
    """
    dni = normalizar_dni(dni)
    email = (email or "").strip().lower()
    if not dni_valido(dni):
        raise ErrorNegocio("El DNI debe tener 7 u 8 dígitos, sin puntos.")
    if not email_valido(email):
        raise ErrorNegocio("El email no es válido.")
    if rol not in ROLES:
        raise ErrorNegocio("Rol inválido.")
    if db.session.get(Usuario, dni) is not None:
        raise ErrorNegocio("Ya existe una cuenta con ese DNI.")
    if Usuario.query.filter(func.lower(Usuario.email) == email).first() is not None:
        raise ErrorNegocio("Ya existe una cuenta con ese email.")

    temporal = None
    if password is None:
        temporal = password = generar_password_temporal()
    elif len(password) < PASSWORD_MIN:
        raise ErrorNegocio(f"La contraseña debe tener al menos {PASSWORD_MIN} caracteres.")

    usuario = Usuario(
        dni=dni,
        nombre=nombre.strip(),
        apellido=apellido.strip(),
        email=email,
        telefono=(telefono or "").strip() or None,
        rol=rol,
        activo=True,
        debe_cambiar_password=temporal is not None,
    )
    usuario.set_password(password)
    db.session.add(usuario)
    return usuario, temporal


def _confirmar():
    try:
        db.session.commit()
    except IntegrityError:
        # Otra petición creó el mismo DNI/email entre la verificación y el guardado.
        db.session.rollback()
        raise ErrorNegocio("Ya existe una cuenta con ese DNI o email.")


def crear_usuario(**datos):
    """Crea un usuario de cualquier rol. Devuelve (usuario, password_temporal_o_None)."""
    usuario, temporal = _nuevo_usuario(**datos)
    _confirmar()
    return usuario, temporal


def registrar_cliente(*, dni, nombre, apellido, email, telefono, password):
    """Registro público: solo puede crear cuentas de cliente."""
    usuario, _ = crear_usuario(
        dni=dni, nombre=nombre, apellido=apellido, email=email,
        telefono=telefono, rol="cliente", password=password,
    )
    return usuario


def crear_profesional(*, especialidad, matricula_ficticia, descripcion=None,
                      foto_perfil=None, **datos_usuario):
    """Crea el usuario y su perfil profesional en una sola transacción."""
    matricula = matricula_ficticia.strip().upper()
    if Profesional.query.filter_by(matricula_ficticia=matricula).first() is not None:
        raise ErrorNegocio("Ya existe un profesional con esa matrícula.")
    usuario, temporal = _nuevo_usuario(rol="profesional", **datos_usuario)
    db.session.add(Profesional(
        dni=usuario.dni,
        especialidad=especialidad.strip(),
        descripcion=descripcion,
        matricula_ficticia=matricula,
        foto_perfil=foto_perfil,
    ))
    _confirmar()
    return usuario, temporal


def autenticar(dni, password):
    """Devuelve el usuario si el DNI y la contraseña son correctos y la cuenta está activa."""
    usuario = buscar_por_dni(dni)
    if usuario is None or not usuario.check_password(password or ""):
        raise ErrorNegocio("DNI o contraseña incorrectos.")
    if not usuario.activo:
        raise ErrorNegocio("Tu cuenta está desactivada. Comunicate con la clínica.")
    return usuario


def cambiar_password(usuario, actual, nueva):
    if not usuario.check_password(actual):
        raise ErrorNegocio("La contraseña actual no es correcta.")
    if len(nueva) < PASSWORD_MIN:
        raise ErrorNegocio(f"La contraseña nueva debe tener al menos {PASSWORD_MIN} caracteres.")
    if actual == nueva:
        raise ErrorNegocio("La contraseña nueva debe ser distinta de la actual.")
    usuario.set_password(nueva)
    usuario.debe_cambiar_password = False
    db.session.commit()
