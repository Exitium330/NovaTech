"""Context processors globales para el proyecto NovaTech."""

from .i18n import obtener_idioma, obtener_traducciones, obtener_traducciones_js


def i18n_context(request):
    """Inyecta idioma activo y diccionarios de traducción en todas las plantillas."""
    idioma = obtener_idioma(request)
    return {
        'idioma': idioma,
        't': obtener_traducciones(idioma),
        't_js': obtener_traducciones_js(idioma),
    }
