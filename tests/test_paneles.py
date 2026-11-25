"""Fase 5: paneles por rol, gestión de usuarios, datos propios, calendario y búsqueda de pacientes."""
from datetime import timedelta

import pytest

from app.extensions import db
from app.models import Turno, Usuario
from app.services import estadisticas_service, usuarios_service
from app.services.errores import ErrorNegocio, ErrorPermiso
from app.utils.fechas import hoy
from tests.conftest import PASSWORD, iniciar_sesion
from tests.test_turnos import esc, manana, reservar  # noqa: F401  (fixture y helpers compartidos)


def entrar(client, usuario):
    iniciar_sesion(client, usuario.dni)
    return client


# ---------- Paneles ----------

@pytest.mark.parametrize("dni, ruta, texto", [
    ("10000001", "/admin/", "Pacientes activos"),
    ("20000001", "/recepcion/", "Buscar paciente"),
    ("30000001", "/profesional/", "Tu consultorio"),
    ("40000001", "/cliente/", "Reservá tu primer turno"),
])
def test_cada_rol_ve_su_panel(client, esc, dni, ruta, texto):
    iniciar_sesion(client, dni)
    respuesta = client.get(ruta)
    assert respuesta.status_code == 200
    assert texto in respuesta.get_data(as_text=True)


def test_estadisticas_del_admin_cuentan_turnos_reales(esc):
    reservar(esc)  # mañana, pendiente
    t = reservar(esc, cliente=esc.cliente2, hora=Turno.query.first().hora_fin)
    t.estado = "cancelado"
    db.session.commit()
    resumen = estadisticas_service.resumen_admin()
    assert resumen["pacientes"] == 2
    assert resumen["profesionales"] == 2
    assert resumen["pendientes"] == 1
    estados = dict(resumen["por_estado"])
    if manana().month == hoy().month:
        assert estados["pendiente"] == 1 and estados["cancelado"] == 1
        assert resumen["turnos_mes"] == 1  # los cancelados no cuentan


def test_agenda_del_dia_respeta_lo_que_ve_cada_rol(esc):
    turno = reservar(esc)
    turno.fecha = hoy()
    db.session.commit()
    assert estadisticas_service.agenda_del_dia(esc.prof) == [turno]
    assert estadisticas_service.agenda_del_dia(esc.prof2) == []
    assert estadisticas_service.agenda_del_dia(esc.cliente2) == []
    assert estadisticas_service.agenda_del_dia(esc.recepcion) == [turno]


# ---------- Gestión de usuarios: permisos ----------

@pytest.mark.parametrize("dni", ["30000001", "40000001"])
def test_profesional_y_cliente_no_entran_a_usuarios(client, esc, dni):
    iniciar_sesion(client, dni)
    assert client.get("/usuarios/").status_code == 403
    assert client.get("/usuarios/nuevo").status_code == 403


def test_recepcion_solo_gestiona_pacientes(client, esc):
    entrar(client, esc.recepcion)
    assert client.get("/usuarios/40000001").status_code == 200
    assert client.get("/usuarios/10000001").status_code == 403
    assert client.get("/usuarios/30000001").status_code == 403
    pagina = client.get("/usuarios/").get_data(as_text=True)
    assert "40000001" in pagina and "10000001" not in pagina


def test_recepcion_no_puede_crear_empleados(esc):
    with pytest.raises(ErrorPermiso):
        usuarios_service.crear_cuenta(
            esc.recepcion, rol="admin", dni="50000001", nombre="Otra", apellido="Admin",
            email="otra@correo.test", telefono=None,
        )
    assert db.session.get(Usuario, "50000001") is None


def test_recepcion_no_desactiva_ni_restablece(client, esc):
    entrar(client, esc.recepcion)
    assert client.post("/usuarios/40000001/desactivar").status_code == 403
    assert client.post("/usuarios/40000001/restablecer").status_code == 403
    assert db.session.get(Usuario, "40000001").activo


# ---------- Alta de cuentas ----------

