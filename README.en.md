# Sonrisa Dental Clinic

[Español](README.md) · **English**

A web system for a dental clinic: a public website where patients get to know the clinic and book appointments online, and a private system with a dedicated dashboard for each role (administration, front desk, dentists and patients).

A full-stack web application with **Python and Flask on the backend**, **HTML5, CSS3 and JavaScript on the frontend**, and **MySQL** as the database. Flask renders HTML pages on the server using Jinja2; the interface uses custom styles and scripts.

![Demo: a patient picks a dentist, signs in and books an appointment](docs/capturas/demo-reserva.gif)

> The clinic, the people and the data are fictitious. This is a coursework project from a Python programming program, developed as a portfolio piece. The user interface is in Spanish (Argentina).

## What it does

- **No double bookings:** the booking form only offers slots that are actually free, and the server validates everything again on save. Even if two people book the same slot at the same time, only one succeeds (a transaction with row locking in MySQL).
- **Four roles with real permissions:** each role only sees what belongs to it, enforced on the server rather than by hiding buttons.
- **Full appointment lifecycle:** pending → confirmed → attended, or cancelled. Patients can reschedule and cancel online.
- **Security:** protection against SQL injection, XSS, CSRF, brute force and access to other users' data, with automated tests that attempt each attack ([details, in Spanish](docs/seguridad.md)).
- **Accessible and responsive:** AA contrast, keyboard navigation and layouts checked from 360 to 1440 px.

## Screenshots

