"""Reservas simultáneas contra MySQL real (SQLite ignora SELECT ... FOR UPDATE).

Se ejecuta solo si está definida la variable MYSQL_TEST_URL, apuntando a una base
de PRUEBA (se borra y se recrea). Ejemplo en PowerShell:

    $env:MYSQL_TEST_URL = "mysql+pymysql://root:@localhost:3306/sonrisa_dental_test?charset=utf8mb4"
    python -m pytest tests/test_concurrencia_mysql.py -v
"""
import os
import threading
import time as reloj
from datetime import time, timedelta

import pytest

from app import create_app
from app.extensions import db
from app.models import HorarioProfesional, Servicio, Turno, Usuario
from app.services import turnos_service, usuarios_service
from app.services.errores import ErrorNegocio
from app.utils.fechas import hoy
from config import TestConfig

URL = os.environ.get("MYSQL_TEST_URL")
pytestmark = pytest.mark.skipif(not URL, reason="Definí MYSQL_TEST_URL para probar contra MySQL")

HILOS = 8


class ConfigMySQL(TestConfig):
    SQLALCHEMY_DATABASE_URI = URL
    SQLALCHEMY_ENGINE_OPTIONS = {"pool_size": HILOS + 2, "max_overflow": 0}


@pytest.fixture
def app_mysql(monkeypatch):
    assert URL and "test" in URL, "Por seguridad, la base de pruebas debe tener 'test' en el nombre."
    app = create_app(ConfigMySQL)
    with app.app_context():
        db.drop_all()
        db.create_all()
        crear = usuarios_service.crear_usuario
        crear(dni="10000001", nombre="Admin", apellido="Prueba", email="admin@x.test",
              telefono=None, rol="admin", password="ClaveSegura1")
        for i in range(HILOS):
            crear(dni=f"4000000{i}", nombre="Paciente", apellido=f"N{i}", email=f"p{i}@x.test",
                  telefono=None, rol="cliente", password="ClaveSegura1")
        for dni in ("30000001", "30000002"):
            usuarios_service.crear_profesional(
                dni=dni, nombre="Prof", apellido=dni, email=f"{dni}@x.test", telefono=None,
                password="ClaveSegura1", especialidad="General", matricula_ficticia=f"MF-{dni}",
            )
            for dia in range(7):
                db.session.add(HorarioProfesional(profesional_dni=dni, dia_semana=dia,
                                                  hora_inicio=time(9), hora_fin=time(13)))
        db.session.add(Servicio(nombre="Consulta", duracion_minutos=30))
        db.session.commit()

    # Pausa entre validar e insertar: agranda la ventana de carrera. Sin bloqueo,
    # todos los hilos validarían "libre" a la vez y se guardarían turnos duplicados.
    validar_original = turnos_service._validar_horario

    def validar_lento(*args, **kwargs):
        resultado = validar_original(*args, **kwargs)
        reloj.sleep(0.3)
        return resultado

    monkeypatch.setattr(turnos_service, "_validar_horario", validar_lento)
    yield app
    with app.app_context():
        db.session.remove()
        db.drop_all()


def _en_paralelo(app, intentos):
    """Ejecuta cada intento en su propio hilo, con su propia conexión, todos a la vez."""
    barrera = threading.Barrier(len(intentos))
    resultados, errores = [], []

    def correr(intento):
        with app.app_context():
            # Igual que en una petición real: leer al usuario abre la transacción antes de reservar.
            actor = db.session.get(Usuario, "10000001")
            barrera.wait()
            try:
                intento(actor)
                resultados.append("reservado")
            except ErrorNegocio as error:
                resultados.append(str(error))
            except Exception as error:  # cualquier otra cosa (p. ej. deadlock) hace fallar el test
                errores.append(repr(error))
            finally:
                db.session.remove()

    hilos = [threading.Thread(target=correr, args=(i,)) for i in intentos]
    for h in hilos:
        h.start()
    for h in hilos:
        h.join(timeout=60)
    return resultados, errores


def test_mismo_horario_simultaneo_solo_se_reserva_una_vez(app_mysql):
    fecha = hoy() + timedelta(days=1)
    servicio_id = 1

    def intento(i):
        return lambda actor: turnos_service.reservar(
            actor, cliente_dni=f"4000000{i}", profesional_dni="30000001",
            servicio_id=servicio_id, fecha=fecha, hora_inicio=time(10),
        )

    resultados, errores = _en_paralelo(app_mysql, [intento(i) for i in range(HILOS)])
    assert errores == []
    assert resultados.count("reservado") == 1
    assert resultados.count("Ese horario ya fue reservado. Elegí otro.") == HILOS - 1
    with app_mysql.app_context():
        assert Turno.query.filter_by(profesional_dni="30000001", fecha=fecha).count() == 1


def test_mismo_paciente_con_dos_profesionales_a_la_vez(app_mysql):
    fecha = hoy() + timedelta(days=1)

    def intento(dni_profesional):
        return lambda actor: turnos_service.reservar(
            actor, cliente_dni="40000000", profesional_dni=dni_profesional,
            servicio_id=1, fecha=fecha, hora_inicio=time(10),
        )

    resultados, errores = _en_paralelo(app_mysql, [intento("30000001"), intento("30000002")])
    assert errores == []
    assert resultados.count("reservado") == 1
    with app_mysql.app_context():
        assert Turno.query.filter_by(cliente_dni="40000000").count() == 1


def test_horarios_distintos_se_reservan_en_paralelo(app_mysql):
    fecha = hoy() + timedelta(days=1)
    horas = [time(9), time(9, 30), time(10), time(10, 30)]

    def intento(i):
        return lambda actor: turnos_service.reservar(
            actor, cliente_dni=f"4000000{i}", profesional_dni="30000001",
            servicio_id=1, fecha=fecha, hora_inicio=horas[i],
        )

    resultados, errores = _en_paralelo(app_mysql, [intento(i) for i in range(len(horas))])
    assert errores == []
    assert resultados == ["reservado"] * len(horas)
