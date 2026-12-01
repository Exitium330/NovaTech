from django.contrib import messages
from django.core.exceptions import ValidationError
from django.core.validators import validate_email
from django.db.models import Q
from django.shortcuts import redirect, render

from catalogo.models import Categoria, Producto, Servicio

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
        datos = {
            'nombre': (request.POST.get('nombre') or '').strip(),
            'correo': (request.POST.get('correo') or '').strip().lower(),
            'asunto': (request.POST.get('asunto') or '').strip(),
            'mensaje': (request.POST.get('mensaje') or '').strip(),
        }
        errores = {}

        if not (2 <= len(datos['nombre']) <= 80):
            errores['nombre'] = 'El nombre debe tener entre 2 y 80 caracteres.'

        if not (6 <= len(datos['correo']) <= 80):
            errores['correo'] = 'El correo debe tener entre 6 y 80 caracteres.'
        else:
            try:
                validate_email(datos['correo'])
            except ValidationError:
                errores['correo'] = 'Ingresa un correo electrónico válido.'

        if not (3 <= len(datos['asunto']) <= 120):
            errores['asunto'] = 'El asunto debe tener entre 3 y 120 caracteres.'

        if not (10 <= len(datos['mensaje']) <= 1000):
            errores['mensaje'] = 'El mensaje debe tener entre 10 y 1000 caracteres.'

        if errores:
            messages.error(request, 'Por favor verifica los campos del formulario de contacto.')
            return render(
                request,
                'core/contacto.html',
                {'datos': datos, 'errores': errores},
                status=400,
            )

        MensajeContacto.objects.create(**datos)
        messages.success(
            request,
            '¡Mensaje enviado exitosamente! Nuestro equipo te responderá pronto.',
        )
        return redirect('core:contacto')

    return render(request, 'core/contacto.html', {'datos': {}, 'errores': {}})
