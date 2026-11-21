"""Comandos de consola: flask --app run <comando>."""
import click

from app.extensions import db
from app.seed import cargar_datos_de_ejemplo
from app.services import usuarios_service
from app.services.errores import ErrorNegocio


def registrar_comandos(app):
    @app.cli.command("init-db")
    @click.option("--reset", is_flag=True, help="Borra todas las tablas antes de crearlas.")
    def init_db(reset):
        """Crea las tablas de la base de datos."""
        if reset:
            click.confirm("Se borrarán TODOS los datos. ¿Continuar?", abort=True)
            db.drop_all()
        db.create_all()
        click.echo("Tablas creadas.")

    @app.cli.command("seed")
    def seed():
        """Carga usuarios, profesionales, servicios y horarios ficticios."""
        try:
            resumen = cargar_datos_de_ejemplo()
        except ErrorNegocio as error:
            raise click.ClickException(str(error))
        click.echo(resumen)

    @app.cli.command("crear-admin")
    @click.option("--dni", prompt="DNI")
    @click.option("--nombre", prompt="Nombre")
    @click.option("--apellido", prompt="Apellido")
    @click.option("--email", prompt="Email")
    @click.password_option("--password", prompt="Contraseña", confirmation_prompt="Repetir contraseña")
    def crear_admin(dni, nombre, apellido, email, password):
        """Crea una cuenta de administrador."""
        try:
            usuario, _ = usuarios_service.crear_usuario(
                dni=dni, nombre=nombre, apellido=apellido, email=email,
                telefono=None, rol="admin", password=password,
            )
        except ErrorNegocio as error:
            raise click.ClickException(str(error))
        click.echo(f"Administrador {usuario.nombre_completo} (DNI {usuario.dni}) creado.")
