# Matriz de permisos

✔ = permitido · ✗ = prohibido · "propios" = solo registros relacionados con el usuario logueado.

| Acción | Admin | Recepción | Profesional | Cliente |
|---|:-:|:-:|:-:|:-:|
| Ver web pública, servicios y profesionales | ✔ | ✔ | ✔ | ✔ |
| Registrarse desde la web pública | – | – | – | ✔ (solo como cliente) |
| Crear / editar / desactivar empleados (profesionales y recepción) | ✔ | ✗ | ✗ | ✗ |
| Crear administradores y asignar roles (el rol se elige al crear la cuenta) | ✔ | ✗ | ✗ | ✗ |
| Crear clientes | ✔ | ✔ (contraseña temporal) | ✗ | ✗ |
| Editar datos de contacto de clientes | ✔ | ✔ | ✗ | solo los propios |
| Desactivar clientes | ✔ | ✗ | ✗ | ✗ |
| Buscar pacientes por nombre o DNI | ✔ | ✔ | solo DNI exacto, datos mínimos | ✗ |
| Ver datos completos de un paciente | ✔ | ✔ | solo pacientes de sus turnos | solo los propios |
| Gestionar servicios odontológicos | ✔ | ✗ | ✗ | ✗ |
| Configurar horarios de profesionales | ✔ | ✗ | ver los propios | ✗ |
| Consultar disponibilidad | ✔ | ✔ | ✔ | ✔ |
| Crear turno | ✔ cualquiera | ✔ cualquiera | ✔ solo consigo mismo | ✔ solo para sí |
| Confirmar turno pendiente | ✔ | ✔ | propios | ✗ |
| Reprogramar turno | ✔ | ✔ | propios, dentro de su horario | propios |
| Cancelar turno | ✔ | ✔ | propios | propios |
| Marcar turno como atendido | ✔ | ✗ | propios | ✗ |
| Calendario / agenda | general | general | solo la suya | solo sus turnos |
| Estadísticas básicas | ✔ | ✗ | ✗ | ✗ |
| Cambiar su propia contraseña | ✔ | ✔ | ✔ | ✔ |
| Cambiar contraseñas ajenas | ✔ | ✗ | ✗ | ✗ |

## Dónde está cada permiso en el código (Fase 5)

| Pantalla | Ruta | Control |
|---|---|---|
| Usuarios / Pacientes | `/usuarios/…` | Blueprint solo para admin y recepción; `usuarios_service.puede_gestionar` limita a recepción a pacientes (403). |
| Activar, desactivar, restablecer contraseña | `POST /usuarios/<dni>/…` | Solo admin (`ErrorPermiso` → 403). Nadie se desactiva a sí mismo. |
| Confirmar paciente por DNI | `GET /api/paciente?dni=` | Personal y profesionales; devuelve solo DNI y nombre. Pacientes: 403. |
| Calendario y listado | `/turnos/calendario`, `/turnos/` | Usan `turnos_visibles(actor)`: cada rol ve solo su alcance. Filtros por profesional y paciente solo para el personal. |
| Mis datos | `/mi-cuenta` | Cada usuario edita solo su email y teléfono. |
| Estadísticas | `/admin/` | Blueprint de admin. |

## Cómo se aplica

1. **Por rol:** cada ruta privada lleva el decorador `@rol_requerido(...)`. Si el rol no corresponde, el servidor responde **403**, aunque el usuario escriba la URL a mano.
2. **Por pertenencia:** la capa de servicios verifica que el registro le pertenezca (ej. que el turno sea del profesional o del cliente logueado) antes de mostrar o modificar.
3. **Usuarios inactivos** no pueden iniciar sesión.
4. **Contraseña temporal:** si `debe_cambiar_password = 1`, el usuario solo puede acceder a la pantalla de cambio de contraseña hasta que la cambie.
5. Ocultar botones en la interfaz es solo comodidad visual, **nunca** el mecanismo de seguridad.

## Estados de un turno

```mermaid
stateDiagram-v2
    [*] --> Pendiente : reserva
    Pendiente --> Confirmado : confirmar
    Pendiente --> Cancelado : cancelar
    Confirmado --> Atendido : marcar atendido (hoy o pasado)
    Confirmado --> Cancelado : cancelar
    Pendiente --> Pendiente : reprogramar
    Confirmado --> Pendiente : reprogramar
    Atendido --> [*]
    Cancelado --> [*]
```
