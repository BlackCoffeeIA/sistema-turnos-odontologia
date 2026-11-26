"""Alta, autenticación, contraseñas y gestión de usuarios."""
import secrets

from sqlalchemy import func, or_
from sqlalchemy.exc import IntegrityError

from app.extensions import db
from app.models import ESTADOS_ACTIVOS, ROLES, Profesional, Turno, Usuario
from app.services.errores import ErrorNegocio, ErrorPermiso, NoEncontrado
from app.utils.fechas import hoy
from app.utils.validadores import dni_valido, email_valido, normalizar_dni, problema_password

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
    elif (problema := problema_password(password, dni)) is not None:
        raise ErrorNegocio(problema)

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


_hash_de_relleno = {}


def _comparar_con_relleno(password):
    """Calcula un hash aunque el DNI no exista, para que la respuesta tarde lo mismo.

    Si no, midiendo el tiempo se podría averiguar qué DNI tienen cuenta.
    """
    from flask import current_app
    from werkzeug.security import check_password_hash, generate_password_hash

    metodo = current_app.config.get("PASSWORD_HASH_METHOD", "scrypt")
    if metodo not in _hash_de_relleno:
        _hash_de_relleno[metodo] = generate_password_hash(secrets.token_hex(16), method=metodo)
    check_password_hash(_hash_de_relleno[metodo], password)


def autenticar(dni, password):
    """Devuelve el usuario si el DNI y la contraseña son correctos y la cuenta está activa."""
    usuario = buscar_por_dni(dni)
    if usuario is None:
        _comparar_con_relleno(password or "")
        raise ErrorNegocio("DNI o contraseña incorrectos.")
    if not usuario.check_password(password or ""):
        raise ErrorNegocio("DNI o contraseña incorrectos.")
    if not usuario.activo:
        raise ErrorNegocio("Tu cuenta está desactivada. Comunicate con la clínica.")
    return usuario


def cambiar_password(usuario, actual, nueva):
    if not usuario.check_password(actual):
        raise ErrorNegocio("La contraseña actual no es correcta.")
    if (problema := problema_password(nueva, usuario.dni)) is not None:
        raise ErrorNegocio(problema)
    if actual == nueva:
        raise ErrorNegocio("La contraseña nueva debe ser distinta de la actual.")
    usuario.set_password(nueva)
    usuario.debe_cambiar_password = False
    db.session.commit()


# ---------------------------------------------------------------------------
# Gestión de cuentas (Fase 5). Admin gestiona todo; recepción, solo pacientes.
# ---------------------------------------------------------------------------

def roles_que_puede_crear(actor):
    if actor.rol == "admin":
        return ROLES
    if actor.rol == "recepcion":
        return ("cliente",)
    return ()


def puede_gestionar(actor, usuario) -> bool:
    """¿Puede ver la ficha completa y editar los datos de este usuario?"""
    if actor.rol == "admin":
        return True
    return actor.rol == "recepcion" and usuario.rol == "cliente"


def buscar_usuarios(actor, texto="", rol="", estado=""):
    """Búsqueda por nombre, apellido, email o DNI. Recepción solo ve pacientes."""
    if actor.rol not in ("admin", "recepcion"):
        raise ErrorPermiso("No podés buscar usuarios.")
    consulta = Usuario.query
    if actor.rol == "recepcion":
        consulta = consulta.filter(Usuario.rol == "cliente")
    elif rol in ROLES:
        consulta = consulta.filter(Usuario.rol == rol)
    if estado == "activos":
        consulta = consulta.filter(Usuario.activo.is_(True))
    elif estado == "inactivos":
        consulta = consulta.filter(Usuario.activo.is_(False))

    texto = (texto or "").strip()
    if texto:
        dni = normalizar_dni(texto)
        if dni.isdigit():
            consulta = consulta.filter(Usuario.dni.like(f"{dni}%"))
        else:
            condiciones = []
            for palabra in texto.lower().split():
                patron = f"%{palabra}%"
                condiciones.append(or_(
                    func.lower(Usuario.nombre).like(patron),
                    func.lower(Usuario.apellido).like(patron),
                    func.lower(Usuario.email).like(patron),
                ))
            consulta = consulta.filter(*condiciones)
    return consulta.order_by(Usuario.apellido, Usuario.nombre).limit(100).all()


def obtener_usuario(actor, dni):
    usuario = buscar_por_dni(dni)
    if usuario is None:
        raise NoEncontrado("No existe un usuario con ese DNI.")
    if not puede_gestionar(actor, usuario):
        raise ErrorPermiso("No podés ver los datos de este usuario.")
    return usuario


