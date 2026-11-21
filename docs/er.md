# Diagrama entidad-relación

```mermaid
erDiagram
    USUARIOS ||--o| PROFESIONALES : "es (si rol = profesional)"
    PROFESIONALES ||--o{ HORARIOS_PROFESIONALES : "tiene"
    USUARIOS ||--o{ TURNOS : "reserva (cliente)"
    PROFESIONALES ||--o{ TURNOS : "atiende"
    SERVICIOS ||--o{ TURNOS : "se presta en"

    USUARIOS {
        varchar dni PK "7-8 dígitos"
        varchar nombre
        varchar apellido
        varchar email UK
        varchar telefono
        varchar password_hash
        enum rol "admin | recepcion | profesional | cliente"
        bool activo
        bool debe_cambiar_password
        datetime fecha_creacion
    }
    PROFESIONALES {
        varchar dni PK, FK
        varchar especialidad
        text descripcion
        varchar matricula_ficticia UK
        varchar foto_perfil
    }
    SERVICIOS {
        int id PK
        varchar nombre UK
        text descripcion
        smallint duracion_minutos "30 | 60 | 90"
        bool activo
    }
    HORARIOS_PROFESIONALES {
        int id PK
        varchar profesional_dni FK
        smallint dia_semana "0 = lunes"
        time hora_inicio
        time hora_fin
    }
    TURNOS {
        char36 id PK "UUID"
        varchar cliente_dni FK
        varchar profesional_dni FK
        int servicio_id FK
        date fecha
        time hora_inicio
        time hora_fin
        enum estado "pendiente | confirmado | atendido | cancelado"
        datetime fecha_creacion
    }
```

## Relaciones

| Relación | Cardinalidad | Explicación |
|---|---|---|
| usuarios → profesionales | 1 : 0..1 | Un usuario con rol `profesional` tiene exactamente una fila en `profesionales`, que usa el **mismo DNI** como clave primaria y foránea. Los demás usuarios no tienen fila. |
| profesionales → horarios_profesionales | 1 : N | Un profesional tiene varias franjas semanales (ej. lunes 9–13 y lunes 15–19). |
| usuarios (cliente) → turnos | 1 : N | Un paciente puede tener muchos turnos a lo largo del tiempo. |
| profesionales → turnos | 1 : N | Un profesional atiende muchos turnos. |
| servicios → turnos | 1 : N | Cada turno corresponde a un único servicio; un servicio aparece en muchos turnos. |

## Restricciones principales

- **DNI como clave primaria** de `usuarios` (`VARCHAR(8)`, solo dígitos, 7 u 8 caracteres). No existe ID autoincremental para personas.
- **Email único** por usuario.
- **Matrícula ficticia única** por profesional.
- **Duración de servicios**: 30, 60 o 90 minutos (bloques de 30).
- **Franjas horarias válidas**: `hora_fin > hora_inicio`, `dia_semana` entre 0 y 6.
- **`ON DELETE RESTRICT`** en las FK de turnos y profesionales: no se puede borrar físicamente a un usuario con historial; se usa `activo = 0` (baja lógica).
- **No superposición de turnos**: un profesional no puede tener dos turnos *pendientes o confirmados* que se crucen. Se garantiza en el backend con una transacción que bloquea la fila del profesional (`SELECT … FOR UPDATE`) antes de verificar e insertar. Los turnos cancelados no bloquean el horario.
- **Rol del cliente**: la FK `cliente_dni` apunta a `usuarios`; que el usuario tenga rol `cliente` se valida en la aplicación.
