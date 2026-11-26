"""Defensas generales de la aplicación: cabeceras HTTP y límite de intentos de login."""
import threading
import time
from collections import defaultdict, deque

# Política de contenido: la página solo carga scripts, estilos, fuentes e imágenes
# del propio sitio. Un <script> inyectado (inline o de otro dominio) no se ejecuta.
CSP = "; ".join([
    "default-src 'self'",
    "script-src 'self'",
    "style-src 'self'",
    "img-src 'self' data:",
    "font-src 'self'",
    "connect-src 'self'",
    "object-src 'none'",
    "base-uri 'self'",
    "form-action 'self'",
    "frame-ancestors 'none'",
])


def agregar_cabeceras(respuesta, https=False):
    """Cabeceras de seguridad para todas las respuestas."""
    cabeceras = respuesta.headers
    cabeceras.setdefault("Content-Security-Policy", CSP)
    cabeceras.setdefault("X-Content-Type-Options", "nosniff")       # no adivinar tipos de archivo
    cabeceras.setdefault("X-Frame-Options", "DENY")                  # no se puede meter en un iframe ajeno
    cabeceras.setdefault("Referrer-Policy", "same-origin")           # no filtrar URLs a otros sitios
    cabeceras.setdefault("Permissions-Policy", "camera=(), microphone=(), geolocation=()")
    if https:
        cabeceras.setdefault("Strict-Transport-Security", "max-age=31536000; includeSubDomains")
    return respuesta


class LimitadorIntentos:
    """Cuenta los logins fallidos y bloquea por un rato a quien prueba contraseñas.

    Se cuenta por IP + DNI (5 fallos bloquean ese DNI desde esa IP) y por IP sola
    (20 fallos bloquean la IP). No se bloquea el DNI desde cualquier lugar: si no,
    un atacante podría dejar sin acceso a un paciente a propósito.
    Los datos viven en memoria: alcanzan para un servidor de un solo proceso,
    como el de este proyecto. Con varios procesos habría que guardarlos en la base.
    """

    def __init__(self, max_por_dni=5, max_por_ip=20, ventana_segundos=15 * 60):
        self.max_por_dni = max_por_dni
        self.max_por_ip = max_por_ip
        self.ventana = ventana_segundos
        self._fallos = defaultdict(deque)
        self._lock = threading.Lock()

    def _vigentes(self, clave, ahora):
        fallos = self._fallos[clave]
        while fallos and ahora - fallos[0] > self.ventana:
            fallos.popleft()
        return fallos

    def segundos_de_bloqueo(self, ip, dni):
        """0 si puede intentar; si no, cuántos segundos faltan para el desbloqueo."""
        ahora = time.monotonic()
        with self._lock:
            espera = 0
            for clave, maximo in (((ip, dni), self.max_por_dni), ((ip, None), self.max_por_ip)):
                fallos = self._vigentes(clave, ahora)
                if len(fallos) >= maximo:
                    espera = max(espera, self.ventana - (ahora - fallos[-maximo]))
            return int(espera) + (1 if espera else 0)

    def registrar_fallo(self, ip, dni):
        ahora = time.monotonic()
        with self._lock:
            self._fallos[(ip, dni)].append(ahora)
            self._fallos[(ip, None)].append(ahora)

    def limpiar(self, ip, dni):
        """Un login correcto borra los fallos de ese DNI (no los de la IP)."""
        with self._lock:
            self._fallos.pop((ip, dni), None)
