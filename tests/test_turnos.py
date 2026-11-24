"""Reglas del sistema de turnos: disponibilidad, reservas, estados y permisos."""
from datetime import time, timedelta
from types import SimpleNamespace

import pytest

from app.extensions import db
from app.models import HorarioProfesional, Servicio, Turno, Usuario
from app.services import agenda_service, turnos_service as ts
from app.services.errores import ErrorNegocio, ErrorPermiso
from app.utils.fechas import hoy
from tests.conftest import iniciar_sesion


def manana():
    return hoy() + timedelta(days=1)


@pytest.fixture
def esc(app, crear_usuario):
    """Escenario: dos profesionales que atienden todos los días de 9 a 13, dos pacientes y dos servicios."""
    e = SimpleNamespace(
        admin=crear_usuario("10000001", "admin"),
        recepcion=crear_usuario("20000001", "recepcion"),
        prof=crear_usuario("30000001", "profesional"),
        prof2=crear_usuario("30000002", "profesional"),
        cliente=crear_usuario("40000001", "cliente"),
        cliente2=crear_usuario("40000002", "cliente"),
    )
    for dni in ("30000001", "30000002"):
        for dia in range(7):
            db.session.add(HorarioProfesional(profesional_dni=dni, dia_semana=dia,
                                              hora_inicio=time(9), hora_fin=time(13)))
    e.corto = Servicio(nombre="Consulta", duracion_minutos=30)
    e.largo = Servicio(nombre="Arreglo", duracion_minutos=60)
    db.session.add_all([e.corto, e.largo])
    db.session.commit()
    return e


def reservar(esc, actor=None, cliente=None, prof="30000001", servicio=None, fecha=None, hora=time(10)):
    return ts.reservar(
        actor or esc.admin,
        cliente_dni=(cliente or esc.cliente).dni,
        profesional_dni=prof,
        servicio_id=(servicio or esc.corto).id,
        fecha=fecha or manana(),
        hora_inicio=hora,
    )


def horas(*valores):
    return [time(*map(int, v.split(":"))) for v in valores]


# ---------- Disponibilidad ----------

def test_disponibilidad_en_bloques_de_30_que_entran_completos(esc):
    libres_30 = ts.horarios_disponibles("30000001", esc.corto.id, manana())
    libres_60 = ts.horarios_disponibles("30000001", esc.largo.id, manana())
    assert libres_30 == horas("9:00", "9:30", "10:00", "10:30", "11:00", "11:30", "12:00", "12:30")
    assert libres_60 == horas("9:00", "9:30", "10:00", "10:30", "11:00", "11:30", "12:00")


def test_turno_reservado_desaparece_de_la_disponibilidad(esc):
    reservar(esc, servicio=esc.largo, hora=time(10))  # ocupa 10:00 a 11:00
    libres_30 = ts.horarios_disponibles("30000001", esc.corto.id, manana())
    libres_60 = ts.horarios_disponibles("30000001", esc.largo.id, manana())
    assert time(10) not in libres_30 and time(10, 30) not in libres_30
    assert time(9, 30) in libres_30 and time(11) in libres_30
    assert time(9, 30) not in libres_60  # 9:30-10:30 se pisaría
    # El otro profesional no se ve afectado
    assert time(10) in ts.horarios_disponibles("30000002", esc.corto.id, manana())


def test_sin_disponibilidad_en_fechas_pasadas_ni_con_inactivos(esc):
    assert ts.horarios_disponibles("30000001", esc.corto.id, hoy() - timedelta(days=1)) == []
    esc.corto.activo = False
    esc.prof2.activo = False
    db.session.commit()
    assert ts.horarios_disponibles("30000001", esc.corto.id, manana()) == []
    assert ts.horarios_disponibles("30000002", esc.largo.id, manana()) == []


