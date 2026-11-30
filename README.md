# Clínica Sonrisa Dental

**Español** · [English](README.en.md)

Sistema web para una clínica odontológica: una web pública donde los pacientes conocen la clínica y reservan turnos online, y un sistema privado con un panel distinto para cada rol (administración, recepción, profesionales y pacientes).

Aplicación web full stack con **Python y Flask en el backend**, **HTML5, CSS3 y JavaScript en el frontend** y **MySQL** como base de datos. Flask renderiza las páginas HTML en el servidor mediante Jinja2; la interfaz utiliza estilos y scripts propios.

![Demostración: un paciente elige profesional, inicia sesión y reserva un turno](docs/capturas/demo-reserva.gif)

> La clínica, las personas y los datos son ficticios. Es un trabajo práctico de la carrera de Python, desarrollado como proyecto de portafolio.

## Qué resuelve

- **Reservas sin superposiciones:** el formulario solo ofrece horarios realmente libres, y el servidor vuelve a validar todo al guardar. Aunque dos personas reserven el mismo horario a la vez, solo una lo consigue (transacción con bloqueo de filas en MySQL).
- **Cuatro roles con permisos reales:** cada rol ve solo lo suyo, y se valida en el servidor, no ocultando botones.
- **Ciclo completo del turno:** pendiente → confirmado → atendido, o cancelado. Se puede reprogramar y cancelar online.
- **Seguridad:** protección contra inyección SQL, XSS, CSRF, fuerza bruta y acceso a datos ajenos, con pruebas automáticas que intentan cada ataque ([detalle](docs/seguridad.md)).
- **Accesible y responsive:** contraste AA, navegación con teclado y diseño revisado de 360 a 1440 px.

## Capturas

| Web pública | Panel de administración |
|---|---|
| ![Inicio de la web pública](docs/capturas/web-publica.webp) | ![Panel de administración con indicadores y turnos del día](docs/capturas/panel-admin.webp) |
| **Recepción** | **Profesional** |
| ![Panel de recepción con buscador de pacientes](docs/capturas/panel-recepcion.webp) | ![Agenda semanal del profesional](docs/capturas/panel-profesional.webp) |
| **Paciente** | **Reserva de turno** |
| ![Panel del paciente con su próximo turno](docs/capturas/panel-paciente.webp) | ![Formulario de reserva con horarios disponibles](docs/capturas/reserva.webp) |
| **Calendario mensual** | **En el celular** |
| ![Calendario mensual de turnos](docs/capturas/calendario.webp) | <img src="docs/capturas/movil-inicio.webp" alt="Web pública en un celular" width="220"> <img src="docs/capturas/movil-login.webp" alt="Inicio de sesión en un celular" width="220"> |

[Ver la web pública completa](docs/capturas/web-publica-completa.webp)

## Qué puede hacer cada rol

| Rol | Pantallas |
|---|---|
| **Administración** | Tablero con cifras y estadísticas del mes, agenda del día, usuarios (alta de cualquier rol, edición, activar o desactivar, restablecer contraseña), servicios, horarios de cada profesional, calendario y todos los turnos. |
| **Recepción** | Buscador de pacientes por nombre o DNI, agenda del día de toda la clínica, turnos por confirmar, alta de pacientes con contraseña temporal, calendario. |
| **Profesional** | Próximo paciente, agenda de hoy, de la semana o del mes con «Confirmar» y «Marcar atendido», su calendario, su perfil y horarios. |
| **Paciente** | Próximo turno, reservar, reprogramar o cancelar, historial, calendario propio y sus datos de contacto. |

La matriz completa está en [docs/permisos.md](docs/permisos.md).

## Tecnologías utilizadas

| Herramienta | Para qué se usa |
|---|---|
| **Python 3 + Flask** | Servidor web, rutas y plantillas. Organizado con *app factory* y un *blueprint* por área. |
| **Flask-SQLAlchemy** | Modelos y consultas a la base, siempre parametrizadas. |
| **MySQL / MariaDB** (XAMPP) + **PyMySQL** | Base de datos relacional, con transacciones y `SELECT … FOR UPDATE` para evitar turnos duplicados. |
| **Flask-Login** | Sesiones e inicio de sesión por DNI. |
| **Flask-WTF / WTForms** | Formularios con validación y token CSRF. |
| **HTML5 + Jinja2** | Estructura de las páginas y plantillas dinámicas renderizadas por Flask, con escape automático y macros reutilizables. |
| **CSS3** | Diseño responsive, tokens de diseño, *container queries*, íconos SVG y fuente Inter autoalojada. |
| **JavaScript (vanilla)** | Interactividad de la interfaz y consultas al servidor mediante Fetch API, por ejemplo para actualizar los horarios disponibles. |
| **pytest** | 155 pruebas automáticas: reglas de turnos, permisos de cada rol, pantallas y ataques. |
| **python-dotenv** | Configuración y secretos en un archivo `.env` que no se sube al repositorio. |
| **Mermaid** | Diagramas entidad-relación y de estados en la documentación. |

## Instalación

Requisitos: Python 3.11 o superior, XAMPP (MySQL/MariaDB) y Git. Los comandos son para PowerShell en Windows.

