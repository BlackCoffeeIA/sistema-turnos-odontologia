"""Calendario mensual de turnos, según lo que cada rol puede ver."""
import calendar
from collections import defaultdict
from datetime import date, timedelta

from app.models import Turno
from app.services import turnos_service
from app.utils.fechas import hoy


def leer_mes(texto):
    """'2026-11' -> date(2026, 11, 1). Si el texto no es válido, el mes actual."""
    try:
        anio, mes = (int(parte) for parte in (texto or "").split("-"))
        return date(anio, mes, 1)
    except ValueError:
        return hoy().replace(day=1)


def calendario_mes(actor, primero, profesional_dni=None):
    """Semanas del mes (lunes a domingo) con los turnos no cancelados de cada día."""
    semanas = calendar.Calendar(firstweekday=0).monthdatescalendar(primero.year, primero.month)
    desde, hasta = semanas[0][0], semanas[-1][-1]

    consulta = turnos_service.turnos_visibles(actor).filter(
        Turno.fecha >= desde, Turno.fecha <= hasta, Turno.estado != "cancelado"
    )
    # Filtrar por profesional solo tiene sentido para quien ve la agenda general.
    if profesional_dni and actor.rol in turnos_service.ROLES_PERSONAL:
        consulta = consulta.filter(Turno.profesional_dni == profesional_dni)

    por_dia = defaultdict(list)
    for turno in consulta.all():
        por_dia[turno.fecha].append(turno)

    anterior = (primero - timedelta(days=1)).replace(day=1)
    siguiente = (primero + timedelta(days=32)).replace(day=1)
    return {
        "semanas": semanas,
        "por_dia": por_dia,
        "primero": primero,
        "anterior": anterior,
        "siguiente": siguiente,
        "total": sum(len(v) for d, v in por_dia.items() if d.month == primero.month),
    }
