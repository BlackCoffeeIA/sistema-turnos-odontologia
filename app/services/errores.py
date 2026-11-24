class ErrorNegocio(Exception):
    """Error esperado de una regla de negocio. Su mensaje se muestra al usuario."""


class ErrorPermiso(ErrorNegocio):
    """El usuario no tiene permiso para esta acción. Las rutas responden 403."""


class NoEncontrado(ErrorNegocio):
    """El registro pedido no existe. Las rutas responden 404."""