```powershell
# 1. Descargar el proyecto (en GitHub: botón «Code» → copiar la URL)
git clone <URL-del-repositorio>
cd sistema-turnos-odontologia

# 2. Iniciar MySQL desde el panel de control de XAMPP y crear la base
C:\xampp\mysql\bin\mysql.exe -u root -e "CREATE DATABASE sonrisa_dental CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;"

# 3. Entorno virtual y dependencias
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt

# 4. Configuración: copiar el ejemplo y poner una SECRET_KEY propia
copy .env.example .env
python -c "import secrets; print(secrets.token_hex(32))"   # pegar el resultado en SECRET_KEY

# 5. Crear las tablas y cargar los datos de ejemplo
flask --app run init-db
flask --app run seed

# 6. Ejecutar y abrir http://127.0.0.1:5000
flask --app run run --debug
```

Sin una `SECRET_KEY` propia la aplicación solo arranca en modo `--debug`. Si el puerto 5000 está ocupado, agregá `--port 5001`.

### Usuarios de prueba

Los crea `flask --app run seed`. Contraseña de todas las cuentas: **`Sonrisa2026`**.

| Rol | DNI | Nombre |
|---|---|---|
| Administración | 10000001 | Ana Ferreyra |
| Recepción | 20000001 | Lucía Benítez |
| Profesional (Odontología general) | 30000001 | Valeria Medina |
| Profesional (Ortodoncia) | 30000002 | Diego Paredes |
| Profesional (Endodoncia) | 30000003 | Carla Ibarra |
| Paciente | 40000001 | Martín Gómez |
| Paciente | 40000002 | Sofía Rinaldi |
| Paciente | 40000003 | Tomás Acosta |

Para mostrar el proyecto paso a paso, seguí el [guion de demostración](docs/demo.md).

### Comandos útiles

| Comando | Qué hace |
|---|---|
| `flask --app run init-db` | Crea las tablas (no borra datos existentes). |
| `flask --app run init-db --reset` | Borra **todas** las tablas y las vuelve a crear (pide confirmación). |
| `flask --app run seed` | Carga los datos de ejemplo. Solo funciona con la base vacía. |
| `flask --app run crear-admin` | Crea un administrador nuevo (pregunta los datos). |
| `python -m pytest` | Corre las pruebas (usan SQLite en memoria, no tocan MySQL). |

La prueba de reservas simultáneas necesita MySQL real y una base **de prueba**, que se borra en cada ejecución:

```powershell
C:\xampp\mysql\bin\mysql.exe -u root -e "CREATE DATABASE IF NOT EXISTS sonrisa_dental_test CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;"
$env:MYSQL_TEST_URL = "mysql+pymysql://root:@localhost:3306/sonrisa_dental_test?charset=utf8mb4"
python -m pytest tests/test_concurrencia_mysql.py -v
```

## Cómo funcionan los turnos

- Bloques de 30 minutos dentro de las franjas semanales de cada profesional. Los servicios duran 30, 60 o 90 minutos.
- El formulario pide los horarios libres a `GET /api/disponibilidad`, y el servidor revalida todo al guardar.
- No se superponen turnos de un mismo profesional ni de un mismo paciente: la reserva bloquea las filas involucradas hasta terminar (explicado en [docs/fase1.md](docs/fase1.md)).
- Cancelar libera el horario. Reprogramar conserva el mismo turno y lo vuelve a «pendiente».

## Seguridad

- Contraseñas con hash scrypt. Política de contraseñas: letras y números, que no sean comunes ni contengan el DNI.
- Consultas parametrizadas, escape automático en las plantillas y una política de contenido (CSP) que solo ejecuta scripts propios.
- Token CSRF en todos los formularios; cerrar sesión también es por POST.
- Permisos por rol y verificación de pertenencia en el servidor (403 al intentar ver o tocar algo ajeno).
- Límite de intentos de inicio de sesión y respuesta de igual duración exista o no el DNI.
- Cabeceras contra clickjacking, cookies `HttpOnly` (y `Secure` con HTTPS) y `SECRET_KEY` obligatoria fuera de desarrollo.
- `pip-audit` sin vulnerabilidades conocidas en las dependencias.

Cada ataque, su defensa y la prueba que lo verifica: [docs/seguridad.md](docs/seguridad.md).

## Estructura

```text
app/
  models/      una clase por tabla (usuarios, profesionales, horarios, servicios, turnos)
  services/    reglas del negocio: turnos, agenda, usuarios, estadísticas, calendario
  routes/      blueprints: web pública, autenticación, turnos, usuarios y un panel por rol
  forms/       formularios con validación
  templates/   plantillas Jinja2 y componentes reutilizables
  static/      CSS, JavaScript, fuente e imágenes
  utils/       fechas, validadores, permisos y seguridad
docs/          planificación, diagrama ER, permisos, seguridad, diseño y capturas
tests/         pruebas automáticas con pytest
```

## Documentación

- [Planificación y decisiones](docs/fase1.md)
- [Diagrama entidad-relación](docs/er.md) · [Esquema SQL](docs/schema.sql)
- [Matriz de permisos y estados del turno](docs/permisos.md)
- [Seguridad](docs/seguridad.md)
- [Sistema visual](docs/diseno.md) · [DESIGN.md](DESIGN.md) · [PRODUCT.md](PRODUCT.md)
- [Guion de demostración](docs/demo.md)
- [Créditos de imágenes y tipografía](app/static/images/CREDITOS.md)