def test_disponibilidad_de_hoy_no_ofrece_horarios_que_ya_pasaron(esc):
    from app.utils.fechas import ahora
    momento = ahora()
    for libre in ts.horarios_disponibles("30000001", esc.corto.id, hoy()):
        assert libre > momento.time()


# ---------- Reservas ----------

def test_reserva_crea_turno_pendiente_con_uuid_y_hora_fin(esc):
    turno = reservar(esc, servicio=esc.largo, hora=time(11))
    assert len(turno.id) == 36
    assert turno.estado == "pendiente"
    assert turno.hora_fin == time(12)


def test_no_se_permiten_turnos_superpuestos(esc):
    reservar(esc, servicio=esc.largo, hora=time(10))
    with pytest.raises(ErrorNegocio, match="ya fue reservado"):
        reservar(esc, cliente=esc.cliente2, hora=time(10, 30))
    with pytest.raises(ErrorNegocio, match="ya fue reservado"):
        reservar(esc, cliente=esc.cliente2, servicio=esc.largo, hora=time(9, 30))
    assert Turno.query.count() == 1


def test_turnos_contiguos_si_se_permiten(esc):
    reservar(esc, hora=time(10))
    reservar(esc, cliente=esc.cliente2, hora=time(10, 30))
    assert Turno.query.count() == 2


def test_cancelar_libera_el_horario(esc):
    turno = reservar(esc, hora=time(10))
    ts.cancelar(esc.admin, turno.id)
    assert time(10) in ts.horarios_disponibles("30000001", esc.corto.id, manana())
    reservar(esc, cliente=esc.cliente2, hora=time(10))


@pytest.mark.parametrize("hora, servicio, mensaje", [
    (time(8, 30), "corto", "no atiende"),
    (time(13), "corto", "no atiende"),
    (time(12, 30), "largo", "no atiende"),   # terminaría 13:30
    (time(9, 15), "corto", "en punto o y media"),
])
def test_reserva_fuera_de_franja_o_desalineada(esc, hora, servicio, mensaje):
    with pytest.raises(ErrorNegocio, match=mensaje):
        reservar(esc, servicio=getattr(esc, servicio), hora=hora)


def test_no_se_reserva_en_el_pasado(esc):
    with pytest.raises(ErrorNegocio, match="ya pasaron"):
        reservar(esc, fecha=hoy() - timedelta(days=1))


def test_paciente_no_puede_tener_dos_turnos_a_la_vez(esc):
    reservar(esc, hora=time(10))
    with pytest.raises(ErrorNegocio, match="otro turno en ese horario"):
        reservar(esc, prof="30000002", hora=time(10))


def test_reserva_valida_paciente_servicio_y_profesional(esc):
    with pytest.raises(ErrorNegocio, match="No existe un paciente"):
        reservar(esc, cliente=esc.recepcion)
    esc.cliente.activo = False
    db.session.commit()
    with pytest.raises(ErrorNegocio, match="desactivada"):
        reservar(esc)
    esc.largo.activo = False
    db.session.commit()
    with pytest.raises(ErrorNegocio, match="servicio"):
        reservar(esc, cliente=esc.cliente2, servicio=esc.largo)
    esc.prof.activo = False
    db.session.commit()
    with pytest.raises(ErrorNegocio, match="profesional"):
        reservar(esc, cliente=esc.cliente2)


# ---------- Permisos ----------

def test_permisos_para_reservar(esc):
    with pytest.raises(ErrorPermiso):
        reservar(esc, actor=esc.cliente, cliente=esc.cliente2)
    with pytest.raises(ErrorPermiso):
        reservar(esc, actor=esc.prof, prof="30000002")
    assert reservar(esc, actor=esc.cliente, hora=time(9))
    assert reservar(esc, actor=esc.prof, cliente=esc.cliente2, hora=time(9, 30))
    assert reservar(esc, actor=esc.recepcion, cliente=esc.cliente2, hora=time(10))


