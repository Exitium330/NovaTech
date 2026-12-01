from decimal import Decimal, InvalidOperation
from pathlib import Path

from django.contrib import messages
from django.db.models.deletion import ProtectedError
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from PIL import Image, UnidentifiedImageError

from usuarios.decorators import rol_requerido
from usuarios.models import Usuario

from .models import Categoria, Producto, Servicio

EXTENSIONES_IMAGEN_PERMITIDAS = {'.jpg', '.jpeg', '.png', '.webp'}
TAMANO_MAX_IMAGEN_BYTES = 5 * 1024 * 1024  # 5 MB


def _validar_imagen_subida(archivo):
    """Valida extensión, peso máximo (5 MB) e integridad real de una imagen con Pillow."""
    if not archivo:
        return None

    extension = Path(archivo.name).suffix.lower()
    if extension not in EXTENSIONES_IMAGEN_PERMITIDAS:
        return 'Formato de imagen no permitido. Usa JPG, JPEG, PNG o WEBP.'

    if archivo.size > TAMANO_MAX_IMAGEN_BYTES:
        return 'La imagen supera el tamaño máximo permitido de 5 MB.'

    try:
        imagen = Image.open(archivo)
        imagen.verify()
        archivo.seek(0)
    except (UnidentifiedImageError, OSError, ValueError):
        return 'El archivo seleccionado no corresponde a una imagen válida.'

    return None


def _parsear_decimal_no_negativo(valor_str):
    """Convierte texto a Decimal >= 0 o retorna None si es inválido."""
    try:
        numero = Decimal((valor_str or '').strip().replace(',', '.'))
    except (InvalidOperation, ValueError):
        return None
    if numero < 0 or numero >= Decimal('10000000000'):
        return None
    return numero.quantize(Decimal('0.01'))


# ==================== CATEGORÍAS (Solo Admin) ====================

@rol_requerido(Usuario.ROL_ADMIN)
def categorias_lista(request):
    """Listado administrativo de categorías del catálogo."""
    categorias = Categoria.objects.all()
    return render(
        request,
        'catalogo/categorias_lista.html',
        {'categorias': categorias},
    )


@rol_requerido(Usuario.ROL_ADMIN)
def categoria_crear(request):
    """Creación de una nueva categoría."""
    if request.method == 'POST':
        datos = {
            'nombre': (request.POST.get('nombre') or '').strip(),
            'descripcion': (request.POST.get('descripcion') or '').strip(),
            'is_active': request.POST.get('is_active') == 'on',
        }
        errores = {}

        if not (2 <= len(datos['nombre']) <= 80):
            errores['nombre'] = 'El nombre debe tener entre 2 y 80 caracteres.'
        elif Categoria.objects.filter(nombre__iexact=datos['nombre']).exists():
            errores['nombre'] = 'Ya existe una categoría con ese nombre.'

        if errores:
            messages.error(request, 'Corrige los errores antes de guardar la categoría.')
            return render(
                request,
                'catalogo/categoria_form.html',
                {'accion': 'Crear', 'datos': datos, 'errores': errores},
                status=400,
            )

        Categoria.objects.create(**datos)
        messages.success(request, f'Categoría "{datos["nombre"]}" creada correctamente.')
        return redirect('catalogo:categorias_lista')

    return render(
        request,
        'catalogo/categoria_form.html',
        {'accion': 'Crear', 'datos': {'is_active': True}, 'errores': {}},
    )


