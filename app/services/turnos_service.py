"""Módulo central de turnos: disponibilidad, reservas y cambios de estado.

Reglas que se garantizan acá (en el servidor, no en el navegador):
1. Un profesional no tiene dos turnos activos superpuestos.
2. Los turnos respetan las franjas horarias configuradas.
3. Los turnos cancelados liberan el horario.
4. No se reservan horarios pasados.
5. Solo se ofrecen horarios realmente disponibles.
6. Las reservas simultáneas se serializan con una transacción y SELECT ... FOR UPDATE.
7. Cada acción verifica los permisos del usuario que la hace.
"""
from datetime import date, datetime, time, timedelta

from sqlalchemy import select

from app.extensions import db
from app.models import ESTADOS_ACTIVOS, HorarioProfesional, Profesional, Servicio, Turno, Usuario
from app.services.errores import ErrorNegocio, ErrorPermiso, NoEncontrado
from app.utils.fechas import ahora, hoy

BLOQUE_MINUTOS = 30
ROLES_PERSONAL = ("admin", "recepcion")


# ---------------------------------------------------------------------------
# Utilidades de horario
# ---------------------------------------------------------------------------

def _minutos(t: time) -> int:
    return t.hour * 60 + t.minute


def _hora(minutos: int) -> time:
    return time(minutos // 60, minutos % 60)


def _se_superponen(inicio_a, fin_a, inicio_b, fin_b) -> bool:
    return inicio_a < fin_b and fin_a > inicio_b


def _ya_empezo(fecha: date, inicio: time) -> bool:
    return datetime.combine(fecha, inicio) <= ahora()


def ya_empezo(turno) -> bool:
    return _ya_empezo(turno.fecha, turno.hora_inicio)


def _franjas_del_dia(profesional_dni, fecha):
    return (
        HorarioProfesional.query
        .filter_by(profesional_dni=profesional_dni, dia_semana=fecha.weekday())
        .order_by(HorarioProfesional.hora_inicio)
        .all()
    )


def _consulta_turnos_activos(profesional_dni, fecha, excluir_turno_id=None):
    consulta = select(Turno).where(
        Turno.profesional_dni == profesional_dni,
        Turno.fecha == fecha,
        Turno.estado.in_(ESTADOS_ACTIVOS),
    )
    if excluir_turno_id:
        consulta = consulta.where(Turno.id != excluir_turno_id)
    return consulta


def _profesional_activo(profesional_dni):
    profesional = db.session.get(Profesional, profesional_dni)
    if profesional is None or not profesional.usuario.activo:
        return None
    return profesional


def _servicio_activo(servicio_id):
    servicio = db.session.get(Servicio, servicio_id)
    return servicio if servicio is not None and servicio.activo else None


# ---------------------------------------------------------------------------
# Disponibilidad
# ---------------------------------------------------------------------------

def horarios_disponibles(profesional_dni, servicio_id, fecha, excluir_turno_id=None):
    """Horas de inicio libres para ese profesional, servicio y fecha.

    Recorre cada franja en bloques de 30 minutos y descarta los que no entran
    completos, los que se pisan con un turno activo y los que ya pasaron.
    `excluir_turno_id` sirve al reprogramar: el propio turno no se cuenta como ocupado.
    """
    profesional = _profesional_activo(profesional_dni)
    servicio = _servicio_activo(servicio_id)
    if profesional is None or servicio is None or fecha < hoy():
        return []

    ocupados = [
        (_minutos(t.hora_inicio), _minutos(t.hora_fin))
        for t in db.session.scalars(_consulta_turnos_activos(profesional_dni, fecha, excluir_turno_id))
    ]
    duracion = servicio.duracion_minutos
    libres = []
    for franja in _franjas_del_dia(profesional_dni, fecha):
        inicio, fin_franja = _minutos(franja.hora_inicio), _minutos(franja.hora_fin)
        while inicio + duracion <= fin_franja:
            fin = inicio + duracion
            libre = not any(_se_superponen(inicio, fin, a, b) for a, b in ocupados)
            if libre and not _ya_empezo(fecha, _hora(inicio)):
                libres.append(_hora(inicio))
            inicio += BLOQUE_MINUTOS
    return libres


def proximo_horario_libre(profesional_dni, servicio_id, dias=21):
    """Primer (fecha, hora) libre en los próximos `dias` días, o None."""
    for desplazamiento in range(dias):
        fecha = hoy() + timedelta(days=desplazamiento)
        libres = horarios_disponibles(profesional_dni, servicio_id, fecha)
        if libres:
            return fecha, libres[0]
    return None


def _validar_horario(profesional, servicio, fecha, hora_inicio, cliente_dni, excluir_turno_id=None):
    """Verifica todas las reglas de un horario. Debe llamarse con el profesional bloqueado."""
    if hora_inicio.minute % BLOQUE_MINUTOS or hora_inicio.second:
        raise ErrorNegocio("Los turnos empiezan en punto o y media.")
    if _ya_empezo(fecha, hora_inicio):
        raise ErrorNegocio("No se pueden reservar horarios que ya pasaron.")

    inicio = _minutos(hora_inicio)
    fin = inicio + servicio.duracion_minutos
    if fin > 24 * 60:
        raise ErrorNegocio("El turno debe terminar el mismo día.")
    dentro_de_franja = any(
        _minutos(f.hora_inicio) <= inicio and fin <= _minutos(f.hora_fin)
        for f in _franjas_del_dia(profesional.dni, fecha)
    )
    if not dentro_de_franja:
        raise ErrorNegocio("El profesional no atiende en ese horario.")

    hora_fin = _hora(fin)
    # Lectura con bloqueo: siempre ve los turnos recién confirmados por otras transacciones.
    superpuestos = db.session.scalars(
        _consulta_turnos_activos(profesional.dni, fecha, excluir_turno_id)
        .where(Turno.hora_inicio < hora_fin, Turno.hora_fin > hora_inicio)
        .with_for_update()
    ).first()
    if superpuestos is not None:
        raise ErrorNegocio("Ese horario ya fue reservado. Elegí otro.")

    consulta_cliente = (
        select(Turno)
        .where(
            Turno.cliente_dni == cliente_dni,
            Turno.fecha == fecha,
            Turno.estado.in_(ESTADOS_ACTIVOS),
            Turno.hora_inicio < hora_fin,
            Turno.hora_fin > hora_inicio,
        )
        .with_for_update()
    )
    if excluir_turno_id:
        consulta_cliente = consulta_cliente.where(Turno.id != excluir_turno_id)
    if db.session.scalars(consulta_cliente).first() is not None:
        raise ErrorNegocio("El paciente ya tiene otro turno en ese horario.")
    return hora_fin


def _bloquear(profesional_dni, cliente_dni):
    """Bloquea las filas del profesional y del paciente hasta el commit.

    Si dos personas reservan a la vez, la segunda espera acá a que termine la primera.
    El orden es siempre el mismo (profesional, luego paciente) para evitar bloqueos cruzados.
    """
    profesional = db.session.scalars(
        select(Profesional).where(Profesional.dni == profesional_dni).with_for_update()
    ).first()
    db.session.scalars(select(Usuario).where(Usuario.dni == cliente_dni).with_for_update()).first()
    return profesional


# ---------------------------------------------------------------------------
# Permisos
# ---------------------------------------------------------------------------

def puede_ver(actor, turno) -> bool:
    if actor.rol in ROLES_PERSONAL:
        return True
    if actor.rol == "profesional":
        return turno.profesional_dni == actor.dni
    return turno.cliente_dni == actor.dni


def obtener_turno(actor, turno_id):
    turno = db.session.get(Turno, turno_id)
    if turno is None:
        raise NoEncontrado("El turno no existe.")
    if not puede_ver(actor, turno):
        raise ErrorPermiso("No podés acceder a este turno.")
    return turno


def turnos_visibles(actor):
    """Consulta de los turnos que el usuario puede ver según su rol."""
    consulta = Turno.query
    if actor.rol == "profesional":
        consulta = consulta.filter(Turno.profesional_dni == actor.dni)
    elif actor.rol == "cliente":
        consulta = consulta.filter(Turno.cliente_dni == actor.dni)
    return consulta.order_by(Turno.fecha, Turno.hora_inicio)


# ---------------------------------------------------------------------------
# Acciones
# ---------------------------------------------------------------------------

def _ejecutar(accion):
    """Ejecuta una acción en una transacción: commit si sale bien, rollback si falla."""
    try:
        resultado = accion()
        db.session.commit()
        return resultado
    except Exception:
        db.session.rollback()
        raise


def reservar(actor, *, cliente_dni, profesional_dni, servicio_id, fecha, hora_inicio):
    if actor.rol == "cliente" and cliente_dni != actor.dni:
        raise ErrorPermiso("Solo podés reservar turnos para vos.")
    if actor.rol == "profesional" and profesional_dni != actor.dni:
        raise ErrorPermiso("Solo podés crear turnos en tu propia agenda.")

    def accion():
        cliente = db.session.get(Usuario, cliente_dni)
        if cliente is None or cliente.rol != "cliente":
            raise ErrorNegocio("No existe un paciente con ese DNI.")
        if not cliente.activo:
            raise ErrorNegocio("La cuenta del paciente está desactivada.")
        servicio = _servicio_activo(servicio_id)
        if servicio is None:
            raise ErrorNegocio("El servicio elegido no está disponible.")

        profesional = _bloquear(profesional_dni, cliente_dni)
        if profesional is None or not profesional.usuario.activo:
            raise ErrorNegocio("El profesional elegido no está disponible.")

        hora_fin = _validar_horario(profesional, servicio, fecha, hora_inicio, cliente_dni)
        turno = Turno(
            cliente_dni=cliente_dni, profesional_dni=profesional_dni, servicio_id=servicio.id,
            fecha=fecha, hora_inicio=hora_inicio, hora_fin=hora_fin, estado="pendiente",
        )
        db.session.add(turno)
        return turno

    return _ejecutar(accion)


def _verificar_modificable(actor, turno):
    """Quién puede cancelar o reprogramar: personal siempre, profesional y paciente los propios."""
    if not puede_ver(actor, turno):
        raise ErrorPermiso("No podés modificar este turno.")
    if not turno.activo:
        raise ErrorNegocio("Este turno ya está finalizado y no se puede modificar.")


def reprogramar(actor, turno_id, *, fecha, hora_inicio):
    """Cambia fecha y hora del mismo turno. Vuelve a 'pendiente' para que se confirme otra vez."""

    def accion():
        turno = obtener_turno(actor, turno_id)
        _verificar_modificable(actor, turno)
        if _ya_empezo(turno.fecha, turno.hora_inicio):
            raise ErrorNegocio("No se puede reprogramar un turno que ya empezó.")
        if not turno.servicio.activo:
            raise ErrorNegocio("El servicio de este turno ya no se ofrece.")

        profesional = _bloquear(turno.profesional_dni, turno.cliente_dni)
        if not profesional.usuario.activo:
            raise ErrorNegocio("El profesional ya no está disponible.")
        hora_fin = _validar_horario(
            profesional, turno.servicio, fecha, hora_inicio, turno.cliente_dni, excluir_turno_id=turno.id
        )
        turno.fecha, turno.hora_inicio, turno.hora_fin = fecha, hora_inicio, hora_fin
        turno.estado = "pendiente"
        return turno

    return _ejecutar(accion)


def cancelar(actor, turno_id):
    def accion():
        turno = obtener_turno(actor, turno_id)
        _verificar_modificable(actor, turno)
        if actor.rol == "cliente" and _ya_empezo(turno.fecha, turno.hora_inicio):
            raise ErrorNegocio("No podés cancelar un turno que ya pasó. Comunicate con la clínica.")
        turno.estado = "cancelado"
        return turno

    return _ejecutar(accion)


def confirmar(actor, turno_id):
    def accion():
        turno = obtener_turno(actor, turno_id)
        if actor.rol == "cliente":
            raise ErrorPermiso("Los turnos los confirma la clínica.")
        if turno.estado != "pendiente":
            raise ErrorNegocio("Solo se pueden confirmar turnos pendientes.")
        turno.estado = "confirmado"
        return turno

    return _ejecutar(accion)


def marcar_atendido(actor, turno_id):
    def accion():
        turno = obtener_turno(actor, turno_id)
        if actor.rol not in ("admin", "profesional"):
            raise ErrorPermiso("Solo el profesional o la administración marcan un turno como atendido.")
        if turno.estado != "confirmado":
            raise ErrorNegocio("Solo se pueden marcar como atendidos los turnos confirmados.")
        if turno.fecha > hoy():
            raise ErrorNegocio("Un turno futuro todavía no puede estar atendido.")
        turno.estado = "atendido"
        return turno

    return _ejecutar(accion)


def acciones_permitidas(actor, turno) -> set:
    """Qué botones mostrarle a este usuario para este turno.

    Es solo para la interfaz: cada acción vuelve a validar permisos al ejecutarse.
    """
    acciones = set()
    if not puede_ver(actor, turno):
        return acciones
    empezo = _ya_empezo(turno.fecha, turno.hora_inicio)
    if turno.activo:
        if not (actor.rol == "cliente" and empezo):
            acciones.add("cancelar")
        if not empezo and turno.servicio.activo:
            acciones.add("reprogramar")
    if turno.estado == "pendiente" and actor.rol != "cliente":
        acciones.add("confirmar")
    if turno.estado == "confirmado" and actor.rol in ("admin", "profesional") and turno.fecha <= hoy():
        acciones.add("atender")
    return acciones