def test_cada_rol_solo_ve_y_modifica_lo_suyo(esc):
    propio = reservar(esc, hora=time(9))
    ajeno = reservar(esc, cliente=esc.cliente2, prof="30000002", hora=time(9))

    assert ts.turnos_visibles(esc.cliente).all() == [propio]
    assert ts.turnos_visibles(esc.prof).all() == [propio]
    assert len(ts.turnos_visibles(esc.recepcion).all()) == 2

    for actor in (esc.cliente, esc.prof):
        with pytest.raises(ErrorPermiso):
            ts.obtener_turno(actor, ajeno.id)
        with pytest.raises(ErrorPermiso):
            ts.cancelar(actor, ajeno.id)
        with pytest.raises(ErrorPermiso):
            ts.reprogramar(actor, ajeno.id, fecha=manana(), hora_inicio=time(11))


def test_quien_puede_confirmar_y_atender(esc):
    turno = reservar(esc, hora=time(9))
    with pytest.raises(ErrorPermiso):
        ts.confirmar(esc.cliente, turno.id)
    ts.confirmar(esc.prof, turno.id)
    with pytest.raises(ErrorPermiso):
        ts.marcar_atendido(esc.recepcion, turno.id)
    with pytest.raises(ErrorPermiso):
        ts.marcar_atendido(esc.cliente, turno.id)


# ---------- Estados ----------

def _turno_de_hoy_temprano(esc, estado):
    """Turno de hoy a las 00:00 cargado directo (no se puede reservar en el pasado)."""
    turno = Turno(cliente_dni=esc.cliente.dni, profesional_dni="30000001", servicio_id=esc.corto.id,
                  fecha=hoy(), hora_inicio=time(0), hora_fin=time(0, 30), estado=estado)
    db.session.add(turno)
    db.session.commit()
    return turno


def test_transiciones_de_estado(esc):
    turno = reservar(esc, hora=time(9))
    with pytest.raises(ErrorNegocio, match="confirmados"):
        ts.marcar_atendido(esc.admin, turno.id)          # pendiente -> atendido no
    ts.confirmar(esc.recepcion, turno.id)
    with pytest.raises(ErrorNegocio, match="pendientes"):
        ts.confirmar(esc.recepcion, turno.id)            # ya confirmado
    with pytest.raises(ErrorNegocio, match="futuro"):
        ts.marcar_atendido(esc.prof, turno.id)           # todavía no ocurrió
    ts.cancelar(esc.cliente, turno.id)
    with pytest.raises(ErrorNegocio, match="finalizado"):
        ts.cancelar(esc.admin, turno.id)                 # cancelado es final
    with pytest.raises(ErrorNegocio, match="pendientes"):
        ts.confirmar(esc.admin, turno.id)


def test_marcar_atendido_un_turno_de_hoy(esc):
    turno = _turno_de_hoy_temprano(esc, "confirmado")
    ts.marcar_atendido(esc.prof, turno.id)
    assert turno.estado == "atendido"
    with pytest.raises(ErrorNegocio, match="finalizado"):
        ts.cancelar(esc.admin, turno.id)


def test_paciente_no_cancela_turnos_pasados_pero_el_personal_si(esc):
    turno = _turno_de_hoy_temprano(esc, "pendiente")
    with pytest.raises(ErrorNegocio, match="ya pasó"):
        ts.cancelar(esc.cliente, turno.id)
    ts.cancelar(esc.recepcion, turno.id)
    assert turno.estado == "cancelado"


# ---------- Reprogramación ----------

def test_reprogramar_mantiene_el_id_y_vuelve_a_pendiente(esc):
    turno = reservar(esc, servicio=esc.largo, hora=time(10))
    ts.confirmar(esc.admin, turno.id)
    id_original = turno.id
    # 10:30-11:30 se pisa solo consigo mismo, así que se permite.
    ts.reprogramar(esc.cliente, turno.id, fecha=manana(), hora_inicio=time(10, 30))
    assert turno.id == id_original
    assert (turno.hora_inicio, turno.hora_fin, turno.estado) == (time(10, 30), time(11, 30), "pendiente")
    assert Turno.query.count() == 1


