---
name: Clínica Sonrisa Dental
description: Señalética de clínica. La web te lleva al turno como los carteles te llevan al consultorio.
colors:
  petroleo: "#173745"
  petroleo-claro: "#234B5C"
  petroleo-borde: "#2E5868"
  teal: "#0F6D73"
  teal-oscuro: "#0B5459"
  salmon: "#E7AB93"
  salmon-claro: "#F8E3DA"
  menta: "#DFF2EE"
  menta-borde: "#BFDDD6"
  menta-tenue: "#EEF8F5"
  borde-suave: "#DCEAE8"
  fondo: "#F7FAFC"
  blanco: "#FFFFFF"
  tinta: "#173745"
  tinta-suave: "#44606C"
  tinta-en-placa: "#C9DCE2"
  trazo: "#5F7C85"
  error: "#9E2B25"
  error-fondo: "#FBE8E5"
  estado-pendiente-tinta: "#6E3520"
  estado-atendido-fondo: "#E4EAEE"
typography:
  display:
    fontFamily: "Inter, Segoe UI, system-ui, sans-serif"
    fontSize: "clamp(2.5rem, 2rem + 3.6vw, 4.75rem)"
    fontWeight: 800
    lineHeight: 1.1
    letterSpacing: "-0.025em"
  headline:
    fontFamily: "Inter, Segoe UI, system-ui, sans-serif"
    fontSize: "clamp(1.875rem, 1.5rem + 1.8vw, 2.875rem)"
    fontWeight: 800
    lineHeight: 1.1
    letterSpacing: "-0.02em"
  title:
    fontFamily: "Inter, Segoe UI, system-ui, sans-serif"
    fontSize: "1.375rem"
    fontWeight: 700
    lineHeight: 1.1
    letterSpacing: "-0.01em"
  body:
    fontFamily: "Inter, Segoe UI, system-ui, sans-serif"
    fontSize: "1.125rem"
    fontWeight: 400
    lineHeight: 1.55
  label:
    fontFamily: "Inter, Segoe UI, system-ui, sans-serif"
    fontSize: "0.9375rem"
    fontWeight: 700
    lineHeight: 1.2
  marcador:
    fontFamily: "Inter, Segoe UI, system-ui, sans-serif"
    fontSize: "0.8125rem"
    fontWeight: 800
    lineHeight: 1.2
  cifra:
    fontFamily: "Inter, Segoe UI, system-ui, sans-serif"
    fontSize: "clamp(2rem, 1.6rem + 1.8vw, 3rem)"
    fontWeight: 800
    lineHeight: 1
    letterSpacing: "-0.02em"
    fontFeature: "tnum"
rounded:
  ficha: "6px"
  control: "8px"
  placa: "12px"
  parada: "50%"
spacing:
  m: "8px"
  m2: "16px"
  m3: "24px"
  m4: "32px"
  m6: "48px"
  m8: "64px"
  m12: "96px"
  linea: "8px"
  ancho: "76rem"
