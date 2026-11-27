"""Fase 6: pruebas de ataque. Cada test intenta algo que haría un atacante y verifica que falle."""
import re
from datetime import time

import pytest
from sqlalchemy import inspect

from app import create_app
from app.extensions import db
from app.models import Servicio, Turno, Usuario
from app.services import usuarios_service
from app.services.errores import ErrorNegocio
from app.utils.navegacion import es_destino_seguro
from app.utils.seguridad import LimitadorIntentos
from config import TestConfig
from tests.conftest import PASSWORD, iniciar_sesion
from tests.test_turnos import esc, manana, reservar  # noqa: F401  (fixture y helpers compartidos)

INYECCIONES_SQL = [
    "' OR '1'='1",
    "' OR 1=1 --",
    "1; DROP TABLE usuarios; --",
    "40000001' --",
    "\" OR \"\"=\"",
]


def sesion_activa(client):
    with client.session_transaction() as sesion:
        return "_user_id" in sesion


# ---------- Inyección SQL ----------

@pytest.mark.parametrize("ataque", INYECCIONES_SQL)
def test_inyeccion_sql_en_el_login_no_entra(client, esc, ataque):
    # En el DNI (el formulario lo rechaza) y en la contraseña de un DNI real (no coincide).
    for datos in ({"dni": ataque, "password": ataque}, {"dni": "40000001", "password": ataque}):
        respuesta = client.post("/login", data=datos)
        assert respuesta.status_code == 200
        assert not sesion_activa(client)
    with pytest.raises(ErrorNegocio):
        usuarios_service.autenticar(ataque, ataque)


@pytest.mark.parametrize("ataque", INYECCIONES_SQL)
def test_inyeccion_sql_en_los_buscadores_se_trata_como_texto(client, esc, ataque):
    iniciar_sesion(client, "10000001")
    lista = client.get("/usuarios/", query_string={"q": ataque})
    assert lista.status_code == 200
    # Si la consulta se armara pegando texto, "' OR '1'='1" devolvería todas las cuentas.
    # (Se mira el email porque el texto buscado se repite en el campo de búsqueda.)
    assert "40000001@correo.test" not in lista.get_data(as_text=True)
    assert client.get("/turnos/", query_string={"paciente": ataque}).status_code == 200
    assert client.get("/api/paciente", query_string={"dni": ataque}).status_code == 404
    # Las tablas siguen ahí y con sus datos.
    assert "usuarios" in inspect(db.engine).get_table_names()
    assert Usuario.query.count() == 6


def test_busqueda_normal_sigue_funcionando(client, esc):
    iniciar_sesion(client, "10000001")
    assert "40000001@correo.test" in client.get("/usuarios/", query_string={"q": "40000001"}).get_data(as_text=True)


# ---------- Inyección de código en la página (XSS) ----------

def test_nombres_con_html_se_rechazan_al_registrarse(client):
    respuesta = client.post("/registro", data={
        "dni": "40000009", "nombre": "<script>alert(1)</script>", "apellido": "Pérez",
        "email": "x@correo.test", "password": PASSWORD, "confirmar": PASSWORD,
    })
    assert "Usá solo letras y espacios" in respuesta.get_data(as_text=True)
    assert db.session.get(Usuario, "40000009") is None


def test_html_guardado_en_la_base_se_muestra_escapado(client, esc):
    # Aunque un texto con HTML llegue a la base, Jinja lo muestra como texto y no lo ejecuta.
    ataque = '<script>alert("xss")</script><img src=x onerror=alert(1)>'
    db.session.add(Servicio(nombre="Blanqueamiento", descripcion=ataque, duracion_minutos=30))
    esc.prof.profesional.descripcion = ataque
    db.session.commit()
    html = client.get("/").get_data(as_text=True)
    assert ataque not in html
    assert "&lt;script&gt;alert(&#34;xss&#34;)&lt;/script&gt;" in html