def test_reprogramar_valida_disponibilidad(esc):
    turno = reservar(esc, hora=time(9))
    reservar(esc, cliente=esc.cliente2, hora=time(11))
    with pytest.raises(ErrorNegocio, match="ya fue reservado"):
        ts.reprogramar(esc.cliente, turno.id, fecha=manana(), hora_inicio=time(11))
    with pytest.raises(ErrorNegocio, match="no atiende"):
        ts.reprogramar(esc.cliente, turno.id, fecha=manana(), hora_inicio=time(14))
    assert turno.hora_inicio == time(9)  # no cambió


def test_disponibilidad_al_reprogramar_incluye_el_horario_propio(esc):
    turno = reservar(esc, hora=time(10))
    assert time(10) not in ts.horarios_disponibles("30000001", esc.corto.id, manana())
    assert time(10) in ts.horarios_disponibles("30000001", esc.corto.id, manana(), turno.id)


# ---------- Servicios y franjas ----------

def test_franjas_no_se_superponen_y_deben_estar_alineadas(esc):
    with pytest.raises(ErrorNegocio, match="superpone"):
        agenda_service.agregar_franja("30000001", dia_semana=0, hora_inicio=time(12), hora_fin=time(15))
    with pytest.raises(ErrorNegocio, match="en punto o y media"):
        agenda_service.agregar_franja("30000001", dia_semana=0, hora_inicio=time(14, 10), hora_fin=time(15))
    with pytest.raises(ErrorNegocio, match="posterior"):
        agenda_service.agregar_franja("30000001", dia_semana=0, hora_inicio=time(16), hora_fin=time(15))
    agenda_service.agregar_franja("30000001", dia_semana=0, hora_inicio=time(13), hora_fin=time(15))


def test_no_se_borra_una_franja_con_turnos_futuros(esc):
    reservar(esc, hora=time(10))
    franja = HorarioProfesional.query.filter_by(
        profesional_dni="30000001", dia_semana=manana().weekday()).one()
    with pytest.raises(ErrorNegocio, match="turno"):
        agenda_service.eliminar_franja(franja.id)
    otra = HorarioProfesional.query.filter_by(
        profesional_dni="30000001", dia_semana=(manana().weekday() + 1) % 7).one()
    agenda_service.eliminar_franja(otra.id)


def test_servicios_validan_nombre_y_duracion(esc):
    with pytest.raises(ErrorNegocio, match="30, 60 o 90"):
        agenda_service.crear_servicio(nombre="Implante", descripcion="", duracion_minutos=45)
    with pytest.raises(ErrorNegocio, match="Ya existe"):
        agenda_service.crear_servicio(nombre="consulta", descripcion="", duracion_minutos=30)
    s = agenda_service.crear_servicio(nombre="Implante", descripcion="", duracion_minutos=90)
    agenda_service.cambiar_estado_servicio(s.id, False)
    assert s not in agenda_service.listar_servicios(solo_activos=True)


# ---------- Rutas HTTP ----------

def test_paciente_reserva_desde_el_formulario(client, esc):
    iniciar_sesion(client, "40000001")
    respuesta = client.post("/turnos/nuevo", data={
        "cliente_dni": "40000002",  # se ignora: un paciente siempre reserva para sí
        "profesional_dni": "30000001", "servicio_id": esc.corto.id,
        "fecha": manana().isoformat(), "hora": "09:30",
    })
    assert respuesta.status_code == 302
    turno = Turno.query.one()
    assert turno.cliente_dni == "40000001" and turno.hora_inicio == time(9, 30)


