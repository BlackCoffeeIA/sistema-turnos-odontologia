import pytest

from app import create_app
from app.extensions import db
from app.services import usuarios_service
from config import TestConfig

PASSWORD = "ClaveSegura1"


@pytest.fixture
def app():
    app = create_app(TestConfig)
    with app.app_context():
        db.create_all()
        yield app
        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def crear_usuario(app):
    """Crea un usuario de prueba con el rol indicado."""

    def _crear(dni="40000001", rol="cliente", password=PASSWORD, **extra):
        datos = dict(
            dni=dni, nombre="Prueba", apellido="Usuario",
            email=f"{dni}@correo.test", telefono=None, password=password,
        )
        datos.update(extra)
        if rol == "profesional":
            usuario, _ = usuarios_service.crear_profesional(
                especialidad="Odontología general", matricula_ficticia=f"MF-{dni}", **datos
            )
        else:
            usuario, _ = usuarios_service.crear_usuario(rol=rol, **datos)
        return usuario

    return _crear


def iniciar_sesion(client, dni, password=PASSWORD, **kwargs):
    return client.post("/login", data={"dni": dni, "password": password}, **kwargs)
