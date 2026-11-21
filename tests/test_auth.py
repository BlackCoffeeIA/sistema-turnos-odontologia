import pytest

from app import create_app
from app.extensions import db
from app.models import Usuario
from app.services import usuarios_service
from config import TestConfig
from tests.conftest import PASSWORD, iniciar_sesion

DATOS_REGISTRO = {
    "dni": "12.345.678",
    "nombre": "Julia",
    "apellido": "Pérez",
    "email": "Julia.Perez@Correo.test",
    "telefono": "11 5555-9999",
    "password": "MiClave123",
    "confirmar": "MiClave123",
}


# ---------- Registro ----------

def test_registro_crea_cliente_con_dni_normalizado_y_password_hasheada(client):
    respuesta = client.post("/registro", data=DATOS_REGISTRO)
    assert respuesta.status_code == 302
    assert respuesta.headers["Location"] == "/cliente/"

    usuario = db.session.get(Usuario, "12345678")
    assert usuario is not None
    assert usuario.rol == "cliente"
    assert usuario.email == "julia.perez@correo.test"
    assert usuario.password_hash != "MiClave123"
    assert usuario.check_password("MiClave123")


@pytest.mark.parametrize("dni", ["123456", "123456789", "12A45678", ""])
def test_registro_rechaza_dni_invalido(client, dni):
    respuesta = client.post("/registro", data={**DATOS_REGISTRO, "dni": dni})
    assert respuesta.status_code == 200
    assert Usuario.query.count() == 0


def test_registro_no_permite_elegir_rol(client):
    client.post("/registro", data={**DATOS_REGISTRO, "rol": "admin"})
    assert db.session.get(Usuario, "12345678").rol == "cliente"


def test_registro_rechaza_dni_o_email_duplicado(client, crear_usuario):
    crear_usuario(dni="12345678")
    respuesta = client.post("/registro", data=DATOS_REGISTRO)
    assert "Ya existe una cuenta con ese DNI" in respuesta.get_data(as_text=True)

    crear_usuario(dni="87654321", email="julia.perez@correo.test")
    respuesta = client.post("/registro", data={**DATOS_REGISTRO, "dni": "11111111"})
    assert "Ya existe una cuenta con ese email" in respuesta.get_data(as_text=True)


def test_registro_rechaza_passwords_distintas(client):
    client.post("/registro", data={**DATOS_REGISTRO, "confirmar": "OtraClave99"})
    assert Usuario.query.count() == 0


# ---------- Login y logout ----------

@pytest.mark.parametrize("rol, destino", [
    ("admin", "/admin/"),
    ("recepcion", "/recepcion/"),
    ("profesional", "/profesional/"),
    ("cliente", "/cliente/"),
])
def test_login_redirige_al_dashboard_de_cada_rol(client, crear_usuario, rol, destino):
    crear_usuario(dni="30000001", rol=rol)
    respuesta = iniciar_sesion(client, "30.000.001")
    assert respuesta.status_code == 302
    assert respuesta.headers["Location"] == destino
    assert client.get(destino).status_code == 200


def test_login_con_password_incorrecta(client, crear_usuario):
    crear_usuario()
    respuesta = iniciar_sesion(client, "40000001", "incorrecta")
    assert "DNI o contraseña incorrectos" in respuesta.get_data(as_text=True)
    assert client.get("/cliente/").status_code == 302  # sigue sin sesión


def test_login_con_dni_inexistente(client):
    respuesta = iniciar_sesion(client, "99999999")
    assert "DNI o contraseña incorrectos" in respuesta.get_data(as_text=True)


def test_usuario_inactivo_no_puede_ingresar(client, crear_usuario):
    usuario = crear_usuario()
    usuario.activo = False
    db.session.commit()
    respuesta = iniciar_sesion(client, "40000001")
    assert "desactivada" in respuesta.get_data(as_text=True)
    assert client.get("/cliente/").status_code == 302