def test_formulario_muestra_error_si_el_horario_esta_ocupado(client, esc):
    reservar(esc, cliente=esc.cliente2, hora=time(9, 30))
    iniciar_sesion(client, "40000001")
    respuesta = client.post("/turnos/nuevo", data={
        "profesional_dni": "30000001", "servicio_id": esc.corto.id,
        "fecha": manana().isoformat(), "hora": "09:30",
    })
    assert respuesta.status_code == 200
    assert "ya fue reservado" in respuesta.get_data(as_text=True)


def test_api_disponibilidad(client, esc):
    reservar(esc, hora=time(9))
    iniciar_sesion(client, "40000002")
    datos = client.get("/api/disponibilidad", query_string={
        "profesional": "30000001", "servicio": esc.corto.id, "fecha": manana().isoformat(),
    }).get_json()
    assert "09:00" not in datos["horarios"] and "09:30" in datos["horarios"]
    assert client.get("/api/disponibilidad?fecha=mal").status_code == 400


def test_api_no_expone_turnos_ajenos(client, esc):
    ajeno = reservar(esc, hora=time(9))
    iniciar_sesion(client, "40000002")
    respuesta = client.get("/api/disponibilidad", query_string={"fecha": manana().isoformat(), "excluir": ajeno.id})
    assert respuesta.status_code == 403


def test_api_requiere_sesion(client, esc):
    assert client.get(f"/api/disponibilidad?fecha={manana()}").status_code == 302


def test_rutas_de_estado_validan_permisos(client, esc):
    turno = reservar(esc, hora=time(9))
    iniciar_sesion(client, "40000001")
    assert client.post(f"/turnos/{turno.id}/confirmar").status_code == 403
    assert client.post("/turnos/no-existe/cancelar").status_code == 404
    assert client.post(f"/turnos/{turno.id}/inventada").status_code == 404
    assert client.post(f"/turnos/{turno.id}/cancelar").status_code == 302
    assert db.session.get(Turno, turno.id).estado == "cancelado"


def test_listado_muestra_solo_turnos_propios(client, esc):
    reservar(esc, hora=time(9))
    otro = reservar(esc, cliente=esc.cliente2, prof="30000002", hora=time(9))
    otro.cliente.nombre = "Nombreajeno"
    db.session.commit()
    iniciar_sesion(client, "40000001")
    html = client.get("/turnos/").get_data(as_text=True)
    assert "Nombreajeno" not in html
    assert client.get(f"/turnos/{otro.id}/reprogramar").status_code == 403


def test_gestion_de_servicios_y_horarios_solo_admin(client, esc):
    iniciar_sesion(client, "20000001")
    for ruta in ("/admin/servicios", "/admin/horarios", "/admin/horarios/30000001"):
        assert client.get(ruta).status_code == 403
    assert client.post(f"/admin/servicios/{esc.corto.id}/desactivar").status_code == 403
    client.post("/logout")

    iniciar_sesion(client, "10000001")
    assert client.get("/admin/servicios").status_code == 200
    client.post("/admin/servicios", data={"nombre": "Implante", "descripcion": "", "duracion_minutos": 90})
    assert Servicio.query.filter_by(nombre="Implante").one().duracion_minutos == 90
    client.post(f"/admin/servicios/{esc.corto.id}/desactivar")
    assert db.session.get(Servicio, esc.corto.id).activo is False
    client.post("/admin/horarios/30000001", data={"dia_semana": 0, "hora_inicio": "14:00", "hora_fin": "18:00"})
    assert HorarioProfesional.query.filter_by(profesional_dni="30000001", hora_inicio=time(14)).count() == 1


def test_paginas_de_turnos_cargan_para_cada_rol(client, esc):
    reservar(esc, hora=time(9))
    for dni in ("10000001", "20000001", "30000001", "40000001"):
        iniciar_sesion(client, dni)
        for ruta in ("/turnos/", "/turnos/?periodo=pasados&estado=pendiente", "/turnos/nuevo"):
            assert client.get(ruta).status_code == 200, (dni, ruta)
        client.post("/logout")
    assert db.session.get(Usuario, "40000001")