components:
  button-primary:
    backgroundColor: "{colors.teal}"
    textColor: "{colors.blanco}"
    typography: "{typography.label}"
    rounded: "{rounded.control}"
    padding: "0 24px"
    height: "56px"
  button-primary-hover:
    backgroundColor: "{colors.teal-oscuro}"
    textColor: "{colors.blanco}"
  button-primary-grande:
    backgroundColor: "{colors.teal}"
    textColor: "{colors.blanco}"
    rounded: "{rounded.control}"
    padding: "0 32px"
    height: "64px"
  button-secondary:
    backgroundColor: "{colors.blanco}"
    textColor: "{colors.petroleo}"
    rounded: "{rounded.control}"
    padding: "0 24px"
    height: "56px"
  button-secondary-hover:
    backgroundColor: "{colors.menta}"
    textColor: "{colors.petroleo}"
  button-peligro:
    backgroundColor: "{colors.blanco}"
    textColor: "{colors.error}"
    rounded: "{rounded.control}"
    padding: "0 24px"
    height: "56px"
  button-peligro-hover:
    backgroundColor: "{colors.error-fondo}"
    textColor: "{colors.error}"
  input:
    backgroundColor: "{colors.blanco}"
    textColor: "{colors.tinta}"
    rounded: "{rounded.control}"
    padding: "12px 16px"
    height: "56px"
  placa:
    backgroundColor: "{colors.petroleo}"
    textColor: "{colors.blanco}"
    rounded: "{rounded.placa}"
    padding: "24px"
  placa-clara:
    backgroundColor: "{colors.blanco}"
    textColor: "{colors.tinta}"
    rounded: "{rounded.placa}"
    padding: "24px"
  marcador-estas-aca:
    backgroundColor: "{colors.salmon}"
    textColor: "{colors.petroleo}"
    typography: "{typography.marcador}"
    rounded: "{rounded.ficha}"
    padding: "2px 8px"
  ficha-duracion:
    backgroundColor: "{colors.menta}"
    textColor: "{colors.teal-oscuro}"
    typography: "{typography.label}"
    rounded: "{rounded.ficha}"
    padding: "4px 8px"
  estado-pendiente:
    backgroundColor: "{colors.salmon-claro}"
    textColor: "{colors.estado-pendiente-tinta}"
    typography: "{typography.label}"
    rounded: "{rounded.ficha}"
    padding: "4px 8px 4px 6px"
  estado-confirmado:
    backgroundColor: "{colors.menta}"
    textColor: "{colors.teal-oscuro}"
    typography: "{typography.label}"
    rounded: "{rounded.ficha}"
    padding: "4px 8px 4px 6px"
  estado-atendido:
    backgroundColor: "{colors.estado-atendido-fondo}"
    textColor: "{colors.petroleo}"
    typography: "{typography.label}"
    rounded: "{rounded.ficha}"
    padding: "4px 8px 4px 6px"
  estado-cancelado:
    backgroundColor: "{colors.error-fondo}"
    textColor: "{colors.error}"
    typography: "{typography.label}"
    rounded: "{rounded.ficha}"
    padding: "4px 8px 4px 6px"
  directorio-item:
    backgroundColor: "transparent"
    textColor: "{colors.blanco}"
    rounded: "{rounded.control}"
    padding: "0 12px"
    height: "52px"
  directorio-item-actual:
    backgroundColor: "{colors.petroleo-claro}"
    textColor: "{colors.blanco}"
---

# Design System: Clínica Sonrisa Dental

Fuente de verdad: `app/static/css/sonrisa.css` (tokens en `:root`). Este documento describe lo construido en la Fase 4; si el CSS y este archivo difieren, se corrige el que quedó atrás, no se inventa un tercero.

## Dos superficies, dos mundos (por ahora)

- **Web pública → «Clínica de barrio luminosa».** Rediseño fijado por el usuario con una maqueta y `REDISENO_UI_UX_SONRISA_DENTAL_CLAUDE.md`; contrato en `app/templates/base.html`. Ver la sección «Web pública» al final.
- **Paneles privados → base compartida con la web pública** (sección «Paneles — base compartida» al final). Lo que sigue desde Overview («Señalética de clínica») documenta el origen: siguen valiendo la grilla de 8 px, los pictogramas, los estados y los componentes de formulario; el salmón «Estás acá» y las placas petróleo de contenido fueron reemplazados.
- Compartido: paleta, tokens de `:root`, Inter, pictogramas de `componentes/iconos.html`, botones, campos, fichas de duración y estados.

## Overview

**Creative North Star: "Señalética de clínica"**

La web lleva al turno como los carteles de un edificio llevan al consultorio: siempre sabés dónde estás y qué sigue. El sistema se arma con tres materiales de señalética real: **placas** azul petróleo con texto blanco grande, una **línea de recorrido** teal de 8 px que une las secciones como paradas, y un **marcador salmón «Estás acá»** que solo aparece donde está el usuario. Los pictogramas son propios (grilla de 24, trazo 2.25 redondeado) y la tipografía es Inter (antes Atkinson Hyperlegible Next), autohospedada.

La densidad es generosa: cuerpo de 18 px, controles de 56 px de alto, todo medido en módulos enteros de 8 px. La información se presenta como filas de cartel separadas por filetes de 2 px, no como grillas de tarjetas iguales. La profundidad es mínima y física: una placa apenas se despega de la pared; nada flota.