@rol_requerido(Usuario.ROL_ADMIN)
def categoria_editar(request, pk):
    """Edición de una categoría existente."""
    categoria = get_object_or_404(Categoria, pk=pk)

    if request.method == 'POST':
        datos = {
            'nombre': (request.POST.get('nombre') or '').strip(),
            'descripcion': (request.POST.get('descripcion') or '').strip(),
            'is_active': request.POST.get('is_active') == 'on',
        }
        errores = {}

        if not (2 <= len(datos['nombre']) <= 80):
            errores['nombre'] = 'El nombre debe tener entre 2 y 80 caracteres.'
        elif Categoria.objects.filter(nombre__iexact=datos['nombre']).exclude(pk=categoria.pk).exists():
            errores['nombre'] = 'Ya existe otra categoría con ese nombre.'

        if errores:
            messages.error(request, 'Corrige los errores antes de actualizar la categoría.')
            return render(
                request,
                'catalogo/categoria_form.html',
                {'accion': 'Editar', 'categoria': categoria, 'datos': datos, 'errores': errores},
                status=400,
            )

        categoria.nombre = datos['nombre']
        categoria.descripcion = datos['descripcion']
        categoria.is_active = datos['is_active']
        categoria.save()
        messages.success(request, f'Categoría "{categoria.nombre}" actualizada correctamente.')
        return redirect('catalogo:categorias_lista')

    datos = {
        'nombre': categoria.nombre,
        'descripcion': categoria.descripcion,
        'is_active': categoria.is_active,
    }
    return render(
        request,
        'catalogo/categoria_form.html',
        {'accion': 'Editar', 'categoria': categoria, 'datos': datos, 'errores': {}},
    )


@rol_requerido(Usuario.ROL_ADMIN)
@require_POST
def categoria_eliminar(request, pk):
    """Elimina una categoría controlando ProtectedError si tiene productos."""
    categoria = get_object_or_404(Categoria, pk=pk)
    nombre = categoria.nombre
    try:
        categoria.delete()
    except ProtectedError:
        messages.error(
            request,
            f'No se puede eliminar "{nombre}" porque tiene productos asociados. Puedes desactivarla.',
        )
    else:
        messages.success(request, f'Categoría "{nombre}" eliminada correctamente.')
    return redirect('catalogo:categorias_lista')


# ==================== PRODUCTOS (Admin CRUD / Empleado Stock) ====================

@rol_requerido(Usuario.ROL_ADMIN, Usuario.ROL_EMPLEADO)
def productos_lista(request):
    """Listado de productos en el panel para Admin y Empleado."""
    productos = Producto.objects.select_related('categoria').all()
    return render(
        request,
        'catalogo/productos_lista.html',
        {'productos': productos},
    )


@rol_requerido(Usuario.ROL_ADMIN)
def producto_crear(request):
    """Creación de producto con subida y validación de imagen."""
    categorias = Categoria.objects.filter(is_active=True)

    if request.method == 'POST':
        datos = {
            'categoria_id': (request.POST.get('categoria') or '').strip(),
            'nombre': (request.POST.get('nombre') or '').strip(),
            'descripcion': (request.POST.get('descripcion') or '').strip(),
            'precio': (request.POST.get('precio') or '').strip(),
            'stock': (request.POST.get('stock') or '').strip(),
            'is_active': request.POST.get('is_active') == 'on',
        }
        errores = {}

        categoria = None
        if not datos['categoria_id'].isdigit():
            errores['categoria'] = 'Selecciona una categoría válida.'
        else:
            categoria = Categoria.objects.filter(pk=int(datos['categoria_id']), is_active=True).first()
            if not categoria:
                errores['categoria'] = 'La categoría seleccionada no existe o está inactiva.'

        if not (2 <= len(datos['nombre']) <= 120):
            errores['nombre'] = 'El nombre debe tener entre 2 y 120 caracteres.'

        if len(datos['descripcion']) < 5:
            errores['descripcion'] = 'La descripción debe tener al menos 5 caracteres.'

        precio_dec = _parsear_decimal_no_negativo(datos['precio'])
        if precio_dec is None:
            errores['precio'] = 'Ingresa un precio válido mayor o igual a 0.'

        if not datos['stock'].isdigit():
            errores['stock'] = 'El stock debe ser un número entero mayor o igual a 0.'
            stock_int = None
        else:
            stock_int = int(datos['stock'])

        imagen = request.FILES.get('imagen')
        error_img = _validar_imagen_subida(imagen)
        if error_img:
            errores['imagen'] = error_img

        if errores:
            messages.error(request, 'No se pudo guardar el producto. Revisa los campos marcados.')
            return render(
                request,
                'catalogo/producto_form.html',
                {
                    'accion': 'Crear',
                    'categorias': categorias,
                    'datos': datos,
                    'errores': errores,
                },
                status=400,
            )

        Producto.objects.create(
            categoria=categoria,
            nombre=datos['nombre'],
            descripcion=datos['descripcion'],
            precio=precio_dec,
            stock=stock_int,
            imagen=imagen,
            is_active=datos['is_active'],
        )
        messages.success(request, f'Producto "{datos["nombre"]}" creado correctamente.')
        return redirect('catalogo:productos_lista')

    return render(
        request,
        'catalogo/producto_form.html',
        {
            'accion': 'Crear',
            'categorias': categorias,
            'datos': {'is_active': True, 'stock': '0'},
            'errores': {},
        },
    )


