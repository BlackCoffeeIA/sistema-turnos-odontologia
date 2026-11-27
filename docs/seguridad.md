# Seguridad (Fase 6)

Qué ataques se tuvieron en cuenta, cómo se defiende la aplicación y qué prueba lo demuestra.
Las pruebas de ataque están en [`tests/test_seguridad.py`](../tests/test_seguridad.py).

| Ataque | Defensa | Dónde | Prueba |
|---|---|---|---|
| **Inyección SQL** (`' OR '1'='1`, `; DROP TABLE`) | Todas las consultas pasan por SQLAlchemy con parámetros: el texto del usuario nunca se pega dentro del SQL. Además, el DNI se valida con un patrón de 7–8 dígitos. | `app/services/*` | `test_inyeccion_sql_en_el_login_no_entra`, `test_inyeccion_sql_en_los_buscadores_se_trata_como_texto` |
| **Inyección de código en la página (XSS)** | Jinja escapa todo lo que muestra (`<script>` se ve como texto). Los nombres solo aceptan letras. La política de contenido (CSP) bloquea cualquier script inline o de otro dominio, así que aunque algo se colara no se ejecutaría. El JS nunca usa `innerHTML`. | plantillas, `app/utils/seguridad.py` | `test_html_guardado_en_la_base_se_muestra_escapado`, `test_ninguna_pagina_tiene_scripts_ni_eventos_inline` |
| **CSRF** (un sitio ajeno envía un formulario con tu sesión) | Token de Flask-WTF en todos los formularios; cerrar sesión también es POST con token. Cookies `SameSite=Lax`. | `app/extensions.py`, formularios | `test_post_sin_token_csrf_se_rechaza`, `test_post_con_token_csrf_funciona_y_logout_lo_exige` |
| **Ver o modificar datos ajenos cambiando la URL** (IDOR) | Cada servicio verifica que el turno o la cuenta pertenezcan a quien lo pide (403), además de los permisos por rol. | `turnos_service`, `usuarios_service`, `decoradores.py` | `test_no_se_puede_tocar_un_turno_ajeno_cambiando_el_id`, `test_cada_rol_no_entra_a_lo_ajeno`, `test_paciente_no_reserva_a_nombre_de_otro` |
| **Fuerza bruta de contraseñas** | 5 fallos seguidos bloquean ese DNI desde esa IP por 15 minutos; 20 fallos bloquean la IP. No se bloquea el DNI desde cualquier lugar, para que nadie pueda dejar sin acceso a un paciente a propósito. | `LimitadorIntentos` en `app/utils/seguridad.py` | `test_cinco_fallos_bloquean_aunque_despues_acierte`, `test_el_bloqueo_no_afecta_a_otra_cuenta_ni_a_otra_ip` |
| **Averiguar qué DNI tienen cuenta** | El mensaje de error es el mismo («DNI o contraseña incorrectos») y para un DNI inexistente también se calcula un hash, así la respuesta tarda lo mismo. | `usuarios_service.autenticar` | `test_el_dni_inexistente_tambien_calcula_un_hash` |
| **Contraseñas débiles** | Mínimo 8 caracteres, letras y números, no puede ser una de las más comunes ni contener el DNI. Se valida en el formulario y en el servicio. | `validadores.problema_password` | `test_registro_rechaza_contrasenas_debiles`, `test_el_servicio_tambien_rechaza_contrasenas_debiles` |
| **Robo de la base de contraseñas** | Hash scrypt (Werkzeug) con sal: no se pueden leer ni revertir. | `Usuario.set_password` | `test_las_contrasenas_se_guardan_con_hash` |
| **Redirección a un sitio falso después del login** (`?next=https://...`) | Solo se aceptan rutas internas; se rechazan `//`, barras invertidas y caracteres de control. | `app/utils/navegacion.py` | `test_next_no_redirige_a_otro_sitio` |
| **Meter la página dentro de otra para engañar clics** (clickjacking) | `X-Frame-Options: DENY` y `frame-ancestors 'none'`. | `agregar_cabeceras` | `test_cabeceras_de_seguridad_en_todas_las_respuestas` |
| **Falsificar la sesión** | La cookie de sesión va firmada con `SECRET_KEY`. Fuera del modo desarrollo la app **no arranca** si la clave es la de ejemplo o tiene menos de 32 caracteres. | `create_app` | `test_sin_secret_key_real_no_arranca_fuera_de_desarrollo` |
| **Robo de cookies** | `HttpOnly` (JavaScript no las lee). Con `USAR_HTTPS=1`: cookies `Secure` y cabecera HSTS. | `config.py` | `test_con_https_las_cookies_son_seguras_y_se_envia_hsts` |
| **Peticiones gigantes** | Límite de 1 MB por petición (413). | `MAX_CONTENT_LENGTH` | `test_peticiones_enormes_se_rechazan` |
| **Filtrar detalles internos en errores** | Páginas propias para 400, 403, 404, 413 y 500, sin trazas ni nombres de tablas. | `app/templates/errores/` | `test_los_errores_no_muestran_detalles_internos` |
| **Librerías con vulnerabilidades conocidas** | `pip-audit -r requirements.txt` (26/11/2026): *No known vulnerabilities found*. | `requirements.txt` | se corre a mano |

## Secretos

- `SECRET_KEY` y la conexión a la base se leen del archivo `.env`, que está en `.gitignore` y nunca se subió al repositorio (verificado en el historial de git). En el repositorio solo está `.env.example`, sin valores reales.
- El proyecto no usa API keys ni servicios externos.
- Los usuarios y la contraseña de prueba (`Sonrisa2026`) son ficticios y solo existen después de correr `flask seed` en una base local.

## Límites conocidos

- El contador de intentos de login vive en memoria: alcanza para el servidor de un solo proceso de este proyecto. Con varios procesos o servidores habría que guardarlo en la base.
- El registro público avisa si un DNI o email ya tiene cuenta (hace falta para que la persona sepa qué pasa); con eso se puede saber que un DNI está registrado, pero no se puede entrar sin la contraseña.
- MariaDB de XAMPP usa `root` sin contraseña, como viene por defecto. En un servidor real hay que crear un usuario de base con permisos solo sobre `sonrisa_dental` y contraseña.