El panel privado repite el mismo mundo: la barra lateral es el directorio del edificio (placa petróleo con ítems) y el ítem actual lleva el marcador salmón. La reserva es un recorrido de pasos sobre la misma línea, donde el paso actual se extiende y dice qué hacer.

Rechazos confirmados en la dirección: el hero genérico con ilustración y la grilla de tarjetas de servicios iguales. Sin fotografías (decisión del usuario): solo SVG propios e iniciales.

**Key Characteristics:**
- Placas petróleo (12 px de radio) como superficie de anuncio; zonas menta para lo blando.
- Línea de recorrido teal de 8 px con paradas circulares de 32 px.
- Salmón reservado para la ubicación («Estás acá»), nunca decorativo.
- Grilla de 8 px (`--m`) sin excepciones de espaciado fuera de medios módulos.
- Texto grande, pesos altos (700/800), cifras tabulares en horarios y fechas.
- Un solo momento de movimiento: la línea se traza al llegar.

## Colors

Paleta de cinco colores dados por la guía más derivados del mismo tono; cada color tiene un trabajo y no se presta para otro.

### Primary
- **Teal Recorrido** (`teal`): la línea de recorrido, las paradas y el botón de acción principal («Reservar turno»). También enlaces, `accent-color`, `caret-color` y fondo de pictogramas. Es el color de "por acá se avanza".
- **Teal Hondo** (`teal-oscuro`): hover de botones y enlaces; texto sobre menta (fichas, estado confirmado, paso hecho).

### Secondary
- **Petróleo Placa** (`petroleo`): fondo de placas, barra lateral, pie, panel de acceso y `cartel-calle`; también es la tinta del texto (`tinta` tiene el mismo valor) y el anillo de foco sobre fondos claros.
- **Petróleo Claro** (`petroleo-claro`): hover y estado actual dentro de placas (filas de «Horarios libres», ítem actual del directorio), franjas de pie de placa.
- **Petróleo Borde** (`petroleo-borde`): filetes de 2 px dentro de placas.

### Tertiary
- **Salmón Estás Acá** (`salmon`): exclusivamente ubicación. Tres usos y nada más: el ítem actual del directorio lateral (rótulo «Estás acá» + ícono), la parada activa de la web pública y su subrayado de 4 px en el menú (`aria-current="location"`), y el paso actual de la reserva (círculo + rótulo). También es el anillo de foco sobre placas petróleo y el color de selección de texto.
- **Salmón Claro** (`salmon-claro`): fondo del estado pendiente y del mensaje de aviso.

### Neutral
- **Fondo Sala** (`fondo`): fondo general de página.
- **Menta Zona** (`menta`): zonas blandas: fichas de duración, iniciales, fecha de la placa de turno, cabecera de tablas, hover de botones secundarios y accesos, filete inferior del encabezado.
- **Menta Borde** (`menta-borde`): filetes de 2 px entre filas de cartel sobre fondo claro (servicios, listas de turnos, horario) y borde de `placa-clara` y tablas.
- **Blanco** (`blanco`): texto sobre placas, fondo de controles y encabezado.
- **Tinta Suave** (`tinta-suave`): bajadas, textos de apoyo, pasos de reserva por venir.
- **Tinta en Placa** (`tinta-en-placa`): texto secundario sobre petróleo.
- **Trazo** (`trazo`): borde de campos y línea/círculo de pasos inactivos; elegido para superar 3:1 contra blanco.
- **Error** (`error`, `error-fondo`): mensajes y campos con error, botón de peligro, estado cancelado.
- **Tintas de estado** (`estado-pendiente-tinta`, `estado-atendido-fondo`): existen solo para completar la familia de badges de estado; no se usan fuera de ella.

### Named Rules
**The Estás Acá Rule.** El salmón significa "vos estás acá" y nada más. Si un elemento salmón no marca la ubicación actual del usuario (página, sección o paso), está mal. Nunca como fondo decorativo, ilustración ni botón.

**The Un Color, Un Trabajo Rule.** Teal es avanzar, petróleo es anunciar, menta es zona blanda, trazo es borde de control. Un botón principal nunca es petróleo; una placa nunca es teal.

