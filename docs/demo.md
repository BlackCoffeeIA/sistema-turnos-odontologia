# Guion de demostración (10 a 12 minutos)

Recorrido para mostrar el proyecto en vivo. Cada paso dice qué hacer y qué conviene contar.
Contraseña de todas las cuentas: `Sonrisa2026`.

## Antes de empezar

1. Iniciar MySQL desde XAMPP.
2. Base con datos frescos (los turnos del seed se crean relativos al día de hoy):
   ```powershell
   flask --app run init-db --reset
   flask --app run seed
   ```
3. `flask --app run run --debug` y abrir http://127.0.0.1:5000.
4. Tener una ventana de incógnito a mano para entrar con dos roles a la vez.

## 1. Web pública (1 min)

- Mostrar el inicio: qué atiende la clínica, servicios, profesionales y «Cómo reservar».
- Bajar hasta el pie: dirección, horarios y contacto.
- **Contar:** todo lo que se ve sale de la base (servicios y profesionales activos); si el admin desactiva un servicio, desaparece de la web.

## 2. Un paciente reserva un turno (2 min)

- En la tarjeta de Diego Paredes, tocar **«Ver disponibilidad»**: pide iniciar sesión.
- Entrar con **40000001**. Mostrar el **ojito** para ver la contraseña.
- Llega a la reserva con el profesional ya elegido. Elegir servicio y fecha: el horario solo ofrece los **libres de verdad**.
- Reservar: queda **pendiente de confirmación**.
- **Contar:** el servidor vuelve a validar al guardar, y una prueba con MySQL lanza reservas simultáneas del mismo horario: solo una gana.

## 3. Recepción confirma (2 min)

- En incógnito, entrar con **20000001**.
- Buscar al paciente por nombre o DNI.
- En «Por confirmar» aparece el turno recién reservado: **Confirmar**.
- Mostrar el **calendario mensual** filtrando por profesional.
- **Contar:** recepción puede dar de alta pacientes; la contraseña temporal se muestra una sola vez y el paciente tiene que cambiarla al entrar.

## 4. El profesional atiende (1 min)

- Entrar con **30000002** (Diego Paredes).
- «Próximo paciente» y la agenda con las pestañas **Hoy / Próximos 7 días / Este mes**.
- **Contar:** el profesional solo ve sus propios turnos; para buscar a un paciente necesita el DNI exacto.

## 5. Administración (2 min)

- Entrar con **10000001**.
- Indicadores (cada número lleva a su detalle) y estadísticas del mes por estado y por profesional.
- **Usuarios:** crear un profesional y mostrar que se elige el rol al crearlo.
- **Servicios y horarios:** desactivar un servicio y volver a la web pública para ver que ya no está.

## 6. Permisos y seguridad (2 min)

- Con la sesión del paciente, escribir a mano `/admin/` en la barra: **403**.
- En el login, equivocar la contraseña 5 veces: el sexto intento queda **bloqueado** aunque sea correcto.
- En «Crear cuenta», probar la contraseña `12345678`: la rechaza y explica por qué.
- **Contar:** [seguridad.md](seguridad.md) lista cada ataque probado (inyección SQL, XSS, CSRF, turnos ajenos, fuerza bruta) y la prueba automática que lo verifica.

## 7. Calidad (1 min)

- Correr `python -m pytest -q` y mostrar el resultado.
- Abrir la web en el celular o achicar la ventana: todo se reacomoda sin scroll lateral.
- Mostrar el [diagrama entidad-relación](er.md).

## Preguntas que suelen hacer

| Pregunta | Respuesta corta |
|---|---|
| ¿Por qué el DNI es la clave primaria? | Es como la clínica identifica a las personas y evita cuentas duplicadas. Ver [fase1.md](fase1.md). |
| ¿Cómo evitan dos turnos en el mismo horario? | Transacción con `SELECT … FOR UPDATE` sobre el profesional, el paciente y los turnos que se superponen. |
| ¿Por qué no React? | El alcance no lo necesitaba: con Flask, plantillas Jinja y un poco de JavaScript propio la app es más simple de instalar y de entender. |
| ¿Qué pasa si se desactiva un profesional con turnos? | Se avisa cuántos turnos futuros tiene; no se cancelan solos para que la clínica avise a cada paciente. |