def test_ninguna_pagina_tiene_scripts_ni_eventos_inline(client, esc):
    # La CSP bloquea el código inline; si una plantilla lo usara, esa parte dejaría de andar.
    reservar(esc)
    paginas = ["/", "/login", "/registro"]
    paginas_por_rol = {
        "10000001": ["/admin/", "/usuarios/", "/turnos/", "/turnos/calendario", "/admin/servicios"],
        "20000001": ["/recepcion/", "/turnos/nuevo"],
        "30000001": ["/profesional/", "/mi-cuenta"],
        "40000001": ["/cliente/", "/turnos/"],
    }
    htmls = [client.get(p).get_data(as_text=True) for p in paginas]
    for dni, rutas in paginas_por_rol.items():
        iniciar_sesion(client, dni)
        htmls += [client.get(r).get_data(as_text=True) for r in rutas]
        client.post("/logout")
    for html in htmls:
        assert not re.search(r"<script(?![^>]*\bsrc=)[^>]*>", html)
        assert not re.search(r"\son[a-z]+\s*=", html)
        assert 'style="' not in html


# ---------- CSRF: formularios enviados desde otro sitio ----------

class ConfigConCSRF(TestConfig):
    WTF_CSRF_ENABLED = True


@pytest.fixture
def client_csrf():
    app = create_app(ConfigConCSRF)
    with app.app_context():
        db.create_all()
        usuarios_service.crear_usuario(dni="40000001", nombre="Ana", apellido="Paz", email="a@correo.test",
                                       telefono=None, rol="cliente", password=PASSWORD)
        yield app.test_client()
        db.session.remove()
        db.drop_all()


def token(html):
    return re.search(r'name="csrf_token"[^>]*value="([^"]+)"', html).group(1)


def test_post_sin_token_csrf_se_rechaza(client_csrf):
    respuesta = client_csrf.post("/login", data={"dni": "40000001", "password": PASSWORD})
    assert respuesta.status_code == 400
    assert not sesion_activa(client_csrf)


def test_post_con_token_csrf_funciona_y_logout_lo_exige(client_csrf):
    html = client_csrf.get("/login").get_data(as_text=True)
    client_csrf.post("/login", data={"dni": "40000001", "password": PASSWORD, "csrf_token": token(html)})
    assert sesion_activa(client_csrf)
    # Un sitio ajeno no puede cerrar la sesión ni cambiar datos sin el token.
    assert client_csrf.post("/logout").status_code == 400
    assert client_csrf.post("/mi-cuenta", data={"email": "robado@correo.test"}).status_code == 400
    assert sesion_activa(client_csrf)


# ---------- Turnos ajenos cambiando el ID en la URL (IDOR) ----------

@pytest.mark.parametrize("dni_atacante", ["40000002", "30000002"])
def test_no_se_puede_tocar_un_turno_ajeno_cambiando_el_id(client, esc, dni_atacante):
    turno = reservar(esc, hora=time(9))  # de 40000001 con 30000001
    iniciar_sesion(client, dni_atacante)
    assert client.get(f"/turnos/{turno.id}/reprogramar").status_code == 403
    for accion in ("cancelar", "confirmar", "atender"):
        assert client.post(f"/turnos/{turno.id}/{accion}").status_code == 403
    assert db.session.get(Turno, turno.id).estado == "pendiente"


def test_paciente_no_reserva_a_nombre_de_otro(client, esc):
    iniciar_sesion(client, "40000001")
    client.post("/turnos/nuevo", data={
        "paciente_dni": "40000002", "profesional_dni": "30000001", "servicio_id": esc.corto.id,
        "fecha": manana().isoformat(), "hora_inicio": "10:00",
    })
    assert Turno.query.filter_by(cliente_dni="40000002").count() == 0


@pytest.mark.parametrize("dni, rutas_prohibidas", [
    ("40000001", ["/admin/", "/recepcion/", "/profesional/", "/usuarios/", "/admin/servicios", "/admin/horarios"]),
    ("30000001", ["/admin/", "/recepcion/", "/cliente/", "/usuarios/", "/admin/servicios"]),
    ("20000001", ["/admin/", "/profesional/", "/cliente/", "/admin/servicios", "/admin/horarios"]),
])
def test_cada_rol_no_entra_a_lo_ajeno(client, esc, dni, rutas_prohibidas):
    iniciar_sesion(client, dni)
    for ruta in rutas_prohibidas:
        assert client.get(ruta).status_code == 403, ruta