**The Nunca Solo Color Rule.** Todo estado lleva texto y pictograma además del color (badges de estado, pasos hechos con tilde, «Estás acá» escrito).

## Typography

**Display Font:** Atkinson Hyperlegible Next (con Segoe UI, system-ui, sans-serif)
**Body Font:** Atkinson Hyperlegible Next (misma familia, variable 200–800)

**Character:** Una sola familia de alta legibilidad, la misma que usaría un cartel hospitalario. La jerarquía sale del tamaño y del peso (800 para titulares), no de una segunda tipografía.

### Hierarchy
- **Display** (800, `clamp(2.5rem, 2rem + 3.6vw, 4.75rem)`, 1.1, -0.025em): `h1`; el titular del hero llega a 76 px con `max-width: 12ch`. En panel baja a `clamp(2rem, …, 3rem)`, en acceso a `clamp(2.25rem, …, 3.75rem)`.
- **Headline** (800, `clamp(1.875rem, 1.5rem + 1.8vw, 2.875rem)`, 1.1, -0.02em): `h2`, títulos de parada.
- **Title** (700, 1.375rem, 1.1): `h3`, caption de la tabla de horario; títulos de bloque en panel a 1.5rem.
- **Body** (400, 1.125rem, 1.55): texto corrido; bajadas de sección a 1.25rem y del hero a 1.3125rem en `tinta-suave`; textos de apoyo a 1rem. Medidas de 34ch–60ch.
- **Label** (700, 0.9375rem): fichas, badges de estado, etiquetas de pasos. Sentence case.
- **Marcador** (800, 0.8125rem): solo el rótulo «Estás acá».
- **Cifra** (800, `clamp(2rem, …, 3rem)`, 1, tabular): hora de la placa de turno; día de fecha a 3rem; horas en filas de cartel a 1.5rem.

### Named Rules
**The Cifras Tabulares Rule.** Toda hora, fecha, DNI, teléfono o duración usa `font-variant-numeric: tabular-nums` (clase `.numeros`, tablas y fichas lo traen de base).

**The Nada Menor a 16 Rule.** El texto mínimo de lectura es 1rem; solo el marcador «Estás acá» y la bajada de la marca (0.8125rem, 800/600) bajan de ahí, y son rótulos, no lectura.

## Layout

Todo mide múltiplos de `--m` (8 px); se permiten medios módulos (`calc(var(--m) * 1.5)`, `* 2.5`) para paddings internos. Contenedor de `min(100% - gutter*2, 76rem)` con gutter de 16 px en móvil y 32 px desde 48rem.

- **Breakpoints observados:** 30rem (filas de cartel apiladas), 40rem (pasos de reserva solo con número; registro a dos columnas), 48rem (gutter y sangría de la línea), 62rem (navegación de escritorio, grillas de hero 7fr/5fr, consultorios a 3 columnas, panel con barra lateral de 320 px), 75rem (columnas de panel 2fr/1fr).
- **Ritmo vertical:** secciones públicas de 64 px (96 px desde 62rem); cabecera de sección con 40 px abajo; hero 48/64 px (80/96 px en escritorio).
- **Línea de recorrido:** el contenedor `.recorrido` reserva una sangría izquierda (48 px móvil, 80 px desde 48rem) y dibuja la línea en x = 12/16 px; `.carril` reserva el mismo espacio sin dibujarla (hero), para que todo se alinee a la misma vertical.
- **Panel:** barra lateral sticky de 100vh en escritorio; en pantallas chicas colapsa en un menú desplegable bajo la cabecera. Contenido hasta 72rem.
- **Acceso:** pantalla partida 5fr/7fr (placa petróleo + formulario); en móvil la placa se reduce a título y bajada para que el formulario entre en el primer viewport.
- **Objetivos táctiles:** 56 px para botones y campos, 48 px para botones de navegación, 40 px para acciones de tabla; nunca menos.

### Named Rules
**The Módulo Entero Rule.** Si un espaciado no es múltiplo de 4 px derivado de `--m`, no pertenece al sistema.

**The Filas de Cartel Rule.** Las colecciones (servicios, horarios libres, turnos, horario de atención) son filas separadas por filetes de 2 px, no tarjetas en grilla. Las placas se reservan para lo que anuncia (próximo horario, consultorio, próximo turno).

