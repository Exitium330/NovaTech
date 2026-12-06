from functools import wraps
from urllib.parse import quote

from django.conf import settings
from django.contrib import messages
from django.contrib.auth import logout
from django.shortcuts import redirect

from core.i18n import SESSION_KEY_IDIOMA, obtener_idioma, traducir


def aplicar_cabeceras_no_cache(response):
    """Evita almacenamiento en caché o bfcache para impedir volver con flechas tras logout."""
    response['Cache-Control'] = 'no-store, no-cache, must-revalidate, max-age=0, private'
    response['Pragma'] = 'no-cache'
    response['Expires'] = '0'
    return response


def obtener_url_dashboard(usuario):
    """Retorna la URL del dashboard correspondiente al rol del usuario."""
    rol = getattr(usuario, 'rol', None)
    if rol == 'admin':
        return '/ventas/dashboard/admin/'
    if rol == 'empleado':
        return '/ventas/dashboard/empleado/'
    return '/ventas/dashboard/cliente/'


def rol_requerido(*roles_permitidos):
    """Restringe el acceso de una vista únicamente a usuarios activos con el rol permitido."""

    def decorador(view_func):
        @wraps(view_func)
        def _wrapped_view(request, *args, **kwargs):
            if not request.user.is_authenticated:
                ruta_login = getattr(settings, 'LOGIN_URL', '/usuarios/login/')
                destino = quote(request.get_full_path(), safe='/?=&')
                return aplicar_cabeceras_no_cache(redirect(f'{ruta_login}?next={destino}'))

            if not request.user.is_active:
                idioma = obtener_idioma(request)
                logout(request)
                request.session[SESSION_KEY_IDIOMA] = idioma
                messages.error(request, traducir('msg_cuenta_inactiva', idioma))
                return aplicar_cabeceras_no_cache(
                    redirect(getattr(settings, 'LOGIN_URL', '/usuarios/login/'))
                )

            if request.user.rol not in roles_permitidos:
                idioma = obtener_idioma(request)
                messages.warning(
                    request,
                    traducir('msg_sin_permisos', idioma),
                )
                return aplicar_cabeceras_no_cache(redirect(obtener_url_dashboard(request.user)))

            response = view_func(request, *args, **kwargs)
            return aplicar_cabeceras_no_cache(response)

        return _wrapped_view

    return decorador