def test_sin_sesion_todo_lo_privado_manda_al_login(client, esc):
    for ruta in ("/admin/", "/recepcion/", "/profesional/", "/cliente/", "/usuarios/", "/turnos/",
                 "/turnos/nuevo", "/turnos/calendario", "/mi-cuenta", "/api/paciente?dni=40000001"):
        respuesta = client.get(ruta)
        assert respuesta.status_code == 302 and "/login" in respuesta.headers["Location"], ruta


# ---------- Fuerza bruta en el login ----------

def test_cinco_fallos_bloquean_aunque_despues_acierte(client, crear_usuario):
    crear_usuario("40000001")
    for _ in range(5):
        iniciar_sesion(client, "40000001", password="incorrecta1")
    respuesta = iniciar_sesion(client, "40000001")
    assert respuesta.status_code == 429
    assert "Demasiados intentos" in respuesta.get_data(as_text=True)
    assert not sesion_activa(client)


def test_el_bloqueo_no_afecta_a_otra_cuenta_ni_a_otra_ip(client, crear_usuario):
    crear_usuario("40000001")
    crear_usuario("40000002")
    for _ in range(5):
        iniciar_sesion(client, "40000001", password="incorrecta1")
    assert iniciar_sesion(client, "40000002").status_code == 302  # otra cuenta, misma IP
    client.post("/logout")
    otra_ip = iniciar_sesion(client, "40000001", environ_base={"REMOTE_ADDR": "10.0.0.2"})
    assert otra_ip.status_code == 302  # el paciente real, desde su casa, puede entrar


def test_limitador_vence_y_limita_por_ip(monkeypatch):
    reloj = [1000.0]
    monkeypatch.setattr("app.utils.seguridad.time.monotonic", lambda: reloj[0])
    limitador = LimitadorIntentos(max_por_dni=2, max_por_ip=3, ventana_segundos=60)
    limitador.registrar_fallo("1.1.1.1", "40000001")
    limitador.registrar_fallo("1.1.1.1", "40000001")
    assert limitador.segundos_de_bloqueo("1.1.1.1", "40000001") == 61
    limitador.registrar_fallo("1.1.1.1", "40000002")
    assert limitador.segundos_de_bloqueo("1.1.1.1", "40000003") > 0  # la IP probó demasiados DNI
    reloj[0] += 61
    assert limitador.segundos_de_bloqueo("1.1.1.1", "40000001") == 0


def test_login_correcto_reinicia_los_fallos(client, crear_usuario):
    crear_usuario("40000001")
    for _ in range(4):
        iniciar_sesion(client, "40000001", password="incorrecta1")
    assert iniciar_sesion(client, "40000001").status_code == 302
    client.post("/logout")
    for _ in range(4):
        iniciar_sesion(client, "40000001", password="incorrecta1")
    assert iniciar_sesion(client, "40000001").status_code == 302


# ---------- Contraseñas ----------

@pytest.mark.parametrize("password, motivo", [
    ("corta1", "al menos 8"),
    ("solotexto", "letras y números"),
    ("12345678", "letras y números"),
    ("Password1", "demasiado común"),
    ("ab40000009", "tu DNI"),
])
def test_registro_rechaza_contrasenas_debiles(client, password, motivo):
    respuesta = client.post("/registro", data={
        "dni": "40000009", "nombre": "Ana", "apellido": "Paz", "email": "ana@correo.test",
        "password": password, "confirmar": password,
    })
    assert motivo in respuesta.get_data(as_text=True)
    assert db.session.get(Usuario, "40000009") is None


def test_el_servicio_tambien_rechaza_contrasenas_debiles(app):
    # Aunque alguien saltee el formulario, la regla vive en el servicio.
    with pytest.raises(ErrorNegocio, match="letras y números"):
        usuarios_service.registrar_cliente(dni="40000009", nombre="Ana", apellido="Paz",
                                           email="ana@correo.test", telefono=None, password="12345678")


def test_las_contrasenas_se_guardan_con_hash(app, crear_usuario):
    usuario = crear_usuario("40000001")
    assert PASSWORD not in usuario.password_hash
    assert usuario.password_hash.startswith("pbkdf2:")  # en la app real: scrypt


