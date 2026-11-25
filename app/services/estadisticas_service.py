"""Resúmenes para los paneles: estadísticas del admin y agendas del día.

Todo se calcula con consultas agregadas (COUNT ... GROUP BY) en la base, no en Python.
"""
from datetime import timedelta

from sqlalchemy import func

from app.extensions import db
from app.models import ESTADOS, ESTADOS_ACTIVOS, Profesional, Turno, Usuario
from app.services import turnos_service
from app.utils.fechas import hoy


def _rango_mes(dia):
    primero = dia.replace(day=1)
    siguiente = (primero + timedelta(days=32)).replace(day=1)
    return primero, siguiente


def resumen_admin():
    """Cifras del panel de administración."""
    dia = hoy()
    primero, siguiente = _rango_mes(dia)
    en_el_mes = (Turno.fecha >= primero, Turno.fecha < siguiente)

    por_estado = dict(
        db.session.query(Turno.estado, func.count(Turno.id))
        .filter(*en_el_mes)
        .group_by(Turno.estado)
        .all()
    )
    por_profesional = (
        db.session.query(Profesional, func.count(Turno.id))
        .join(Usuario, Usuario.dni == Profesional.dni)
        .outerjoin(
            Turno,
            (Turno.profesional_dni == Profesional.dni)
            & en_el_mes[0] & en_el_mes[1]
            & (Turno.estado != "cancelado"),
        )
        .filter(Usuario.activo.is_(True))
        .group_by(Profesional.dni)
        .order_by(func.count(Turno.id).desc(), Usuario.apellido)
        .all()
    )
    return {
        "pacientes": Usuario.query.filter_by(rol="cliente", activo=True).count(),
        "profesionales": Usuario.query.filter_by(rol="profesional", activo=True).count(),
        "turnos_hoy": Turno.query.filter(Turno.fecha == dia, Turno.estado != "cancelado").count(),
        "turnos_mes": sum(v for k, v in por_estado.items() if k != "cancelado"),
        "por_estado": [(estado, por_estado.get(estado, 0)) for estado in ESTADOS],
        "por_profesional": por_profesional,
        "pendientes": Turno.query.filter(Turno.estado == "pendiente", Turno.fecha >= dia).count(),
        "avisos": profesionales_inactivos_con_turnos(),
        "mes": primero,
    }


def profesionales_inactivos_con_turnos():
    """Profesionales desactivados que todavía tienen turnos futuros sin cancelar."""
    return (
        db.session.query(Profesional, func.count(Turno.id))
        .join(Usuario, Usuario.dni == Profesional.dni)
        .join(Turno, Turno.profesional_dni == Profesional.dni)
        .filter(
            Usuario.activo.is_(False),
            Turno.fecha >= hoy(),
            Turno.estado.in_(ESTADOS_ACTIVOS),
        )
        .group_by(Profesional.dni)
        .all()
    )


def agenda_del_dia(actor, dia=None):
    """Turnos no cancelados de un día, dentro de lo que el usuario puede ver."""
    dia = dia or hoy()
    return (
        turnos_service.turnos_visibles(actor)
        .filter(Turno.fecha == dia, Turno.estado != "cancelado")
        .all()
    )


RANGOS = {"hoy": "Hoy", "semana": "Próximos 7 días", "mes": "Este mes"}


def agenda_rango(actor, rango="hoy"):
    """Turnos no cancelados de hoy, de los próximos 7 días o de lo que queda del mes."""
    dia = hoy()
    if rango == "semana":
        hasta = dia + timedelta(days=6)
    elif rango == "mes":
        hasta = _rango_mes(dia)[1] - timedelta(days=1)
    else:
        hasta = dia
    return (
        turnos_service.turnos_visibles(actor)
        .filter(Turno.fecha >= dia, Turno.fecha <= hasta, Turno.estado != "cancelado")
        .all()
    )


def pendientes_de_confirmar(actor, dias=7, limite=8):
    """Turnos pendientes de los próximos días (para recepción y profesionales)."""
    dia = hoy()
    consulta = turnos_service.turnos_visibles(actor).filter(
        Turno.estado == "pendiente", Turno.fecha >= dia, Turno.fecha <= dia + timedelta(days=dias)
    )
    return consulta.count(), consulta.limit(limite).all()


def proximos(actor, limite=6):
    """Próximos turnos activos que todavía no empezaron."""
    candidatos = (
        turnos_service.turnos_visibles(actor)
        .filter(Turno.fecha >= hoy(), Turno.estado.in_(ESTADOS_ACTIVOS))
        .limit(limite + 8)
        .all()
    )
    return [t for t in candidatos if not turnos_service.ya_empezo(t)][:limite]
