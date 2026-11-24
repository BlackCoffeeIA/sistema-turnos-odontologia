from app.extensions import db
from app.models import HorarioProfesional, Profesional, Servicio, Turno, Usuario
from app.seed import PASSWORD_DEMO


def test_seed_carga_datos_de_ejemplo(app):
    resultado = app.test_cli_runner().invoke(args=["seed"])
    assert resultado.exit_code == 0, resultado.output

    assert Usuario.query.count() == 8
    assert Profesional.query.count() == 3
    assert Servicio.query.count() == 7
    assert HorarioProfesional.query.count() > 0
    assert Turno.query.count() == 8
    assert {t.estado for t in Turno.query} == {"pendiente", "confirmado", "atendido", "cancelado"}
    assert {u.rol for u in Usuario.query} == {"admin", "recepcion", "profesional", "cliente"}
    assert db.session.get(Usuario, "10000001").check_password(PASSWORD_DEMO)


def test_seed_no_duplica_datos(app):
    runner = app.test_cli_runner()
    runner.invoke(args=["seed"])
    resultado = runner.invoke(args=["seed"])
    assert resultado.exit_code != 0
    assert "ya tiene usuarios" in resultado.output
    assert Usuario.query.count() == 8


def test_crear_admin(app):
    resultado = app.test_cli_runner().invoke(args=[
        "crear-admin", "--dni", "11222333", "--nombre", "Rosa", "--apellido", "Luna",
        "--email", "rosa@sonrisadental.test", "--password", "AdminClave1",
    ])
    assert resultado.exit_code == 0, resultado.output
    admin = db.session.get(Usuario, "11222333")
    assert admin.rol == "admin" and admin.check_password("AdminClave1")


def test_crear_admin_valida_dni(app):
    resultado = app.test_cli_runner().invoke(args=[
        "crear-admin", "--dni", "12", "--nombre", "X", "--apellido", "Y",
        "--email", "x@sonrisadental.test", "--password", "AdminClave1",
    ])
    assert resultado.exit_code != 0
    assert "7 u 8 dígitos" in resultado.output