def crear_cuenta(actor, *, rol, especialidad=None, matricula_ficticia=None, descripcion=None, **datos):
    """Alta hecha por el personal: siempre con contraseña temporal (se muestra una sola vez)."""
    if rol not in roles_que_puede_crear(actor):
        raise ErrorPermiso("No podés crear cuentas con ese rol.")
    datos["password"] = None
    if rol == "profesional":
        if not (especialidad or "").strip() or not (matricula_ficticia or "").strip():
            raise ErrorNegocio("Para un profesional indicá la especialidad y la matrícula.")
        return crear_profesional(
            especialidad=especialidad, matricula_ficticia=matricula_ficticia,
            descripcion=(descripcion or "").strip() or None, **datos,
        )
    return crear_usuario(rol=rol, **datos)


def _validar_email_libre(email, dni_propio):
    email = (email or "").strip().lower()
    if not email_valido(email):
        raise ErrorNegocio("El email no es válido.")
    otro = Usuario.query.filter(func.lower(Usuario.email) == email, Usuario.dni != dni_propio).first()
    if otro is not None:
        raise ErrorNegocio("Ya existe otra cuenta con ese email.")
    return email


def editar_datos(actor, dni, *, nombre, apellido, email, telefono, especialidad=None, descripcion=None):
    """Edición de datos personales por el personal (el DNI y el rol no cambian)."""
    usuario = obtener_usuario(actor, dni)
    edita_profesional = usuario.profesional is not None and actor.rol == "admin"
    if edita_profesional and not (especialidad or "").strip():
        raise ErrorNegocio("Indicá la especialidad del profesional.")
    usuario.email = _validar_email_libre(email, usuario.dni)
    usuario.nombre, usuario.apellido = nombre.strip(), apellido.strip()
    usuario.telefono = (telefono or "").strip() or None
    if edita_profesional:
        usuario.profesional.especialidad = especialidad.strip()
        usuario.profesional.descripcion = (descripcion or "").strip() or None
    _confirmar()
    return usuario


def editar_contacto_propio(usuario, *, email, telefono):
    """Cada usuario puede actualizar su email y su teléfono."""
    usuario.email = _validar_email_libre(email, usuario.dni)
    usuario.telefono = (telefono or "").strip() or None
    _confirmar()
    return usuario


def turnos_futuros_activos(usuario):
    """Turnos de hoy en adelante, sin cancelar ni atender, como paciente o como profesional."""
    columna = Turno.profesional_dni if usuario.rol == "profesional" else Turno.cliente_dni
    return (
        Turno.query
        .filter(columna == usuario.dni, Turno.fecha >= hoy(), Turno.estado.in_(ESTADOS_ACTIVOS))
        .order_by(Turno.fecha, Turno.hora_inicio)
        .all()
    )


def cambiar_estado(actor, dni, activo: bool):
    """Activa o desactiva una cuenta (solo admin). Nunca se borran usuarios.

    Devuelve los turnos futuros que siguen activos, para avisarle al admin:
    no se cancelan solos (decisión 8 de la planificación).
    """
    if actor.rol != "admin":
        raise ErrorPermiso("Solo la administración activa o desactiva cuentas.")
    usuario = obtener_usuario(actor, dni)
    if usuario.dni == actor.dni and not activo:
        raise ErrorNegocio("No podés desactivar tu propia cuenta.")
    usuario.activo = activo
    db.session.commit()
    return usuario, turnos_futuros_activos(usuario)


def restablecer_password(actor, dni):
    """Genera una contraseña temporal nueva (solo admin). Devuelve (usuario, temporal)."""
    if actor.rol != "admin":
        raise ErrorPermiso("Solo la administración restablece contraseñas.")
    usuario = obtener_usuario(actor, dni)
    if usuario.dni == actor.dni:
        raise ErrorNegocio("Para tu propia cuenta usá «Cambiar contraseña».")
    temporal = generar_password_temporal()
    usuario.set_password(temporal)
    usuario.debe_cambiar_password = True
    db.session.commit()
    return usuario, temporal


def paciente_por_dni(dni):
    """Para confirmar a quién se le da un turno: solo pacientes activos, por DNI exacto."""
    usuario = buscar_por_dni(dni)
    if usuario is None or usuario.rol != "cliente" or not usuario.activo:
        return None
    return usuario