## Elevation & Depth

Sistema casi plano. La profundidad la dan el contraste tonal (placa petróleo sobre fondo claro) y los filetes de 2 px; las sombras son tenues, difusas y caídas hacia abajo, como un cartel apenas separado de la pared.

### Shadow Vocabulary
- **Sombra de placa** (`--sombra-placa`: `0 1px 0 rgb(255 255 255 / 0.06) inset, 0 12px 28px -16px rgb(23 55 69 / 0.55)`): placas petróleo y `cartel-calle`. Brillo superior de 6 % + sombra corta tintada en petróleo.
- **Sombra suave** (`--sombra-suave`: `0 8px 24px -18px rgb(23 55 69 / 0.45)`): menú móvil desplegado sobre el contenido.

### Named Rules
**The Cartel en la Pared Rule.** Las sombras son difusas, con dispersión negativa y tintadas en petróleo. Nada de sombras duras desplazadas ni de levantar elementos en hover; el hover cambia el fondo o desplaza 3 px una flecha.

## Shapes

Esquinas moderadas y consistentes: 12 px (`--radio-placa`) para placas, tablas y contenedores grandes; 8 px (`--radio`) para botones, campos, pictogramas y accesos; 6 px para fichas, badges y el marcador; círculos para paradas, números de paso e iniciales. Los bordes son siempre de 2 px (3 px en los círculos de paso de reserva, 8 px en la línea y en el aro de las paradas). La línea de recorrido termina redondeada (`border-radius: 0 0 8px 8px`). El `cartel-calle` lleva el filete interior blanco de un cartel de calle porteño (`outline 2px` con `outline-offset: -10px`) y su texto en mayúsculas, propio de ese objeto. Los pictogramas se dibujan en grilla de 24 con trazo 2.25, puntas y uniones redondeadas, en `currentColor`.

## Components

### Buttons
Firmes, grandes y obvios: un botón es un cartel que se toca.
- **Shape:** esquinas de 8 px, borde de 2 px del mismo color que el fondo, 56 px de alto (64 px en `boton-grande`, 1.25rem).
- **Primary:** teal con texto blanco 700, padding horizontal 24 px, ícono de flecha a 22 px con gap de 8 px.
- **Hover / Focus:** fondo y borde pasan a `teal-oscuro` en 160 ms (`--ease`); `:active` baja 1 px; foco con contorno de 3 px petróleo a 3 px de distancia (salmón dentro de placas).
- **Secundario:** blanco con borde y texto petróleo; hover menta. Dentro de la placa de turno se invierte a transparente con borde `tinta-en-placa`.
- **Peligro:** blanco con borde y texto error; hover `error-fondo`. Solo para Cancelar.
- **Texto:** sin fondo ni borde, subrayado, hereda el color.
- **En tablas (`.acciones`):** 40 px de alto, 1rem.

### Chips
- **Fichas de duración:** menta con texto `teal-oscuro`, 6 px de radio, más tres bloques de 8×16 px con borde teal de 2 px: un bloque lleno por cada 30 minutos (30/60/90). El texto «60 min» siempre acompaña; los bloques son `aria-hidden`.
- **Badges de estado:** pictograma de 17 px con trazo 2.75 + palabra. Pendiente salmón claro con tinta `#6E3520`; Confirmado menta/teal hondo; Atendido gris azulado/petróleo; Cancelado `error-fondo`/error.

### Cards / Containers
- **Placa:** petróleo, 12 px, sombra de placa, padding 24 px; los enlaces internos van en blanco. Variantes con cabeza, filas y pie en `petroleo-claro` (`cartel-libres`, `placa-turno`).
- **Placa clara:** blanco con borde menta de 2 px, mismo radio y padding; para estados vacíos y bloques del panel.
- **Placa de turno:** fecha en bloque menta de 104 px (día a 3rem), hora en cifra blanca, acciones sobre franja `petroleo-claro`.

### Inputs / Fields
- **Style:** blanco, borde de 2 px `trazo`, radio 8 px, 56 px de alto, padding 12/16 px; select con chevron SVG propio; textarea mínimo 112 px.
- **Hover:** borde petróleo.
- **Focus:** contorno de 3 px petróleo a 2 px + borde teal.
- **Error:** borde error y mensaje en error 700 con pictograma de aviso. Ayuda en `tinta-suave` 1rem.
- **Casillas:** 22 px con `accent-color` teal.

