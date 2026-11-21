# Clínica Sonrisa Dental

Sistema web de gestión para una clínica odontológica ficticia. Trabajo práctico escolar.

- **Web pública:** servicios, profesionales, contacto, registro e inicio de sesión.
- **Sistema privado:** gestión de turnos, usuarios y servicios para cuatro roles: administrador, recepción, profesional y cliente.

> Estado: **Fase 1 (planificación) completa.** La aplicación todavía no se puede ejecutar; el código se agrega desde la Fase 2.

## Stack

Python 3 · Flask · Flask-SQLAlchemy · Flask-Login · Flask-WTF (CSRF) · PyMySQL · MySQL/MariaDB · HTML, CSS y JavaScript vanilla con plantillas Jinja2.

## Documentación

- [Planificación (Fase 1)](docs/fase1.md)
- [Diagrama entidad-relación](docs/er.md)
- [Matriz de permisos](docs/permisos.md)
- [Esquema SQL](docs/schema.sql)

## Instalación y ejecución

Requisitos: Python 3.11 o superior, XAMPP (MySQL/MariaDB) y Git.

```powershell
# 1. Iniciar MySQL desde el panel de control de XAMPP

# 2. Crear la base de datos
C:\xampp\mysql\bin\mysql.exe -u root -e "CREATE DATABASE sonrisa_dental CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;"

# 3. Crear el entorno virtual e instalar dependencias
cd odontologia
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt

# 4. Configurar variables de entorno
copy .env.example .env
#    Editar .env y poner una SECRET_KEY propia

# 5. Crear las tablas y cargar datos ficticios   (disponible desde la Fase 2)
flask --app run init-db
flask --app run seed

# 6. Ejecutar
flask --app run run --debug
#    Abrir http://127.0.0.1:5000
```

Alternativa al paso 5 para crear solo las tablas:

```powershell
Get-Content docs\schema.sql | C:\xampp\mysql\bin\mysql.exe -u root sonrisa_dental
```

## Usuarios de prueba

Se documentarán al implementar `flask seed` (Fase 2). Todos los datos son ficticios.