@rol_requerido(Usuario.ROL_ADMIN, Usuario.ROL_EMPLEADO)
def producto_editar(request, pk):
    """Edición de producto: Admin edita todo; Empleado actualiza stock y disponibilidad."""
    producto = get_object_or_404(Producto, pk=pk)
    es_admin = request.user.rol == Usuario.ROL_ADMIN
    categorias = Categoria.objects.filter(is_active=True)

    if request.method == 'POST':
        errores = {}
        if not es_admin:
            stock_str = (request.POST.get('stock') or '').strip()
            is_active = request.POST.get('is_active') == 'on'
            if not stock_str.isdigit():
                errores['stock'] = 'El stock debe ser un número entero mayor o igual a 0.'
                messages.error(request, 'Corrige el valor de stock.')
                return render(
                    request,
                    'catalogo/producto_form.html',
                    {
                        'accion': 'Actualizar stock',
                        'producto': producto,
                        'categorias': categorias,
                        'solo_stock': True,
                        'datos': {'stock': stock_str, 'is_active': is_active},
                        'errores': errores,
                    },
                    status=400,
                )

            producto.stock = int(stock_str)
            producto.is_active = is_active
            producto.save(update_fields=['stock', 'is_active'])
            messages.success(request, f'Disponibilidad de "{producto.nombre}" actualizada.')
            return redirect('catalogo:productos_lista')

        datos = {
            'categoria_id': (request.POST.get('categoria') or '').strip(),
            'nombre': (request.POST.get('nombre') or '').strip(),
            'descripcion': (request.POST.get('descripcion') or '').strip(),
            'precio': (request.POST.get('precio') or '').strip(),
            'stock': (request.POST.get('stock') or '').strip(),
            'is_active': request.POST.get('is_active') == 'on',
        }

        categoria = None
        if not datos['categoria_id'].isdigit():
            errores['categoria'] = 'Selecciona una categoría válida.'
        else:
            categoria = Categoria.objects.filter(pk=int(datos['categoria_id'])).first()
            if not categoria:
                errores['categoria'] = 'La categoría seleccionada no existe.'

        if not (2 <= len(datos['nombre']) <= 120):
            errores['nombre'] = 'El nombre debe tener entre 2 y 120 caracteres.'

        if len(datos['descripcion']) < 5:
            errores['descripcion'] = 'La descripción debe tener al menos 5 caracteres.'

        precio_dec = _parsear_decimal_no_negativo(datos['precio'])
        if precio_dec is None:
            errores['precio'] = 'Ingresa un precio válido mayor o igual a 0.'

        if not datos['stock'].isdigit():
            errores['stock'] = 'El stock debe ser un número entero mayor o igual a 0.'
            stock_int = None
        else:
            stock_int = int(datos['stock'])

        imagen = request.FILES.get('imagen')
        error_img = _validar_imagen_subida(imagen)
        if error_img:
            errores['imagen'] = error_img

        if errores:
            messages.error(request, 'No se pudo actualizar el producto. Revisa los errores.')
            return render(
                request,
                'catalogo/producto_form.html',
                {
                    'accion': 'Editar',
                    'producto': producto,
                    'categorias': categorias,
                    'solo_stock': False,
                    'datos': datos,
                    'errores': errores,
                },
                status=400,
            )

        producto.categoria = categoria
        producto.nombre = datos['nombre']
        producto.descripcion = datos['descripcion']
        producto.precio = precio_dec
        producto.stock = stock_int
        producto.is_active = datos['is_active']
        if imagen:
            producto.imagen = imagen
        producto.save()
        messages.success(request, f'Producto "{producto.nombre}" actualizado correctamente.')
        return redirect('catalogo:productos_lista')

    datos = {
        'categoria_id': str(producto.categoria_id),
        'nombre': producto.nombre,
        'descripcion': producto.descripcion,
        'precio': str(producto.precio),
        'stock': str(producto.stock),
        'is_active': producto.is_active,
    }
    return render(
        request,
        'catalogo/producto_form.html',
        {
            'accion': 'Editar' if es_admin else 'Actualizar stock',
            'producto': producto,
            'categorias': categorias,
            'solo_stock': not es_admin,
            'datos': datos,
            'errores': {},
        },
    )


