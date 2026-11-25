"""Web pública: muestra los datos reales de la base y sus botones llevan al flujo de reserva."""
from datetime import time

from flask import url_for

from app.extensions import db
from app.models import HorarioProfesional, Servicio
from tests.conftest import iniciar_sesion


def _portada(client):
    respuesta = client.get("/")
    assert respuesta.status_code == 200
    return respuesta.get_data(as_text=True)


def test_portada_lista_servicios_y_profesionales_activos(client, crear_usuario):
    crear_usuario("30000001", "profesional", nombre="Valeria", apellido="Medina")
    crear_usuario("30000002", "profesional", nombre="Diego", apellido="Inactivo").activo = False
    db.session.add_all([
        Servicio(nombre="Limpieza dental", descripcion="Sin sarro.", duracion_minutos=30),
        Servicio(nombre="Blanqueamiento", duracion_minutos=60),
        Servicio(nombre="Servicio retirado", duracion_minutos=30, activo=False),
    ])
    db.session.commit()

    html = _portada(client)
    assert "Limpieza dental" in html and "Blanqueamiento" in html
    assert "60 min" not in html  # la duración no se muestra en la web pública
    assert "Servicio retirado" not in html
    assert "Valeria Medina" in html and "Matrícula MF-30000001" in html
    assert "Diego Inactivo" not in html


def test_sin_sesion_reservar_lleva_al_login_con_destino(app, client, crear_usuario):
    crear_usuario("30000001", "profesional")
    db.session.add(Servicio(nombre="Consulta", duracion_minutos=30))
    db.session.commit()
    html = _portada(client)
    with app.test_request_context():
        general = url_for("auth.login", next=url_for("turnos.nuevo"))
        con_profesional = url_for("auth.login", next=url_for("turnos.nuevo", profesional="30000001"))
    assert f'href="{general}"' in html
    assert f'href="{con_profesional}"' in html
    assert "profesional" in con_profesional


def test_con_sesion_reservar_va_directo_al_formulario(client, crear_usuario):
    crear_usuario("40000001", "cliente")
    crear_usuario("30000001", "profesional")
    db.session.add(Servicio(nombre="Consulta", duracion_minutos=30))
    db.session.commit()
    iniciar_sesion(client, "40000001")
    html = _portada(client)
    assert 'href="/turnos/nuevo?profesional=30000001"' in html
    assert "Mi panel" in html


def test_proximo_libre_solo_si_hay_horarios_reales(client, crear_usuario):
    crear_usuario("30000001", "profesional")
    db.session.add(Servicio(nombre="Consulta", duracion_minutos=30))
    db.session.commit()
    assert "Próximo libre" not in _portada(client)

    for dia in range(7):
        db.session.add(HorarioProfesional(profesional_dni="30000001", dia_semana=dia,
                                          hora_inicio=time(0), hora_fin=time(23, 30)))
    db.session.commit()
    assert "Próximo libre" in _portada(client)


def test_portada_sin_datos_no_se_rompe(client):
    html = _portada(client)
    assert "Estamos actualizando la lista de servicios" in html
