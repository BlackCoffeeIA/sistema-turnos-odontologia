# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Users

- **Pacientes (público general):** familias y adultos de todas las edades, incluidos adultos mayores que reservan desde el celular. Quieren conocer la clínica, elegir profesional y servicio, y reservar, cancelar o reprogramar un turno sin llamar por teléfono.
- **Recepción (atención al cliente):** personal que trabaja todo el día en una computadora del mostrador. Busca pacientes por nombre o DNI, crea, confirma y reprograma turnos mientras atiende gente en persona o por teléfono.
- **Profesionales odontológicos:** consultan la agenda del día entre paciente y paciente, confirman y marcan turnos como atendidos.
- **Administración:** gestiona empleados, clientes, servicios, horarios y mira estadísticas básicas.

## Product Purpose

Sistema web de gestión para **Clínica Sonrisa Dental**, una clínica odontológica **ficticia** (trabajo práctico escolar). Tiene una web pública para conocer la clínica y reservar, y un sistema privado por roles para gestionar turnos. Éxito: un paciente reserva un turno real en pocos pasos sin errores, y el personal gestiona la agenda sin turnos superpuestos. También debe ser fácil de explicar en una presentación académica.

## Positioning

La reserva muestra solo horarios realmente libres, calculados en el servidor a partir de los horarios de cada profesional, y garantiza que nunca haya dos turnos superpuestos, incluso con reservas simultáneas.

## Operating Context

- Turnos en bloques de 30 minutos; servicios de 30, 60 o 90 minutos.
- Estados de turno: pendiente, confirmado, atendido, cancelado.
- Usuarios identificados por DNI (7–8 dígitos). Zona horaria America/Argentina/Buenos_Aires.
- Cuatro roles con permisos distintos, validados en el servidor (ver `docs/permisos.md`).

## Capabilities and Constraints

- Stack obligatorio: Python 3, Flask, Flask-SQLAlchemy, Flask-Login, Flask-WTF, MySQL (MariaDB de XAMPP), plantillas Jinja2, HTML5, CSS3 y **JavaScript vanilla**. Sin React, Next.js, Tailwind, Docker ni frameworks de CSS.
- Diseño responsive para computadora, tablet y móvil.
- No dejar botones falsos ni funciones simuladas: cada control debe funcionar de verdad.
- Interfaz en español rioplatense con voseo ("Reservá", "Iniciá sesión").

## Brand Commitments

- Nombre: **Clínica Sonrisa Dental**.
- Tipografía pedida en el rediseño: **Inter** (autoalojada) en todo el sitio.
- Paleta obligatoria indicada por el usuario: primario `#0F6D73`, secundario `#173745`, fondo suave `#DFF2EE`, fondo principal `#F7FAFC`, acento `#E7AB93`.
- Personalidad pedida: clínica odontológica moderna, confiable, limpia y amigable. Interfaz moderna pero sencilla, con mucho espacio, sin abusar de gradientes, animaciones ni tarjetas decorativas.

## Evidence on Hand

- Profesionales, servicios y horarios ficticios del seed (`app/seed.py`): Valeria Medina (Odontología general), Diego Paredes (Ortodoncia), Carla Ibarra (Endodoncia) y 7 servicios con descripción y duración.
- Datos de contacto: **ficticios, autorizados por el usuario** (dirección inventada en CABA, teléfono 11 5555-xxxx, email con dominio `.test`, horario coherente con los horarios del seed).
- **Fotos:** en el rediseño de la web pública el usuario pidió fotos: se usan dos fotos de licencia libre de Unsplash (consultorio), ilustrativas y acreditadas en `app/static/images/CREDITOS.md`. Los profesionales usan las **fotos que proveyó el usuario** (`app/static/images/profesionales/`, campo `foto_perfil`); sin foto, se muestran iniciales.
- **No existen** testimonios, reseñas, premios, cifras de pacientes ni obras sociales: no inventarlos.

## Product Principles

1. Reservar un turno tiene que ser lo más fácil de la web: siempre a un clic.
2. Mostrar la verdad: solo horarios disponibles reales y estados claros.
3. Cada rol ve únicamente lo que puede usar.
4. Claridad antes que decoración: alguien mayor desde el celular tiene que poder usarla.
5. Fácil de explicar: estructura y comportamiento predecibles para una demo académica.

## Accessibility & Inclusion

Público general con adultos mayores: texto base cómodo (mínimo 16 px, preferentemente más), objetivos táctiles grandes, contraste AA o mejor, foco visible, nada que dependa solo del color (los estados de turno llevan texto) y movimiento reducido respetado.
