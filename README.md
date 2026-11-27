# Clínica Sonrisa Dental

Sistema web de gestión para una clínica odontológica ficticia. Trabajo práctico escolar.

- **Web pública:** servicios, profesionales, contacto, registro e inicio de sesión.
- **Sistema privado:** gestión de turnos, usuarios y servicios para cuatro roles: administrador, recepción, profesional y cliente.

> Estado: **Fase 6 completa** (seguridad reforzada, pruebas de ataque, revisión de accesibilidad y responsive). Todas las pantallas por rol funcionan con datos reales. Siguiente: Fase 7, README de portafolio (español e inglés), capturas, GIF de demostración y publicación en GitHub.

## Stack

Python 3 · Flask · Flask-SQLAlchemy · Flask-Login · Flask-WTF (CSRF) · PyMySQL · MySQL/MariaDB · HTML, CSS y JavaScript vanilla con plantillas Jinja2.

## Documentación

- [Sistema visual](docs/diseno.md) (resumen) · [DESIGN.md](DESIGN.md) (detalle) · [PRODUCT.md](PRODUCT.md) (producto)
- [Planificación (Fase 1)](docs/fase1.md)
- [Diagrama entidad-relación](docs/er.md)
- [Matriz de permisos](docs/permisos.md)
- [Seguridad: ataques considerados y pruebas](docs/seguridad.md)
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
#    Editar .env y poner una SECRET_KEY propia (sin ella, la app solo arranca en modo --debug):
python -c "import secrets; print(secrets.token_hex(32))"

# 5. Crear las tablas y cargar datos ficticios
flask --app run init-db
flask --app run seed

# 6. Ejecutar
flask --app run run --debug
#    Abrir http://127.0.0.1:5000
#    (si el puerto 5000 está ocupado: flask --app run run --debug --port 5001)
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
| `python -m pytest` | Ejecuta las 152 pruebas automáticas (usan SQLite en memoria, no tocan MySQL). |

### Prueba de reservas simultáneas contra MySQL

SQLite no soporta bloqueos de fila, así que la prueba de concurrencia necesita MySQL real y una base **de prueba** (se borra y se recrea en cada ejecución):

```powershell
C:\xampp\mysql\bin\mysql.exe -u root -e "CREATE DATABASE IF NOT EXISTS sonrisa_dental_test CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;"
$env:MYSQL_TEST_URL = "mysql+pymysql://root:@localhost:3306/sonrisa_dental_test?charset=utf8mb4"
python -m pytest tests/test_concurrencia_mysql.py -v
```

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

## Qué puede hacer cada rol

| Rol | Pantallas |
|---|---|
| **Administración** | Tablero con cifras de la clínica y estadísticas del mes, agenda del día, usuarios (alta de cualquier rol, edición, desactivación, restablecer contraseña), servicios, horarios, calendario y turnos de todos. |
| **Atención al cliente** | Buscador de pacientes por nombre o DNI, agenda del día de toda la clínica, turnos por confirmar, registro de pacientes con contraseña temporal, edición de sus datos de contacto, calendario. |
| **Profesional** | Próximo paciente, agenda del día con «Confirmar» y «Marcar atendido», su calendario, su perfil y horarios. Al dar un turno ve el nombre del paciente con solo escribir su DNI exacto. |
| **Paciente** | Próximo turno, reservar, reprogramar o cancelar, historial, calendario propio y sus datos de contacto. |

Ver la matriz completa en [docs/permisos.md](docs/permisos.md).

## Sistema de turnos

- Turnos en bloques de 30 minutos dentro de las franjas semanales de cada profesional. Los servicios duran 30, 60 o 90 minutos.
- El formulario de reserva solo ofrece horarios realmente libres (`GET /api/disponibilidad`), y el servidor vuelve a validar todo al guardar.
- Sin superposiciones por profesional ni por paciente, incluso con reservas simultáneas (transacción + `SELECT … FOR UPDATE`).
- Estados: pendiente → confirmado → atendido, o cancelado. Cancelar libera el horario; reprogramar conserva el mismo turno y lo vuelve a pendiente.
- El `seed` carga 8 turnos de ejemplo con fechas relativas al día en que se ejecuta.

## Seguridad implementada

- Contraseñas guardadas con hash (scrypt, de Werkzeug), nunca en texto plano.
- Token CSRF en todos los formularios que modifican datos (Flask-WTF). El cierre de sesión también es por POST.
- Permisos validados en el servidor: un rol que entra a una página ajena recibe **403**, aunque escriba la URL a mano.
- Las cuentas desactivadas no pueden iniciar sesión, y si estaban con la sesión abierta, se les corta.
- Las contraseñas temporales obligan a elegir una nueva antes de usar el sistema.
- Después del login solo se redirige a direcciones internas, nunca a sitios externos.
- Consultas siempre parametrizadas (SQLAlchemy): la inyección SQL no tiene efecto.
- Política de contenido (CSP) estricta: solo se ejecutan scripts propios; nada inline.
- Límite de intentos de login (5 por DNI e IP, 20 por IP, durante 15 minutos).
- Contraseñas con letras y números, que no sean comunes ni contengan el DNI.
- Cabeceras contra clickjacking y filtrado de URLs; cookies `HttpOnly` (y `Secure` con HTTPS).
- La app no arranca fuera del modo desarrollo sin una `SECRET_KEY` propia.
- Detalle de cada ataque, su defensa y la prueba que lo verifica: [docs/seguridad.md](docs/seguridad.md).