def test_recepcion_registra_paciente_con_clave_temporal(client, esc):
    entrar(client, esc.recepcion)
    respuesta = client.post("/usuarios/nuevo", data={
        "rol": "cliente", "dni": "45.123.456", "nombre": "Rosa", "apellido": "Luna",
        "email": "rosa@correo.test", "telefono": "",
    })
    assert respuesta.status_code == 200
    assert respuesta.headers["Cache-Control"] == "no-store"
    nuevo = db.session.get(Usuario, "45123456")
    assert nuevo.rol == "cliente" and nuevo.debe_cambiar_password
    # La contraseña temporal se muestra en la página y es la que funciona.
    html = respuesta.get_data(as_text=True)
    inicio = html.index('class="clave numeros">') + len('class="clave numeros">')
    temporal = html[inicio:html.index("<", inicio)]
    assert nuevo.check_password(temporal)


def test_admin_crea_profesional_con_sus_datos(client, esc):
    entrar(client, esc.admin)
    client.post("/usuarios/nuevo", data={
        "rol": "profesional", "dni": "30000009", "nombre": "Pablo", "apellido": "Sosa",
        "email": "pablo@correo.test", "especialidad": "Periodoncia", "matricula_ficticia": "mn 999",
    })
    nuevo = db.session.get(Usuario, "30000009")
    assert nuevo.rol == "profesional"
    assert nuevo.profesional.especialidad == "Periodoncia"
    assert nuevo.profesional.matricula_ficticia == "MN 999"


def test_profesional_sin_especialidad_no_se_crea(esc):
    with pytest.raises(ErrorNegocio):
        usuarios_service.crear_cuenta(
            esc.admin, rol="profesional", dni="30000009", nombre="Pablo", apellido="Sosa",
            email="pablo@correo.test", telefono=None, especialidad="", matricula_ficticia="",
        )


# ---------- Búsqueda ----------

def test_busqueda_por_nombre_y_por_dni(esc):
    esc.cliente.nombre, esc.cliente.apellido = "Martín", "Gómez"
    db.session.commit()
    assert usuarios_service.buscar_usuarios(esc.admin, "gómez") == [esc.cliente]
    assert usuarios_service.buscar_usuarios(esc.admin, "martín gómez") == [esc.cliente]
    assert usuarios_service.buscar_usuarios(esc.admin, "40.000.001") == [esc.cliente]
    assert esc.admin in usuarios_service.buscar_usuarios(esc.admin, "", rol="admin")
    with pytest.raises(ErrorPermiso):
        usuarios_service.buscar_usuarios(esc.prof, "gómez")


# ---------- Edición y desactivación ----------

def test_admin_edita_datos_y_especialidad(client, esc):
    entrar(client, esc.admin)
    client.post("/usuarios/30000001", data={
        "nombre": "Valeria", "apellido": "Medina", "email": "vm@correo.test",
        "telefono": "11 5555-0000", "especialidad": "Odontopediatría", "descripcion": "",
    })
    prof = db.session.get(Usuario, "30000001")
    assert prof.email == "vm@correo.test" and prof.profesional.especialidad == "Odontopediatría"


def test_no_se_repite_el_email_de_otra_cuenta(esc):
    with pytest.raises(ErrorNegocio):
        usuarios_service.editar_datos(
            esc.admin, esc.cliente.dni, nombre="A", apellido="B",
            email=esc.cliente2.email, telefono=None,
        )


def test_desactivar_profesional_avisa_turnos_futuros_sin_cancelarlos(client, esc):
    turno = reservar(esc)
    entrar(client, esc.admin)
    respuesta = client.post("/usuarios/30000001/desactivar", follow_redirects=True)
    html = respuesta.get_data(as_text=True)
    assert "1 turno futuro sin cancelar" in html
    assert db.session.get(Turno, turno.id).estado == "pendiente"
    assert not db.session.get(Usuario, "30000001").activo
    # El panel del admin también lo avisa.
    assert "está desactivado y todavía tiene 1 turno futuro" in client.get("/admin/").get_data(as_text=True)


def test_cuenta_desactivada_no_inicia_sesion(client, esc):
    usuarios_service.cambiar_estado(esc.admin, esc.cliente.dni, False)
    respuesta = iniciar_sesion(client, esc.cliente.dni, follow_redirects=True)
    assert "Tu cuenta está desactivada" in respuesta.get_data(as_text=True)