@rol_requerido(Usuario.ROL_ADMIN)
@require_POST
def producto_eliminar(request, pk):
    """Elimina un producto controlando ProtectedError."""
    producto = get_object_or_404(Producto, pk=pk)
    nombre = producto.nombre
    try:
        producto.delete()
    except ProtectedError:
        messages.error(
            request,
            f'No se puede eliminar "{nombre}" porque tiene historial asociado. Puedes desactivarlo.',
        )
    else:
        messages.success(request, f'Producto "{nombre}" eliminado correctamente.')
    return redirect('catalogo:productos_lista')


# ==================== SERVICIOS (Admin CRUD / Empleado Disponibilidad) ====================

@rol_requerido(Usuario.ROL_ADMIN, Usuario.ROL_EMPLEADO)
def servicios_lista(request):
    """Listado de servicios técnicos en el panel para Admin y Empleado."""
    servicios = Servicio.objects.all()
    return render(
        request,
        'catalogo/servicios_lista.html',
        {'servicios': servicios},
    )


@rol_requerido(Usuario.ROL_ADMIN)
def servicio_crear(request):
    """Creación de un nuevo servicio técnico con validación de imagen."""
    if request.method == 'POST':
        datos = {
            'nombre': (request.POST.get('nombre') or '').strip(),
            'descripcion': (request.POST.get('descripcion') or '').strip(),
            'tarifa': (request.POST.get('tarifa') or '').strip(),
            'duracion_estimada': (request.POST.get('duracion_estimada') or '').strip(),
            'is_active': request.POST.get('is_active') == 'on',
        }
        errores = {}

        if not (2 <= len(datos['nombre']) <= 120):
            errores['nombre'] = 'El nombre debe tener entre 2 y 120 caracteres.'

        if len(datos['descripcion']) < 5:
            errores['descripcion'] = 'La descripción debe tener al menos 5 caracteres.'

        tarifa_dec = _parsear_decimal_no_negativo(datos['tarifa'])
        if tarifa_dec is None:
            errores['tarifa'] = 'Ingresa una tarifa válida mayor o igual a 0.'

        if not (2 <= len(datos['duracion_estimada']) <= 50):
            errores['duracion_estimada'] = 'La duración estimada debe tener entre 2 y 50 caracteres.'

        imagen = request.FILES.get('imagen')
        error_img = _validar_imagen_subida(imagen)
        if error_img:
            errores['imagen'] = error_img

        if errores:
            messages.error(request, 'No se pudo guardar el servicio. Revisa los campos marcados.')
            return render(
                request,
                'catalogo/servicio_form.html',
                {'accion': 'Crear', 'datos': datos, 'errores': errores},
                status=400,
            )

        Servicio.objects.create(
            nombre=datos['nombre'],
            descripcion=datos['descripcion'],
            tarifa=tarifa_dec,
            duracion_estimada=datos['duracion_estimada'],
            imagen=imagen,
            is_active=datos['is_active'],
        )
        messages.success(request, f'Servicio "{datos["nombre"]}" creado correctamente.')
        return redirect('catalogo:servicios_lista')

    return render(
        request,
        'catalogo/servicio_form.html',
        {'accion': 'Crear', 'datos': {'is_active': True}, 'errores': {}},
    )


