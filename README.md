# Clínica Sonrisa Dental

Sistema web de gestión para una clínica odontológica ficticia. Trabajo práctico escolar.

- **Web pública:** servicios, profesionales, contacto, registro e inicio de sesión.
- **Sistema privado:** gestión de turnos, usuarios y servicios para cuatro roles: administrador, recepción, profesional y cliente.

> Estado: **Fase 2 (backend base) completa.** Ya funcionan el login por DNI, el registro de pacientes, los permisos por rol y la carga de datos de ejemplo. Los turnos llegan en la Fase 3 y el diseño visual en la Fase 4.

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
#    Editar .env y poner una SECRET_KEY propia:
python -c "import secrets; print(secrets.token_hex(32))"

# 5. Crear las tablas y cargar datos ficticios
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

### Comandos útiles

| Comando | Qué hace |
|---|---|
| `flask --app run init-db` | Crea las tablas (no borra datos existentes). |
| `flask --app run init-db --reset` | Borra **todas** las tablas y las vuelve a crear (pide confirmación). |
| `flask --app run seed` | Carga los datos de ejemplo. Solo funciona con la base vacía. |
| `flask --app run crear-admin` | Crea un administrador nuevo (pregunta los datos). |
| `python -m pytest` | Ejecuta las pruebas automáticas (usan SQLite en memoria, no tocan MySQL). |

## Usuarios de prueba

Todos los datos son ficticios. Contraseña de todas las cuentas: **`Sonrisa2026`**

| Rol | DNI | Nombre |
|---|---|---|
| Administrador | 10000001 | Ana Ferreyra |
| Atención al cliente | 20000001 | Lucía Benítez |
| Profesional (Odontología general) | 30000001 | Valeria Medina |
| Profesional (Ortodoncia) | 30000002 | Diego Paredes |
| Profesional (Endodoncia) | 30000003 | Carla Ibarra |
| Paciente | 40000001 | Martín Gómez |
| Paciente | 40000002 | Sofía Rinaldi |
| Paciente | 40000003 | Tomás Acosta |

## Seguridad implementada

- Contraseñas guardadas con hash (scrypt, de Werkzeug), nunca en texto plano.
- Token CSRF en todos los formularios que modifican datos (Flask-WTF). El cierre de sesión también es por POST.
- Permisos validados en el servidor: un rol que entra a una página ajena recibe **403**, aunque escriba la URL a mano.
- Las cuentas desactivadas no pueden iniciar sesión, y si estaban con la sesión abierta, se les corta.
- Las contraseñas temporales obligan a elegir una nueva antes de usar el sistema.
- Después del login solo se redirige a direcciones internas, nunca a sitios externos.