### Navigation
- **Encabezado público:** sticky, blanco al 96 %, filete menta de 2 px, 80 px de alto. Enlaces en tinta 600 con hover teal subrayado; la sección visible lleva subrayado salmón de 4 px (`sitio.js` lo marca con IntersectionObserver). Bajo 62rem, botón «Menú» secundario que despliega un panel blanco con enlaces de 1.25rem; Escape cierra y devuelve el foco. Sin JS, el menú queda siempre visible.
- **Directorio lateral (panel):** placa petróleo de 320 px; ítems de 52 px, 600, ícono `tinta-en-placa`; hover y actual en `petroleo-claro`; el actual agrega el rótulo salmón «Estás acá» y el ícono salmón. Usuario actual con iniciales menta de 48 px. En móvil colapsa tras el botón «Menú».
- **Pie:** petróleo, enlaces blancos, aviso separado por filete `petroleo-borde`.

### Línea de recorrido (firma)
Línea teal vertical de 8 px a la izquierda del contenido público. Cada sección es una parada: círculo de 32 px con aro teal de 8 px y centro `fondo`; la última parada se rellena teal; la parada activa se rellena salmón con aro petróleo. En el hero la línea nace del botón «Reservar turno» (tramo horizontal + vertical). Los pasos de «Cómo reservar» cuelgan de la misma línea con números blancos en círculos petróleo.

### Recorrido de la reserva (firma)
Pasos horizontales sobre una línea de 8 px. Por venir: línea y círculo con borde de 3 px en `trazo`, número en tinta. Hechos: línea teal, círculo teal con tilde blanco. Actual: crece (`flex-grow: 4`, 240 ms), círculo salmón con aro petróleo, y reemplaza su etiqueta por el rótulo «Estás acá» + la indicación de qué hacer. Bajo 40rem los pasos no actuales muestran solo su número (la etiqueta queda para lectores de pantalla). `reserva.js` lo actualiza según los campos completos y marca `aria-current="step"`; es solo guía visual.

### Mensajes
Bloques de 8 px de radio con pictograma y texto 600: menta (éxito/info), `salmon-claro` (aviso), `error-fondo` (error).

### Tablas
Contenedor blanco con borde menta de 2 px y 12 px de radio, scroll horizontal; cabecera menta con texto petróleo 800 a 1rem; celdas de 16 px separadas por filete menta; cifras tabulares. La tabla de turnos (`.tabla-apilable`) se apila según el ancho de **su contenedor** (container query `tabla`, por debajo de 56rem), no de la pantalla: al lado de la barra lateral una notebook deja poco lugar. Apilada, cada fila es una ficha con sus datos en grilla (rótulo `data-etiqueta` en `tinta-suave` arriba, valor abajo) y las acciones en una fila completa. Ancha, los botones de acción se apilan en su columna. Nunca hay scroll horizontal.

### Paneles por rol (Fase 5)
- **Tablero de la clínica** (`.tablero`): una placa petróleo con cifras en filas de cartel (rótulo a la izquierda, cifra 2rem 800 tabular a la derecha, filetes `petroleo-borde`). No hay tarjetas de métricas.
- **Filas con cifra** (`.filas-cifra`): estadísticas del mes como filas; la carga por profesional lleva una barra de 8 px teal sobre menta (`.barra`), con la cifra escrita al lado.
- **Agenda del día**: `filas_turnos()` en `componentes/turnos.html` (hora, persona, servicio, estado y acciones). En las columnas del panel las acciones bajan a su propia línea; en bloques laterales (`.compacta`) también.
- **Calendario mensual** (`.calendario`): tabla de 7 columnas, lunes primero. Días de otro mes en `fondo`. Cada turno es una ficha menta; los pendientes, blancos con borde punteado `trazo` (más una leyenda: nunca solo color). **Hoy** lleva el número en círculo salmón con aro petróleo y el rótulo «Hoy»: es «estás acá» en el tiempo, la misma regla del salmón. Bajo 62rem cada día muestra solo la cantidad en una ficha teal.
- **Personas** (`.lista-personas`): filas con iniciales menta de 48 px, nombre 1.1875rem, DNI/email/teléfono en `tinta-suave`, rol como ficha y estados de cuenta como badges (Inactiva, Clave temporal). Cuentas inactivas con iniciales gris azulado.
- **Ficha de persona** (`.ficha-persona`): iniciales de 64 px + nombre como título + rótulos. Datos fijos (matrícula) en un campo punteado `.dato-fijo`.
- **Contraseña temporal** (`.clave-temporal`): placa petróleo con la clave a 2–3rem, espaciada 0.08em sobre `petroleo-claro`, seleccionable de un toque; se muestra una sola vez (respuesta `no-store`).
- **Búsqueda de mostrador** (`.busqueda`): campo de 64 px con botón «Buscar», primer elemento del panel de recepción.
- **Confirmación de paciente** (`.paciente-encontrado`): bloque menta con el nombre (o `error-fondo` si no existe) bajo el campo DNI al dar un turno.