def test_admin_no_se_desactiva_a_si_mismo(esc):
    with pytest.raises(ErrorNegocio):
        usuarios_service.cambiar_estado(esc.admin, esc.admin.dni, False)


def test_restablecer_password_obliga_a_cambiarla(client, esc):
    _, temporal = usuarios_service.restablecer_password(esc.admin, esc.cliente.dni)
    assert not esc.cliente.check_password(PASSWORD)
    iniciar_sesion(client, esc.cliente.dni, password=temporal)
    respuesta = client.get("/cliente/")
    assert respuesta.status_code == 302 and "/cambiar-password" in respuesta.headers["Location"]


# ---------- Datos propios ----------

def test_cada_uno_edita_su_contacto(client, esc):
    entrar(client, esc.cliente)
    client.post("/mi-cuenta", data={"email": "nuevo@correo.test", "telefono": "11 4444-0000"})
    usuario = db.session.get(Usuario, esc.cliente.dni)
    assert usuario.email == "nuevo@correo.test" and usuario.telefono == "11 4444-0000"


def test_contacto_propio_no_puede_usar_email_ajeno(client, esc):
    entrar(client, esc.cliente)
    respuesta = client.post("/mi-cuenta", data={"email": esc.cliente2.email}, follow_redirects=True)
    assert "Ya existe otra cuenta con ese email" in respuesta.get_data(as_text=True)


def test_profesional_ve_sus_horarios_en_mis_datos(client, esc):
    entrar(client, esc.prof)
    html = client.get("/mi-cuenta").get_data(as_text=True)
    assert "Horarios de atención" in html and "09:00 a 13:00" in html


# ---------- Confirmar paciente por DNI ----------

def test_api_paciente_devuelve_solo_el_nombre(client, esc):
    entrar(client, esc.prof)
    datos = client.get("/api/paciente?dni=40000001").get_json()
    assert set(datos) == {"dni", "nombre"}
    assert client.get("/api/paciente?dni=10000001").status_code == 404  # no es paciente
    assert client.get("/api/paciente?dni=4000").status_code == 404


def test_api_paciente_prohibida_para_pacientes(client, esc):
    entrar(client, esc.cliente)
    assert client.get("/api/paciente?dni=40000002").status_code == 403


# ---------- Calendario y filtros ----------

def test_calendario_muestra_solo_turnos_visibles(client, esc):
    esc.cliente2.apellido = "Zabala"
    db.session.commit()
    reservar(esc, cliente=esc.cliente2)
    mes = manana().strftime("%Y-%m")
    entrar(client, esc.cliente)
    assert "Zabala" not in client.get(f"/turnos/calendario?mes={mes}").get_data(as_text=True)
    client.post("/logout")
    entrar(client, esc.recepcion)
    assert "Zabala" in client.get(f"/turnos/calendario?mes={mes}").get_data(as_text=True)


def test_calendario_con_mes_invalido_usa_el_actual(client, esc):
    entrar(client, esc.admin)
    assert client.get("/turnos/calendario?mes=cualquiera").status_code == 200


def test_lista_filtra_por_dia_y_paciente(client, esc):
    reservar(esc)
    reservar(esc, cliente=esc.cliente2, fecha=manana() + timedelta(days=1))
    entrar(client, esc.recepcion)
    por_dia = client.get(f"/turnos/?dia={manana().isoformat()}").get_data(as_text=True)
    assert "1 turno." in por_dia
    por_paciente = client.get("/turnos/?paciente=40000002").get_data(as_text=True)
    assert "1 turno." in por_paciente and "40000002" in por_paciente


def test_agenda_del_profesional_por_rango(client, esc):
    turno = reservar(esc)  # mañana
    entrar(client, esc.prof)
    assert "Mi agenda" in client.get("/profesional/").get_data(as_text=True)
    semana = client.get("/profesional/?rango=semana").get_data(as_text=True)
    assert 'aria-current="true">Próximos 7 días' in semana
    assert turno.cliente.nombre_completo in semana
    # Un rango inventado vuelve a "Hoy" en vez de fallar.
    assert 'aria-current="true">Hoy' in client.get("/profesional/?rango=cualquiera").get_data(as_text=True)
