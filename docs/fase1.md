# Fase 1 — Planificación

Proyecto: **Clínica Sonrisa Dental**, sistema web de gestión odontológica (trabajo práctico escolar).

Documentos relacionados:
- [er.md](er.md): diagrama entidad-relación y restricciones.
- [permisos.md](permisos.md): matriz de permisos y estados de turno.
- [schema.sql](schema.sql): esquema MySQL reproducible.

## 1. Análisis de requisitos

El sistema tiene dos partes:

- **Web pública:** presentación de la clínica, servicios, profesionales, contacto, registro e inicio de sesión.
- **Sistema privado:** gestión de turnos, usuarios y servicios según cuatro roles: administrador, atención al cliente (recepción), profesional y cliente.

El núcleo es el **módulo de turnos**: disponibilidad calculada a partir de los horarios semanales de cada profesional, bloques de 30 minutos, sin superposiciones, validado en el servidor y protegido contra reservas simultáneas.

**Entorno:** Python 3.14, Git, MySQL/MariaDB de XAMPP.

## 2. Decisiones e inconsistencias resueltas

| # | Punto | Decisión |
|---|---|---|
| 1 | Turnos de 30 min vs. `servicios.duracion_minutos` | Los servicios duran 30, 60 o 90 min. Los turnos empiezan en la grilla de 30 min y ocupan bloques consecutivos: `hora_fin = hora_inicio + duración`. |
| 2 | Recepción registra clientes pero no administra contraseñas ajenas | Se genera una **contraseña temporal aleatoria**, se muestra una sola vez y el cliente debe cambiarla al primer ingreso (columna `debe_cambiar_password`). |
| 3 | ¿Quién crea el primer administrador? | Comando `flask crear-admin`. Los datos de ejemplo se cargan con `flask seed`. Solo un admin crea otros admins. |
| 4 | El profesional crea turnos para pacientes existentes, pero no puede ver pacientes ajenos | Busca por **DNI exacto** y solo ve nombre y apellido para confirmar la identidad. Datos completos solo de pacientes de sus turnos. |
| 5 | El stack no incluye migraciones ni librería CSRF | Esquema reproducible con `flask init-db` (`db.create_all()`) + `docs/schema.sql`. CSRF con **Flask-WTF**, única dependencia agregada. |
| 6 | Zona horaria en Windows | `zoneinfo` necesita el paquete `tzdata`. |
| 7 | "Reprogramar" no está definido | Se cambian fecha/hora del mismo turno (mismo UUID), se revalida la disponibilidad y vuelve a **Pendiente**. |
| 8 | Profesional desactivado con turnos futuros | No inicia sesión ni aparece para reservar. Sus turnos futuros activos se muestran al admin como aviso; no se cancelan automáticamente. |
| 9 | Transiciones de estado | Pendiente → Confirmado / Cancelado; Confirmado → Atendido / Cancelado. Atendido y Cancelado son finales. "Atendido" solo para turnos de hoy o pasados. |
| 10 | Límite para cancelar o reprogramar | Solo turnos futuros no finalizados. Sin regla de horas mínimas, para simplificar. |
| 11 | Horarios con corte al mediodía | Se permiten varias franjas por día; se valida que no se superpongan. |
| 12 | ¿Se puede cambiar el rol de una cuenta? (Fase 5) | No: el rol se elige al crearla. Cambiarlo dejaría turnos o datos de profesional inconsistentes; si hace falta, se desactiva y se crea otra cuenta. |
| 13 | Recepción y contraseñas (Fase 5) | Recepción crea pacientes con contraseña temporal, pero solo el admin restablece contraseñas ajenas. La temporal se muestra una sola vez, nunca se guarda en texto plano ni en mensajes flash. |

## 3. Estructura del proyecto

