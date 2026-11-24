"""Gestión de servicios odontológicos y franjas horarias de los profesionales."""
from datetime import datetime

from sqlalchemy import func

from app.extensions import db
from app.models import DIAS_SEMANA, ESTADOS_ACTIVOS, HorarioProfesional, Profesional, Servicio, Turno, Usuario
from app.models.servicio import DURACIONES_PERMITIDAS
from app.services.errores import ErrorNegocio, NoEncontrado
from app.utils.fechas import ahora

# ---------------------------------------------------------------------------
# Servicios
# ---------------------------------------------------------------------------


def listar_servicios(solo_activos=False):
    consulta = Servicio.query
    if solo_activos:
        consulta = consulta.filter_by(activo=True)
    return consulta.order_by(Servicio.nombre).all()


def obtener_servicio(servicio_id):
    servicio = db.session.get(Servicio, servicio_id)
    if servicio is None:
        raise NoEncontrado("El servicio no existe.")
    return servicio


def _validar_servicio(nombre, duracion_minutos, servicio_id=None):
    nombre = (nombre or "").strip()
    if not 2 <= len(nombre) <= 80:
        raise ErrorNegocio("El nombre debe tener entre 2 y 80 caracteres.")
    if duracion_minutos not in DURACIONES_PERMITIDAS:
        raise ErrorNegocio("La duración debe ser de 30, 60 o 90 minutos.")
    repetido = Servicio.query.filter(func.lower(Servicio.nombre) == nombre.lower())
    if servicio_id is not None:
        repetido = repetido.filter(Servicio.id != servicio_id)
    if repetido.first() is not None:
        raise ErrorNegocio("Ya existe un servicio con ese nombre.")
    return nombre


def crear_servicio(*, nombre, descripcion, duracion_minutos):
    nombre = _validar_servicio(nombre, duracion_minutos)
    servicio = Servicio(nombre=nombre, descripcion=(descripcion or "").strip() or None,
                        duracion_minutos=duracion_minutos, activo=True)
    db.session.add(servicio)
    db.session.commit()
    return servicio


def editar_servicio(servicio_id, *, nombre, descripcion, duracion_minutos):
    """La duración nueva solo afecta a los turnos futuros; los ya reservados conservan su horario."""
    servicio = obtener_servicio(servicio_id)
    servicio.nombre = _validar_servicio(nombre, duracion_minutos, servicio_id)
    servicio.descripcion = (descripcion or "").strip() or None
    servicio.duracion_minutos = duracion_minutos
    db.session.commit()
    return servicio


def cambiar_estado_servicio(servicio_id, activo: bool):
    """Desactivar oculta el servicio para reservas nuevas. No se borra: tiene turnos históricos."""
    servicio = obtener_servicio(servicio_id)
    servicio.activo = activo
    db.session.commit()
    return servicio


# ---------------------------------------------------------------------------
# Franjas horarias
# ---------------------------------------------------------------------------


def listar_profesionales(solo_activos=False):
    consulta = Profesional.query.join(Usuario)
    if solo_activos:
        consulta = consulta.filter(Usuario.activo.is_(True))
    return consulta.order_by(Usuario.apellido, Usuario.nombre).all()


def resumen_dias(profesional) -> str:
    """'Lunes a viernes', 'Martes, jueves y sábado' o 'Sin horarios cargados'."""
    dias = sorted({h.dia_semana for h in profesional.horarios})
    if not dias:
        return "Sin horarios cargados"
    nombres = [DIAS_SEMANA[d] if i == 0 else DIAS_SEMANA[d].lower() for i, d in enumerate(dias)]
    if len(dias) >= 3 and dias == list(range(dias[0], dias[-1] + 1)):
        return f"{nombres[0]} a {nombres[-1]}"
    if len(nombres) == 1:
        return nombres[0]
    return ", ".join(nombres[:-1]) + " y " + nombres[-1]


def rango_horario(profesional) -> str:
    """'9 a 19 h' (desde la franja más temprana hasta la más tardía)."""
    if not profesional.horarios:
        return ""
    inicio = min(h.hora_inicio for h in profesional.horarios)
    fin = max(h.hora_fin for h in profesional.horarios)
    formato = lambda t: f"{t.hour}" if t.minute == 0 else f"{t.hour}:{t.minute:02d}"
    return f"{formato(inicio)} a {formato(fin)} h"


def obtener_profesional(dni):
    profesional = db.session.get(Profesional, dni)
    if profesional is None:
        raise NoEncontrado("El profesional no existe.")
    return profesional


def agregar_franja(profesional_dni, *, dia_semana, hora_inicio, hora_fin):
    obtener_profesional(profesional_dni)
    if dia_semana not in range(7):
        raise ErrorNegocio("Día de la semana inválido.")
    if hora_fin <= hora_inicio:
        raise ErrorNegocio("La hora de fin debe ser posterior a la de inicio.")
    if hora_inicio.minute % 30 or hora_fin.minute % 30:
        raise ErrorNegocio("Las franjas empiezan y terminan en punto o y media.")

    se_pisa = HorarioProfesional.query.filter(
        HorarioProfesional.profesional_dni == profesional_dni,
        HorarioProfesional.dia_semana == dia_semana,
        HorarioProfesional.hora_inicio < hora_fin,
        HorarioProfesional.hora_fin > hora_inicio,
    ).first()
    if se_pisa is not None:
        raise ErrorNegocio("La franja se superpone con otra del mismo día.")

    franja = HorarioProfesional(profesional_dni=profesional_dni, dia_semana=dia_semana,
                                hora_inicio=hora_inicio, hora_fin=hora_fin)
    db.session.add(franja)
    db.session.commit()
    return franja


def eliminar_franja(franja_id):
    """No se permite borrar una franja que tiene turnos futuros activos dentro."""
    franja = db.session.get(HorarioProfesional, franja_id)
    if franja is None:
        raise NoEncontrado("La franja no existe.")

    momento = ahora()
    futuros = [
        t for t in Turno.query.filter(
            Turno.profesional_dni == franja.profesional_dni,
            Turno.estado.in_(ESTADOS_ACTIVOS),
            Turno.fecha >= momento.date(),
            Turno.hora_inicio >= franja.hora_inicio,
            Turno.hora_fin <= franja.hora_fin,
        )
        if t.fecha.weekday() == franja.dia_semana and datetime.combine(t.fecha, t.hora_inicio) > momento
    ]
    if futuros:
        raise ErrorNegocio(
            f"Hay {len(futuros)} turno(s) futuro(s) en esta franja. Reprogramalos o cancelalos antes de borrarla."
        )
    profesional_dni = franja.profesional_dni
    db.session.delete(franja)
    db.session.commit()
    return profesional_dni
