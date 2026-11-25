# Sistema visual

## Web pública (rediseño) — «Clínica de barrio luminosa»

El usuario pidió un rediseño de la página pública a partir de una maqueta y una guía (`REDISENO_UI_UX_SONRISA_DENTAL_CLAUDE.md`): que se vea como una clínica contemporánea, cálida y profesional, y no como un panel o un texto académico.

- **Qué cambió:** se quitó la línea vertical que cruzaba la página. Ahora hay un hero con foto del consultorio, una barra de 4 accesos rápidos, servicios en tarjetas (3, 2 y 1 columnas), profesionales en tarjetas con «Ver disponibilidad», «Cómo reservar» en 4 pasos, «Nuestra clínica» con foto y un pie con contacto y horarios.
- **Qué se mantuvo:** los datos salen de la base (servicios, profesionales, horarios, próximo horario libre real), los botones llevan al flujo real de reserva, y no hay textos ni certificaciones inventadas.
- **Tipografía:** Inter en todo el sitio, guardada en el proyecto.
- **Fotos:** dos fotos libres de Unsplash, acreditadas en `app/static/images/CREDITOS.md`. Los profesionales llevan iniciales, no caras.
- **Paneles:** conservan por ahora el sistema «Señalética de clínica» descrito abajo, con la tipografía nueva. Se rediseñan después, si el usuario lo aprueba.

## Paneles — «Señalética de clínica»

Resumen para la presentación. El detalle completo (tokens, componentes, reglas) está en [DESIGN.md](../DESIGN.md).

## La idea

La web te lleva al turno como los carteles de un hospital te llevan al consultorio: **siempre sabés dónde estás y qué sigue**.

- **Placas azul petróleo** con texto blanco grande, como los carteles de un edificio.
- **Una línea de recorrido teal** que nace en el botón «Reservar turno» y une todas las secciones de la página, como las líneas de color pintadas en el piso de un hospital.
- **El marcador salmón «Estás acá»**: muestra la sección actual del panel, la parada visible de la web pública y el paso actual de la reserva. El salmón se usa **solo** para eso.

## Cómo se eligió

Se usó la skill **Impeccable** de Claude Code:

1. Se registró la verdad del producto en `PRODUCT.md` (usuarios, propósito y restricciones), con tres preguntas al usuario: datos de contacto ficticios, sin fotos y público general con adultos mayores.
2. Se listaron siete direcciones posibles a partir del mundo real de pacientes y clínicas. Un sorteo asignó «Señalética de clínica».
3. El usuario la eligió en una página de decisión, entre la dirección asignada, la favorita de Claude, una alternativa y el estándar del rubro.
4. Se construyó y se revisó en dos rondas de capturas (escritorio y celular). Después, un revisor independiente pidió ocho arreglos, que se aplicaron y se verificaron.

## Paleta (la de la guía) y su significado

| Color | Valor | Uso |
|---|---|---|
| Petróleo | `#173745` | Placas, sidebar, texto principal |
| Teal | `#0F6D73` | Línea de recorrido y botones principales |
| Salmón | `#E7AB93` | Solo ubicación: «Estás acá» |
| Menta | `#DFF2EE` | Zonas suaves, fichas de duración, iniciales |
| Fondo | `#F7FAFC` | Fondo general |

## Accesibilidad

- Tipografía **Inter** (antes Atkinson Hyperlegible Next; se cambió en el rediseño a pedido del usuario). Está guardada en el proyecto, así que funciona sin internet.
- Texto base de 18 px y botones de al menos 56 px de alto.
- Contraste AA. Los bordes de los campos tienen al menos 3:1.
- Foco visible en todos los controles.
- Los estados de turno llevan siempre **texto + pictograma**, nunca solo color.
- Se respeta la preferencia «reducir movimiento». La única animación es el trazo de la línea en el hero.

## Pantallas con el diseño definitivo

Todas. En la Fase 4 se diseñaron la web pública, el login, el registro, el panel del paciente y la reserva. En la Fase 5 se sumaron, con el mismo sistema y sin colores nuevos:

- **Paneles** de administración (tablero de cifras y estadísticas del mes), recepción (buscador de pacientes, agenda del día y turnos por confirmar) y profesional (próximo paciente y agenda del día).
- **Calendario mensual**: el día de hoy lleva el marcador salmón, porque es «estás acá» en el tiempo. Los turnos pendientes tienen borde punteado.
- **Usuarios y pacientes**: búsqueda, ficha, alta con contraseña temporal y desactivación.
- **Mis datos**, servicios, horarios y reprogramar.