@rol_requerido(Usuario.ROL_ADMIN, Usuario.ROL_EMPLEADO)
def servicio_editar(request, pk):
    """Edición de servicio: Admin edita todo; Empleado actualiza disponibilidad."""
    servicio = get_object_or_404(Servicio, pk=pk)
    es_admin = request.user.rol == Usuario.ROL_ADMIN

    if request.method == 'POST':
        if not es_admin:
            servicio.is_active = request.POST.get('is_active') == 'on'
            servicio.save(update_fields=['is_active'])
            messages.success(request, f'Disponibilidad de "{servicio.nombre}" actualizada.')
            return redirect('catalogo:servicios_lista')

        datos = {
            'nombre': (request.POST.get('nombre') or '').strip(),
            'descripcion': (request.POST.get('descripcion') or '').strip(),
            'tarifa': (request.POST.get('tarifa') or '').strip(),
            'duracion_estimada': (request.POST.get('duracion_estimada') or '').strip(),
            'is_active': request.POST.get('is_active') == 'on',
        }
        errores = {}

        if not (2 <= len(datos['nombre']) <= 120):
            errores['nombre'] = 'El nombre debe tener entre 2 y 120 caracteres.'

        if len(datos['descripcion']) < 5:
            errores['descripcion'] = 'La descripción debe tener al menos 5 caracteres.'

        tarifa_dec = _parsear_decimal_no_negativo(datos['tarifa'])
        if tarifa_dec is None:
            errores['tarifa'] = 'Ingresa una tarifa válida mayor o igual a 0.'

        if not (2 <= len(datos['duracion_estimada']) <= 50):
            errores['duracion_estimada'] = 'La duración estimada debe tener entre 2 y 50 caracteres.'

        imagen = request.FILES.get('imagen')
        error_img = _validar_imagen_subida(imagen)
        if error_img:
            errores['imagen'] = error_img

        if errores:
            messages.error(request, 'No se pudo actualizar el servicio. Revisa los errores.')
            return render(
                request,
                'catalogo/servicio_form.html',
                {
                    'accion': 'Editar',
                    'servicio': servicio,
                    'solo_disponibilidad': False,
                    'datos': datos,
                    'errores': errores,
                },
                status=400,
            )

        servicio.nombre = datos['nombre']
        servicio.descripcion = datos['descripcion']
        servicio.tarifa = tarifa_dec
        servicio.duracion_estimada = datos['duracion_estimada']
        servicio.is_active = datos['is_active']
        if imagen:
            servicio.imagen = imagen
        servicio.save()
        messages.success(request, f'Servicio "{servicio.nombre}" actualizado correctamente.')
        return redirect('catalogo:servicios_lista')

    datos = {
        'nombre': servicio.nombre,
        'descripcion': servicio.descripcion,
        'tarifa': str(servicio.tarifa),
        'duracion_estimada': servicio.duracion_estimada,
        'is_active': servicio.is_active,
    }
    return render(
        request,
        'catalogo/servicio_form.html',
        {
            'accion': 'Editar' if es_admin else 'Actualizar disponibilidad',
            'servicio': servicio,
            'solo_disponibilidad': not es_admin,
            'datos': datos,
            'errores': {},
        },
    )


@rol_requerido(Usuario.ROL_ADMIN)
@require_POST
def servicio_eliminar(request, pk):
    """Elimina un servicio técnico."""
    servicio = get_object_or_404(Servicio, pk=pk)
    nombre = servicio.nombre
    try:
        servicio.delete()
    except ProtectedError:
        messages.error(
            request,
            f'No se puede eliminar "{nombre}" porque tiene historial asociado. Puedes desactivarlo.',
        )
    else:
        messages.success(request, f'Servicio "{nombre}" eliminado correctamente.')
    return redirect('catalogo:servicios_lista')
