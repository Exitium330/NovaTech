from django.contrib import messages
from django.core.exceptions import ValidationError
from django.core.validators import validate_email
from django.db.models import Q
from django.http import JsonResponse
from django.shortcuts import redirect, render
from django.urls import reverse
from django.utils.http import url_has_allowed_host_and_scheme

from catalogo.models import Categoria, Producto, Servicio

from .i18n import IDIOMAS_VALIDOS, SESSION_KEY_IDIOMA, obtener_idioma, traducir
from .models import MensajeContacto


def inicio(request):
    """Portada pública con slider corporativo, productos y servicios destacados."""
    productos_destacados = Producto.objects.filter(is_active=True).select_related('categoria')[:4]
    servicios_destacados = Servicio.objects.filter(is_active=True)[:4]
    return render(
        request,
        'core/inicio.html',
        {
            'productos_destacados': productos_destacados,
            'servicios_destacados': servicios_destacados,
        },
    )


def nosotros(request):
    """Página corporativa Quiénes Somos."""
    return render(request, 'core/nosotros.html')


def productos(request):
    """Catálogo público dinámico de productos con filtros por categoría y búsqueda."""
    categoria_id = (request.GET.get('categoria') or '').strip()
    busqueda = (request.GET.get('q') or '').strip()

    categorias = Categoria.objects.filter(is_active=True)
    queryset = Producto.objects.filter(is_active=True, categoria__is_active=True).select_related('categoria')

    categoria_activa = None
    if categoria_id.isdigit():
        categoria_activa = int(categoria_id)
        queryset = queryset.filter(categoria_id=categoria_activa)

    if busqueda:
        queryset = queryset.filter(
            Q(nombre__icontains=busqueda)
            | Q(descripcion__icontains=busqueda)
            | Q(categoria__nombre__icontains=busqueda)
        )

    return render(
        request,
        'core/productos.html',
        {
            'productos': queryset,
            'categorias': categorias,
            'categoria_activa': categoria_activa,
            'busqueda': busqueda,
        },
    )


def servicios(request):
    """Catálogo público dinámico de servicios técnicos con buscador."""
    busqueda = (request.GET.get('q') or '').strip()
    queryset = Servicio.objects.filter(is_active=True)

    if busqueda:
        queryset = queryset.filter(
            Q(nombre__icontains=busqueda) | Q(descripcion__icontains=busqueda)
        )

    return render(
        request,
        'core/servicios.html',
        {
            'servicios': queryset,
            'busqueda': busqueda,
        },
    )


def contacto(request):
    """Formulario público de Contáctenos con validación y persistencia en MensajeContacto."""
    if request.method == 'POST':
        idioma = obtener_idioma(request)
        datos = {
            'nombre': (request.POST.get('nombre') or '').strip(),
            'correo': (request.POST.get('correo') or '').strip().lower(),
            'asunto': (request.POST.get('asunto') or '').strip(),
            'mensaje': (request.POST.get('mensaje') or '').strip(),
        }
        errores = {}

        if not (2 <= len(datos['nombre']) <= 80):
            errores['nombre'] = traducir('msg_contacto_nombre', idioma)

        if not (6 <= len(datos['correo']) <= 80):
            errores['correo'] = traducir('msg_contacto_correo_len', idioma)
        else:
            try:
                validate_email(datos['correo'])
            except ValidationError:
                errores['correo'] = traducir('msg_contacto_correo_val', idioma)

        if not (3 <= len(datos['asunto']) <= 120):
            errores['asunto'] = traducir('msg_contacto_asunto', idioma)

        if not (10 <= len(datos['mensaje']) <= 1000):
            errores['mensaje'] = traducir('msg_contacto_mensaje', idioma)

        if errores:
            messages.error(request, traducir('msg_contacto_err', idioma))
            return render(
                request,
                'core/contacto.html',
                {'datos': datos, 'errores': errores},
                status=400,
            )

        MensajeContacto.objects.create(**datos)
        messages.success(
            request,
            traducir('msg_contacto_ok', idioma),
        )
        return redirect('core:contacto')

    return render(request, 'core/contacto.html', {'datos': {}, 'errores': {}})


def cambiar_idioma(request):
    """Cambia el idioma activo en la sesión entre Español ('es') e Inglés ('en')."""
    idioma_req = (
        request.POST.get('idioma')
        if request.method == 'POST'
        else request.GET.get('idioma')
    )
    idioma_req = (idioma_req or '').strip().lower()
    es_json = (
        'application/json' in (request.headers.get('Accept') or '')
        or request.headers.get('X-Requested-With') == 'XMLHttpRequest'
    )

    if idioma_req in IDIOMAS_VALIDOS:
        request.session[SESSION_KEY_IDIOMA] = idioma_req
        if es_json:
            return JsonResponse({'ok': True, 'idioma': idioma_req})
    elif es_json:
        return JsonResponse(
            {'ok': False, 'idioma': obtener_idioma(request)},
            status=400,
        )

    siguiente = (
        request.POST.get('next')
        or request.GET.get('next')
        or request.META.get('HTTP_REFERER')
        or ''
    )
    if siguiente and url_has_allowed_host_and_scheme(
        siguiente,
        allowed_hosts={request.get_host()},
        require_https=request.is_secure(),
    ):
        return redirect(siguiente)
    return redirect(reverse('core:inicio'))