def test_desactivar_usuario_corta_su_sesion(client, crear_usuario):
    usuario = crear_usuario()
    iniciar_sesion(client, "40000001")
    assert client.get("/cliente/").status_code == 200
    usuario.activo = False
    db.session.commit()
    assert client.get("/cliente/").status_code == 302


def test_login_ignora_next_externo(client, crear_usuario):
    crear_usuario()
    for destino in ("https://sitio-malicioso.test/", "//sitio-malicioso.test/"):
        respuesta = iniciar_sesion(client, "40000001", query_string={"next": destino})
        assert respuesta.headers["Location"] == "/cliente/"
        client.post("/logout")


def test_login_respeta_next_interno(client, crear_usuario):
    crear_usuario()
    respuesta = iniciar_sesion(client, "40000001", query_string={"next": "/cambiar-password"})
    assert respuesta.headers["Location"] == "/cambiar-password"


def test_logout_solo_por_post(client, crear_usuario):
    crear_usuario()
    iniciar_sesion(client, "40000001")
    assert client.get("/logout").status_code == 405
    assert client.post("/logout").status_code == 302
    assert client.get("/cliente/").status_code == 302


# ---------- Permisos por rol ----------

def test_anonimo_es_redirigido_al_login(client):
    for ruta in ("/admin/", "/recepcion/", "/profesional/", "/cliente/"):
        respuesta = client.get(ruta)
        assert respuesta.status_code == 302
        assert respuesta.headers["Location"].startswith("/login")


@pytest.mark.parametrize("rol", ["admin", "recepcion", "profesional", "cliente"])
def test_cada_rol_solo_accede_a_su_panel(client, crear_usuario, rol):
    crear_usuario(dni="30000001", rol=rol)
    iniciar_sesion(client, "30000001")
    for otro_rol in ("admin", "recepcion", "profesional", "cliente"):
        esperado = 200 if otro_rol == rol else 403
        assert client.get(f"/{otro_rol}/").status_code == esperado


# ---------- Contraseña temporal ----------

def test_password_temporal_obliga_a_cambiarla(client, app):
    usuario, temporal = usuarios_service.crear_usuario(
        dni="40000009", nombre="Nuevo", apellido="Paciente",
        email="nuevo@correo.test", telefono=None, rol="cliente",
    )
    assert temporal and usuario.debe_cambiar_password

    respuesta = iniciar_sesion(client, "40000009", temporal)
    assert respuesta.headers["Location"] == "/cambiar-password"
    # Mientras no la cambie, cualquier otra página lo devuelve al cambio de contraseña.
    assert client.get("/cliente/").headers["Location"] == "/cambiar-password"

    respuesta = client.post("/cambiar-password", data={
        "actual": temporal, "nueva": "ClaveNueva1", "confirmar": "ClaveNueva1",
    })
    assert respuesta.headers["Location"] == "/cliente/"
    assert client.get("/cliente/").status_code == 200
    assert db.session.get(Usuario, "40000009").debe_cambiar_password is False


def test_cambiar_password_exige_la_actual(client, crear_usuario):
    crear_usuario()
    iniciar_sesion(client, "40000001")
    respuesta = client.post("/cambiar-password", data={
        "actual": "equivocada", "nueva": "ClaveNueva1", "confirmar": "ClaveNueva1",
    })
    assert "La contraseña actual no es correcta" in respuesta.get_data(as_text=True)
    assert db.session.get(Usuario, "40000001").check_password(PASSWORD)


# ---------- CSRF ----------

def test_formularios_rechazan_post_sin_token_csrf():
    class ConfigConCSRF(TestConfig):
        WTF_CSRF_ENABLED = True

    app = create_app(ConfigConCSRF)
    with app.app_context():
        db.create_all()
        usuarios_service.crear_usuario(
            dni="40000001", nombre="A", apellido="B", email="a@correo.test",
            telefono=None, rol="cliente", password=PASSWORD,
        )
        client = app.test_client()
        assert iniciar_sesion(client, "40000001").status_code == 400
        assert client.post("/registro", data=DATOS_REGISTRO).status_code == 400
        db.drop_all()