| Public website | Admin dashboard |
|---|---|
| ![Public website home](docs/capturas/web-publica.webp) | ![Admin dashboard with key figures and today's appointments](docs/capturas/panel-admin.webp) |
| **Front desk** | **Dentist** |
| ![Front desk dashboard with patient search](docs/capturas/panel-recepcion.webp) | ![Dentist's weekly schedule](docs/capturas/panel-profesional.webp) |
| **Patient** | **Booking** |
| ![Patient dashboard with the next appointment](docs/capturas/panel-paciente.webp) | ![Booking form with available time slots](docs/capturas/reserva.webp) |
| **Monthly calendar** | **On a phone** |
| ![Monthly appointment calendar](docs/capturas/calendario.webp) | <img src="docs/capturas/movil-inicio.webp" alt="Public website on a phone" width="220"> <img src="docs/capturas/movil-login.webp" alt="Sign-in page on a phone" width="220"> |

[See the full public website](docs/capturas/web-publica-completa.webp)

## What each role can do

| Role | Screens |
|---|---|
| **Administration** | Dashboard with monthly figures and statistics, today's schedule, users (create any role, edit, activate or deactivate, reset passwords), services, each dentist's working hours, calendar and every appointment. |
| **Front desk** | Patient search by name or national ID (DNI), the whole clinic's schedule for today, appointments awaiting confirmation, patient sign-up with a temporary password, calendar. |
| **Dentist** | Next patient, schedule for today, this week or this month with "Confirm" and "Mark as attended", their calendar, profile and working hours. |
| **Patient** | Next appointment, book, reschedule or cancel, history, personal calendar and contact details. |

The full permission matrix is in [docs/permisos.md](docs/permisos.md) (Spanish).

## Tech stack

| Tool | Used for |
|---|---|
| **Python 3 + Flask** | Web server, routes and templates. Structured with an app factory and one blueprint per area. |
| **Flask-SQLAlchemy** | Models and database queries, always parameterized. |
| **MySQL / MariaDB** (XAMPP) + **PyMySQL** | Relational database, with transactions and `SELECT … FOR UPDATE` to prevent double bookings. |
| **Flask-Login** | Sessions and sign-in with the national ID number. |
| **Flask-WTF / WTForms** | Validated forms with CSRF tokens. |
| **HTML5 + Jinja2** | Page structure and dynamic templates rendered by Flask, with automatic escaping and reusable macros. |
| **CSS3** | Responsive layouts, design tokens, container queries, SVG icons and a self-hosted Inter font. |
| **Vanilla JavaScript** | User interface interactions and server requests via the Fetch API, including updates to available appointment slots. |
| **pytest** | 155 automated tests: booking rules, per-role permissions, pages and attacks. |
| **python-dotenv** | Configuration and secrets in a `.env` file that is never committed. |
| **Mermaid** | Entity-relationship and state diagrams in the documentation. |

## Getting started

Requirements: Python 3.11 or later, XAMPP (MySQL/MariaDB) and Git. Commands are for PowerShell on Windows.

```powershell
# 1. Get the code (on GitHub: "Code" button → copy the URL)
git clone <repository-URL>
cd sistema-turnos-odontologia

# 2. Start MySQL from the XAMPP control panel and create the database
C:\xampp\mysql\bin\mysql.exe -u root -e "CREATE DATABASE sonrisa_dental CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;"

# 3. Virtual environment and dependencies
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt

# 4. Configuration: copy the example and set your own SECRET_KEY
copy .env.example .env
python -c "import secrets; print(secrets.token_hex(32))"   # paste the output into SECRET_KEY

# 5. Create the tables and load the sample data
flask --app run init-db
flask --app run seed

# 6. Run it and open http://127.0.0.1:5000
flask --app run run --debug
```

Without your own `SECRET_KEY` the app only starts in `--debug` mode. If port 5000 is taken, add `--port 5001`.

### Test accounts

Created by `flask --app run seed`. Password for every account: **`Sonrisa2026`**. To sign in, use the DNI (national ID number) below.

| Role | DNI | Name |
|---|---|---|
| Administration | 10000001 | Ana Ferreyra |
| Front desk | 20000001 | Lucía Benítez |
| Dentist (General dentistry) | 30000001 | Valeria Medina |
| Dentist (Orthodontics) | 30000002 | Diego Paredes |
| Dentist (Endodontics) | 30000003 | Carla Ibarra |
| Patient | 40000001 | Martín Gómez |
| Patient | 40000002 | Sofía Rinaldi |
| Patient | 40000003 | Tomás Acosta |

### Useful commands

| Command | What it does |
|---|---|
| `flask --app run init-db` | Creates the tables (keeps existing data). |
| `flask --app run init-db --reset` | Drops **all** tables and recreates them (asks for confirmation). |
| `flask --app run seed` | Loads the sample data. Only works on an empty database. |
| `flask --app run crear-admin` | Creates a new administrator (prompts for the details). |
| `python -m pytest` | Runs the tests (in-memory SQLite, MySQL is not touched). |

The concurrent-booking test needs a real MySQL server and a **test** database, which is wiped on every run:

```powershell
C:\xampp\mysql\bin\mysql.exe -u root -e "CREATE DATABASE IF NOT EXISTS sonrisa_dental_test CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;"
$env:MYSQL_TEST_URL = "mysql+pymysql://root:@localhost:3306/sonrisa_dental_test?charset=utf8mb4"
python -m pytest tests/test_concurrencia_mysql.py -v
```

## How booking works

- 30-minute blocks within each dentist's weekly working hours. Services last 30, 60 or 90 minutes.
- The form fetches free slots from `GET /api/disponibilidad`, and the server validates everything again on save.
- Appointments never overlap for the same dentist or the same patient: booking locks the rows involved until it finishes (explained in [docs/fase1.md](docs/fase1.md), Spanish).
- Cancelling frees the slot. Rescheduling keeps the same appointment and sets it back to "pending".

## Security

- Passwords hashed with scrypt. Password policy: letters and numbers, not a common password, must not contain the DNI.
- Parameterized queries, automatic escaping in templates and a Content Security Policy that only runs the app's own scripts.
- CSRF tokens on every form; signing out is a POST as well.
- Role permissions plus ownership checks on the server (403 when trying to view or change someone else's data).
- Sign-in attempt limit, and the response takes the same time whether or not the DNI exists.
- Anti-clickjacking headers, `HttpOnly` cookies (`Secure` over HTTPS) and a mandatory `SECRET_KEY` outside development.
- `pip-audit` reports no known vulnerabilities in the dependencies.

Every attack, its defense and the test that checks it: [docs/seguridad.md](docs/seguridad.md) (Spanish).

## Project structure

```text
app/
  models/      one class per table (users, dentists, working hours, services, appointments)
  services/    business rules: appointments, schedule, users, statistics, calendar
  routes/      blueprints: public site, auth, appointments, users and one dashboard per role
  forms/       validated forms
  templates/   Jinja2 templates and reusable components
  static/      CSS, JavaScript, font and images
  utils/       dates, validators, permissions and security
docs/          planning, ER diagram, permissions, security, design and screenshots
tests/         automated tests with pytest
```

## Credits

Photos and font: see [CREDITOS.md](app/static/images/CREDITOS.md) (Spanish).