## Do's and Don'ts

### Do:
- **Do** reservar el salmón (`#E7AB93`) para la ubicación actual: ítem del directorio, parada activa y subrayado del menú, paso actual de la reserva.
- **Do** usar teal para el recorrido y la acción principal, y que «Reservar turno» esté siempre a un clic.
- **Do** medir todo en módulos de 8 px (`--m`) y mantener controles de 56 px de alto.
- **Do** presentar colecciones como filas de cartel con filetes de 2 px `menta-borde` (o `petroleo-borde` dentro de placas).
- **Do** acompañar cada estado con texto y pictograma; cifras siempre tabulares.
- **Do** dibujar pictogramas nuevos en grilla de 24, trazo 2.25 redondeado, `currentColor`, `aria-hidden` con el texto al lado.
- **Do** cambiar el color de foco a salmón dentro de superficies petróleo (`.placa`, `.barra-lateral`, `.pie`, `.en-placa`).
- **Do** respetar `prefers-reduced-motion`: el único movimiento propio es el trazado de la línea del hero (900 ms) y transiciones de 160–240 ms con `cubic-bezier(0.16, 1, 0.3, 1)`.

### Don't:
- **Don't** usar salmón como decoración, fondo de sección, botón o ilustración.
- **Don't** armar grillas de tarjetas iguales para servicios o profesionales, ni heros con ilustración genérica.
- **Don't** usar fotografías ni avatares que no sean iniciales.
- **Don't** usar sombras duras desplazadas ni elevar elementos en hover.
- **Don't** poner bordes de controles más claros que `trazo` (`#5F7C85`): deben superar 3:1.
- **Don't** incorporar una segunda familia tipográfica ni bajar texto de lectura a menos de 1rem.
- **Don't** agregar rótulos chicos en mayúsculas sobre los títulos de sección: el título de la parada ya dice dónde estás. Las mayúsculas quedan para el `cartel-calle`.

Fase 5: los paneles de los cuatro roles, el calendario, la gestión de usuarios y «Mis datos» extienden este sistema sin agregar colores ni tipografías (ver «Paneles por rol»).


## Web pública — «Clínica de barrio luminosa»

**North Star:** una clínica de barrio luminosa y cercana, donde reservar es lo más obvio de la página. Superficies blancas sobre `fondo`, zonas amplias en `menta-tenue` (`#EEF8F5`) con curvas de 24–56 px, teal para actuar, petróleo para el texto. Sin línea de recorrido.