def test_el_dni_inexistente_tambien_calcula_un_hash(app, monkeypatch):
    # Sin esto, la respuesta para un DNI sin cuenta sería más rápida y delataría qué DNI existen.
    llamadas = []
    import werkzeug.security
    original = werkzeug.security.check_password_hash
    monkeypatch.setattr(werkzeug.security, "check_password_hash",
                        lambda *a: llamadas.append(1) or original(*a))
    with pytest.raises(ErrorNegocio, match="DNI o contraseña incorrectos"):
        usuarios_service.autenticar("49999999", "Cualquiera1")
    assert llamadas


# ---------- Redirecciones, cabeceras y configuración ----------

@pytest.mark.parametrize("destino", ["https://otro.com", "//otro.com", "/\\otro.com", "/\\/otro.com",
                                     "javascript:alert(1)", "/ok\r\nSet-Cookie: x=1"])
def test_next_no_redirige_a_otro_sitio(destino):
    assert not es_destino_seguro(destino)


def test_next_interno_sigue_funcionando():
    assert es_destino_seguro("/turnos/nuevo?profesional=30000001")


def test_cabeceras_de_seguridad_en_todas_las_respuestas(client):
    for ruta in ("/", "/login", "/no-existe"):
        cabeceras = client.get(ruta).headers
        assert "script-src 'self'" in cabeceras["Content-Security-Policy"]
        assert "frame-ancestors 'none'" in cabeceras["Content-Security-Policy"]
        assert cabeceras["X-Frame-Options"] == "DENY"
        assert cabeceras["X-Content-Type-Options"] == "nosniff"
        assert cabeceras["Referrer-Policy"] == "same-origin"
        assert "Strict-Transport-Security" not in cabeceras  # sin HTTPS no se envía


def test_con_https_las_cookies_son_seguras_y_se_envia_hsts():
    class ConfigHTTPS(TestConfig):
        USAR_HTTPS = True
        SESSION_COOKIE_SECURE = True

    app = create_app(ConfigHTTPS)
    respuesta = app.test_client().get("/login", base_url="https://localhost")
    assert "max-age=" in respuesta.headers["Strict-Transport-Security"]


@pytest.mark.parametrize("clave", ["dev-clave-insegura", "cambiar-esta-clave", "corta"])
def test_sin_secret_key_real_no_arranca_fuera_de_desarrollo(clave):
    class ConfigInsegura(TestConfig):
        TESTING = False
        DEBUG = False
        SECRET_KEY = clave

    with pytest.raises(RuntimeError, match="SECRET_KEY insegura"):
        create_app(ConfigInsegura)


def test_en_modo_desarrollo_la_clave_de_ejemplo_solo_avisa():
    class ConfigDesarrollo(TestConfig):
        TESTING = False
        DEBUG = True
        SECRET_KEY = "dev-clave-insegura"

    assert create_app(ConfigDesarrollo) is not None


def test_peticiones_enormes_se_rechazan(client):
    respuesta = client.post("/login", data={"dni": "1" * (2 * 1024 * 1024), "password": "x"})
    assert respuesta.status_code == 413


def test_los_errores_no_muestran_detalles_internos(client):
    html = client.get("/turnos/no-existe/reprogramar").get_data(as_text=True)
    assert "Traceback" not in html and "sqlalchemy" not in html.lower()


def test_login_tiene_boton_para_ver_la_contrasena(client):
    html = client.get("/login").get_data(as_text=True)
    # Arranca oculto (sin JS no aparece un botón que no anda) y apunta al campo de contraseña.
    assert re.search(r'<button type="button" class="ver-clave" data-ver-clave="password" aria-controls="password" aria-pressed="false" hidden>', html)
    assert "Mostrar contraseña" in html
    assert "js/clave.js" in html
    assert 'type="password"' in html  # el servidor siempre la manda oculta


@pytest.mark.parametrize("ruta, campos", [
    ("/registro", ["password", "confirmar"]),
    ("/cambiar-password", ["actual", "nueva", "confirmar"]),
])
def test_registro_y_cambio_de_contrasena_tambien_tienen_el_ojito(client, crear_usuario, ruta, campos):
    if ruta == "/cambiar-password":
        crear_usuario("40000001")
        iniciar_sesion(client, "40000001")
    html = client.get(ruta).get_data(as_text=True)
    for campo in campos:
        assert f'data-ver-clave="{campo}"' in html
    assert "js/clave.js" in html
