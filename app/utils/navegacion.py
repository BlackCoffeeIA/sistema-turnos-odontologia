from urllib.parse import urlsplit


def es_destino_seguro(destino) -> bool:
    """Evita redirecciones a otros sitios: solo rutas internas como '/cliente/'."""
    if not destino or not destino.startswith("/") or destino.startswith("//"):
        return False
    partes = urlsplit(destino)
    return not partes.scheme and not partes.netloc