- **Encabezado:** sticky, blanco al 92 % con desenfoque, filete `borde-suave`. Menú: Inicio, Servicios, Profesionales, Cómo reservar y Contacto, en 600 a 1rem. Hover menta tenue; la sección visible lleva un subrayado teal de 3 px (`aria-current="location"`, lo marca `sitio.js`). Acciones: «Iniciar sesión» secundario + «Reservar turno» teal (o «Mi panel»). Bajo 70rem colapsa en «Menú».
- **Hero:** fondo menta tenue con esquinas inferiores redondeadas. H1 en Inter 750, de 40 a 64 px, tracking -0.035em, con la segunda línea en teal. Bajada de 2 líneas en `tinta-suave`. Botones grandes (primario y secundario). Tres datos verdaderos con pictograma en un cuadro blanco de 40 px. La foto del consultorio (4:3 o 5:4) tiene la esquina inferior izquierda muy curva (hasta 140 px) y es el único movimiento: se descubre con clip-path en 1.1 s y respeta reduced-motion.
- **Accesos rápidos:** barra blanca de 20 px de radio, montada sobre el borde del hero. Lleva 4 enlaces reales (ícono teal de 32 px arriba, texto 700 y dato real abajo), separados por filetes. Son 2 columnas en móvil y 4 desde 48rem.
- **Tarjetas** (`.tarjeta`): blanco, borde `borde-suave` de 1 px, radio 18 px y sombra muy sutil. En hover cambian borde y sombra, nunca se elevan. La grilla `.grilla-tarjetas` es de 1, 2 y 3 columnas.
  - **Servicio:** ícono en un cuadro menta de 52 px, título de 1.25rem y descripción (la duración no se muestra en la web pública, a pedido del usuario). La grilla se cierra con una tarjeta teal (`.tarjeta-cta`) que ocupa las columnas que faltan e invita a reservar.
  - **Profesional:** iniciales de 72 px, nombre, especialidad en teal, matrícula y descripción. Debajo de un filete van los días y horas, y «Próximo libre» solo si sale de la agenda real. El botón «Ver disponibilidad» ocupa todo el ancho y entra a la reserva con el profesional ya elegido. Va sobre una banda `menta-tenue` redondeada.
- **Cómo reservar:** 4 pasos con círculo menta (de 64 a 80 px), número en una ficha teal y chevrons `trazo` entre pasos. En móvil van en lista vertical, con el ícono a la izquierda.
- **Nuestra clínica:** foto con la esquina superior derecha muy curva, dos párrafos y tres valores con pictograma.
- **Pie:** petróleo con las esquinas superiores redondeadas. Tiene 4 columnas (marca, contacto con `id="contacto"`, horario y enlaces). Sin texto de aviso, a pedido del usuario.
- **Reglas:**
  - Ningún texto, certificación ni cifra inventada: todo número sale de la base.
  - Nada de rótulos chicos sobre los títulos.
  - Fotos de personas reales nunca para los profesionales.
  - Las fotos son ilustrativas y están acreditadas en `app/static/images/CREDITOS.md`.


## Paneles — base compartida (rediseño)

Los paneles toman el lenguaje de la web pública sin perder la estructura de directorio.

- **Barra lateral:** petróleo, ítems de 48 px y 600 a 1rem. El ítem actual es un bloque teal con texto e ícono blancos y ya no lleva el rótulo salmón.
- **Tarjetas** (`.tarjeta-panel`, y también `.placa-clara`): blanco, borde `borde-suave` de 1 px, radio de 18 px y sombra muy sutil. Los vacíos van punteados sobre `menta-tenue`. Los contadores son píldoras menta (`.contador`) y «N por confirmar» es una píldora salmón claro (`.ficha-enlace`), el acento ocasional.
- **KPI del admin** (`.kpis`): 4 tarjetas (2 columnas en móvil) con ícono menta, una cifra de 28 a 36 px en 750 tabular y la etiqueta. Toda la tarjeta enlaza a su detalle. Las cifras salen de `estadisticas_service.resumen_admin()`.
- **Tablas de turnos** (macro `tabla_turnos()`): se usan en recepción, profesional y admin, siempre a todo el ancho. La cabecera va sobre `fondo`; cuando la tarjeta es angosta (celular, tablet o notebook con barra lateral) las filas se apilan como fichas.
- **Pestañas de rango** (`.segmentos`): Hoy, Próximos 7 días y Este mes en el panel del profesional. Son enlaces reales (`?rango=`) y el actual va en teal.
- **Próximo turno** (macro `tarjeta_turno()`): tarjeta blanca con bloque de fecha menta, hora de 28 a 40 px y estado, y franja de acciones en `menta-tenue`.
- **Ubicación:** el «Estás acá» de la reserva y el «Hoy» del calendario pasan a teal. Para el salmón quedan el estado pendiente y la píldora de pendientes.
