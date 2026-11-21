"""Opciones compartidas por todas las tablas."""

# Motor y codificación para MySQL/MariaDB. SQLite ignora estas opciones.
OPCIONES_MYSQL = {
    "mysql_engine": "InnoDB",
    "mysql_charset": "utf8mb4",
    "mysql_collate": "utf8mb4_unicode_ci",
}
