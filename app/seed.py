"""Datos ficticios para la demostración. Ningún dato corresponde a personas reales.

Los emails usan el dominio reservado .test, que no existe en internet.
"""
from datetime import time

from app.extensions import db
from app.models import HorarioProfesional, Servicio, Usuario
from app.services import usuarios_service
from app.services.errores import ErrorNegocio

PASSWORD_DEMO = "Sonrisa2026"

USUARIOS = [
    # dni, nombre, apellido, email, telefono, rol
    ("10000001", "Ana", "Ferreyra", "admin@sonrisadental.test", "11 5555-0001", "admin"),
    ("20000001", "Lucía", "Benítez", "recepcion@sonrisadental.test", "11 5555-0002", "recepcion"),
    ("40000001", "Martín", "Gómez", "martin.gomez@correo.test", "11 5555-1001", "cliente"),
    ("40000002", "Sofía", "Rinaldi", "sofia.rinaldi@correo.test", "11 5555-1002", "cliente"),
    ("40000003", "Tomás", "Acosta", "tomas.acosta@correo.test", "11 5555-1003", "cliente"),
]

PROFESIONALES = [
    {
        "dni": "30000001", "nombre": "Valeria", "apellido": "Medina",
        "email": "valeria.medina@sonrisadental.test", "telefono": "11 5555-0101",
        "especialidad": "Odontología general", "matricula_ficticia": "MF-1001",
        "descripcion": "Consultas, controles, limpiezas y arreglos. Atención para toda la familia.",
    },
    {
        "dni": "30000002", "nombre": "Diego", "apellido": "Paredes",
        "email": "diego.paredes@sonrisadental.test", "telefono": "11 5555-0102",
        "especialidad": "Ortodoncia", "matricula_ficticia": "MF-1002",
        "descripcion": "Brackets, alineadores y controles de ortodoncia para adolescentes y adultos.",
    },
    {
        "dni": "30000003", "nombre": "Carla", "apellido": "Ibarra",
        "email": "carla.ibarra@sonrisadental.test", "telefono": "11 5555-0103",
        "especialidad": "Endodoncia", "matricula_ficticia": "MF-1003",
        "descripcion": "Tratamientos de conducto y urgencias por dolor dental.",
    },
]

# dni del profesional -> lista de (dia_semana, inicio, fin). 0 = lunes.
HORARIOS = {
    "30000001": [(d, time(9), time(13)) for d in range(5)] + [(0, time(15), time(19)), (2, time(15), time(19))],
    "30000002": [(1, time(14), time(19)), (3, time(14), time(19)), (5, time(9), time(13))],
    "30000003": [(0, time(9), time(14)), (2, time(9), time(14)), (4, time(9), time(14))],
}

SERVICIOS = [
    ("Consulta y diagnóstico", "Revisión completa de la boca y plan de tratamiento.", 30),
    ("Limpieza dental", "Remoción de sarro y placa bacteriana con pulido final.", 30),
    ("Arreglo de caries", "Restauración de la pieza dental con resina del color del diente.", 60),
    ("Blanqueamiento", "Aclarado del color de los dientes en consultorio.", 60),
    ("Tratamiento de conducto", "Endodoncia para salvar una pieza dañada o infectada.", 90),
    ("Control de ortodoncia", "Ajuste y seguimiento de brackets o alineadores.", 30),
    ("Extracción simple", "Extracción de una pieza dental sin cirugía.", 30),
]


def cargar_datos_de_ejemplo() -> str:
    if db.session.query(Usuario.dni).first() is not None:
        raise ErrorNegocio(
            "La base ya tiene usuarios. Para recargar: flask --app run init-db --reset y luego seed."
        )

    for dni, nombre, apellido, email, telefono, rol in USUARIOS:
        usuarios_service.crear_usuario(
            dni=dni, nombre=nombre, apellido=apellido, email=email,
            telefono=telefono, rol=rol, password=PASSWORD_DEMO,
        )

    for datos in PROFESIONALES:
        usuarios_service.crear_profesional(password=PASSWORD_DEMO, **datos)

    for dni, franjas in HORARIOS.items():
        for dia, inicio, fin in franjas:
            db.session.add(HorarioProfesional(
                profesional_dni=dni, dia_semana=dia, hora_inicio=inicio, hora_fin=fin,
            ))

    for nombre, descripcion, duracion in SERVICIOS:
        db.session.add(Servicio(nombre=nombre, descripcion=descripcion, duracion_minutos=duracion))

    db.session.commit()
    return (
        f"Datos cargados: {len(USUARIOS) + len(PROFESIONALES)} usuarios, "
        f"{len(PROFESIONALES)} profesionales, {len(SERVICIOS)} servicios. "
        f"Contraseña de todas las cuentas: {PASSWORD_DEMO}"
    )
