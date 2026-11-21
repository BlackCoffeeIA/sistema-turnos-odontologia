-- =====================================================================
-- Clínica Sonrisa Dental — Esquema de base de datos
-- Motor: MySQL 8 / MariaDB 10.4+ (XAMPP) · InnoDB · utf8mb4
-- Uso:  mysql -u root sonrisa_dental < docs/schema.sql
-- La aplicación también puede crear estas tablas con `flask init-db`.
-- =====================================================================

SET NAMES utf8mb4;

DROP TABLE IF EXISTS turnos;
DROP TABLE IF EXISTS horarios_profesionales;
DROP TABLE IF EXISTS servicios;
DROP TABLE IF EXISTS profesionales;
DROP TABLE IF EXISTS usuarios;

-- ---------------------------------------------------------------------
-- usuarios: toda persona del sistema. Se identifica por DNI (sin puntos).
-- ---------------------------------------------------------------------
CREATE TABLE usuarios (
    dni                    VARCHAR(8)   NOT NULL,
    nombre                 VARCHAR(60)  NOT NULL,
    apellido               VARCHAR(60)  NOT NULL,
    email                  VARCHAR(120) NOT NULL,
    telefono               VARCHAR(20)  NULL,
    password_hash          VARCHAR(255) NOT NULL,
    rol                    ENUM('admin','recepcion','profesional','cliente') NOT NULL,
    activo                 BOOLEAN      NOT NULL DEFAULT 1,
    debe_cambiar_password  BOOLEAN      NOT NULL DEFAULT 0,
    fecha_creacion         DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (dni),
    UNIQUE KEY uq_usuarios_email (email),
    CONSTRAINT chk_usuarios_dni CHECK (dni REGEXP '^[0-9]{7,8}$')
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ---------------------------------------------------------------------
-- profesionales: datos extra de los usuarios con rol 'profesional'.
-- Comparte la clave primaria con usuarios (relación 1 a 0..1).
-- ---------------------------------------------------------------------
CREATE TABLE profesionales (
    dni                 VARCHAR(8)   NOT NULL,
    especialidad        VARCHAR(80)  NOT NULL,
    descripcion         TEXT         NULL,
    matricula_ficticia  VARCHAR(20)  NOT NULL,
    foto_perfil         VARCHAR(255) NULL,
    PRIMARY KEY (dni),
    UNIQUE KEY uq_profesionales_matricula (matricula_ficticia),
    CONSTRAINT fk_profesionales_usuario FOREIGN KEY (dni)
        REFERENCES usuarios (dni) ON DELETE RESTRICT ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ---------------------------------------------------------------------
-- servicios: prestaciones odontológicas. Duración en múltiplos de 30 min.
-- ---------------------------------------------------------------------
CREATE TABLE servicios (
    id                INT          NOT NULL AUTO_INCREMENT,
    nombre            VARCHAR(80)  NOT NULL,
    descripcion       TEXT         NULL,
    duracion_minutos  SMALLINT     NOT NULL DEFAULT 30,
    activo            BOOLEAN      NOT NULL DEFAULT 1,
    PRIMARY KEY (id),
    UNIQUE KEY uq_servicios_nombre (nombre),
    CONSTRAINT chk_servicios_duracion CHECK (duracion_minutos IN (30, 60, 90))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ---------------------------------------------------------------------
-- horarios_profesionales: franjas semanales de atención.
-- dia_semana: 0 = lunes ... 6 = domingo. Puede haber varias franjas por día.
-- ---------------------------------------------------------------------
CREATE TABLE horarios_profesionales (
    id               INT         NOT NULL AUTO_INCREMENT,
    profesional_dni  VARCHAR(8)  NOT NULL,
    dia_semana       TINYINT     NOT NULL,
    hora_inicio      TIME        NOT NULL,
    hora_fin         TIME        NOT NULL,
    PRIMARY KEY (id),
    KEY idx_horarios_prof_dia (profesional_dni, dia_semana),
    CONSTRAINT fk_horarios_profesional FOREIGN KEY (profesional_dni)
        REFERENCES profesionales (dni) ON DELETE CASCADE ON UPDATE CASCADE,
    CONSTRAINT chk_horarios_dia   CHECK (dia_semana BETWEEN 0 AND 6),
    CONSTRAINT chk_horarios_rango CHECK (hora_fin > hora_inicio)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ---------------------------------------------------------------------
-- turnos: reservas. Id UUID generado por la aplicación.
-- La no superposición se valida en el backend dentro de una transacción
-- con SELECT ... FOR UPDATE sobre la fila del profesional.
-- ---------------------------------------------------------------------
CREATE TABLE turnos (
    id               CHAR(36)    NOT NULL,
    cliente_dni      VARCHAR(8)  NOT NULL,
    profesional_dni  VARCHAR(8)  NOT NULL,
    servicio_id      INT         NOT NULL,
    fecha            DATE        NOT NULL,
    hora_inicio      TIME        NOT NULL,
    hora_fin         TIME        NOT NULL,
    estado           ENUM('pendiente','confirmado','atendido','cancelado') NOT NULL DEFAULT 'pendiente',
    fecha_creacion   DATETIME    NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (id),
    KEY idx_turnos_prof_fecha (profesional_dni, fecha),
    KEY idx_turnos_cliente_fecha (cliente_dni, fecha),
    CONSTRAINT fk_turnos_cliente FOREIGN KEY (cliente_dni)
        REFERENCES usuarios (dni) ON DELETE RESTRICT ON UPDATE CASCADE,
    CONSTRAINT fk_turnos_profesional FOREIGN KEY (profesional_dni)
        REFERENCES profesionales (dni) ON DELETE RESTRICT ON UPDATE CASCADE,
    CONSTRAINT fk_turnos_servicio FOREIGN KEY (servicio_id)
        REFERENCES servicios (id) ON DELETE RESTRICT ON UPDATE CASCADE,
    CONSTRAINT chk_turnos_rango CHECK (hora_fin > hora_inicio)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