```text
odontologia/
├── app/
│   ├── __init__.py          # create_app(): configuración, extensiones, blueprints, comandos CLI
│   ├── extensions.py        # db, login_manager, csrf
│   ├── models/              # usuario, profesional, servicio, horario, turno
│   ├── routes/              # blueprints: publico, auth, admin, recepcion, profesional, cliente, turnos
│   ├── services/            # lógica de negocio: turnos, usuarios, estadísticas
│   ├── utils/               # decoradores de rol, validadores (DNI, email), fechas y zona horaria
│   ├── forms/               # formularios Flask-WTF
│   ├── templates/           # base, base_panel, componentes y una carpeta por sección/rol
│   └── static/              # css, js, images
├── tests/                   # pruebas de auth, permisos y turnos
├── docs/                    # documentación del proyecto
├── config.py
├── run.py
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

**Criterio:** las rutas solo reciben el formulario, llaman a un servicio y renderizan. Toda regla de negocio vive en `services/`, así se prueba y explica fácil.

## 4. Base de datos

Ver [schema.sql](schema.sql) y [er.md](er.md). Cinco tablas: `usuarios`, `profesionales`, `servicios`, `horarios_profesionales`, `turnos`. Única columna agregada respecto del enunciado: `usuarios.debe_cambiar_password`.

### Cómo se evitan los turnos duplicados

Dentro de **una sola transacción**:

1. `SELECT … FROM profesionales WHERE dni = :p FOR UPDATE` → bloquea la fila del profesional. Si dos personas reservan a la vez con el mismo profesional, la segunda espera a que termine la primera.
2. Se valida: fecha/hora futura (zona Buenos Aires), dentro de una franja configurada, alineada a la grilla de 30 min, servicio y profesional activos.
3. Se busca superposición con turnos `pendiente` o `confirmado`:
   `fecha = :f AND hora_inicio < :fin AND hora_fin > :inicio`.
4. Si no hay → `INSERT` + `COMMIT`. Si hay → `ROLLBACK` y mensaje de error.

Los turnos cancelados no cuentan en el paso 3, por eso liberan el horario. La reprogramación usa el mismo flujo. También se impide que un mismo cliente tenga dos turnos superpuestos (se bloquea también su fila, siempre después de la del profesional, para no generar bloqueos cruzados).

**Detalle importante (descubierto en la Fase 3):** con el nivel de aislamiento por defecto de InnoDB (`REPEATABLE READ`), una transacción ve los datos "congelados" desde su primera lectura. En una petición web, esa primera lectura ocurre antes de reservar (al cargar el usuario de la sesión), así que una consulta normal en el paso 3 podría no ver un turno recién guardado por otra persona. Por eso la búsqueda de superposición también es una **lectura con bloqueo** (`FOR UPDATE`), que siempre lee la versión más reciente.

**Cómo se comprobó:** `tests/test_concurrencia_mysql.py` lanza 8 reservas simultáneas del mismo horario contra MySQL real, con una pausa artificial entre validar e insertar para agrandar la ventana de carrera. Resultado: exactamente 1 reserva y 7 rechazos con un mensaje claro. Como control, al quitar el bloqueo del profesional el mismo test falla: 7 de 8 intentos terminan en *deadlock* de MySQL.

## 5. Plan por fases

Cada fase termina con un commit y un resumen: qué se implementó, cómo se prueba y qué falta.

| Fase | Contenido |
|---|---|
| **1. Planificación** ✅ | Análisis, decisiones, estructura de carpetas, esquema SQL, diagrama ER, matriz de permisos, plan. |
| **2. Backend base** ✅ | `config.py` y `.env`, `create_app`, modelos, `flask init-db`, `flask seed`, `flask crear-admin`, login por DNI, registro de clientes, logout, cambio de contraseña obligado, decorador `@rol_requerido`, redirección por rol, CSRF. Tests de autenticación. |
| **3. Turnos** ✅ | Gestión de servicios y horarios, cálculo de disponibilidad, reservar / reprogramar / cancelar / confirmar / atender con transacción y bloqueo. Endpoint JSON `GET /api/disponibilidad`. Tests de superposición y concurrencia. |
| **4. Diseño (Impeccable)** ✅ | Cargar Impeccable y su contexto, definir sistema visual (paleta, tipografía, tokens CSS, componentes). Primero página pública + login/registro + un dashboard representativo, para validar la identidad visual. Documentar en `docs/diseno.md`. |
| **5. Integración por roles** ✅ | Dashboards y pantallas de admin, recepción, profesional y cliente con datos reales. Calendario mensual, listados con filtros y búsqueda. |
| **6. Seguridad y pruebas** ✅ | Endurecimiento (límite de intentos, CSP y cabeceras, política de contraseñas, `SECRET_KEY` obligatoria), pruebas de ataque (inyección SQL, XSS, CSRF, IDOR, fuerza bruta), permisos de los 4 roles, `pip-audit`, revisión de accesibilidad y responsive. Ver [seguridad.md](seguridad.md). |
| **7. Portafolio** | README en español e inglés con capturas y GIF, guion de demostración, licencia y publicación en GitHub. |

## 6. Ejecución local

Ver el [README](../README.md#instalación-y-ejecución). Los comandos `init-db`, `seed` y `crear-admin` se implementan en la Fase 2.
