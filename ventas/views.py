import json
import re
import secrets
from collections import defaultdict
from decimal import Decimal

from django.contrib import messages
from django.db import transaction
from django.db.models import Count, Sum
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from catalogo.models import Producto, Servicio
from core.i18n import obtener_idioma, traducir
from core.models import MensajeContacto
from usuarios.decorators import rol_requerido
from usuarios.models import Usuario

from .models import DetallePedido, Pedido

REGEX_TELEFONO = re.compile(r'^[0-9]{7,12}$')


class ErrorPedidoTransaccion(Exception):
    """Excepción controlada para abortar y revertir transacciones de pedidos."""


def _generar_referencia_pago():
    """Genera un código de transacción único estilo NovaPay (NT-PAY-YYYYXXXX)."""
    anio = timezone.localtime().year
    for _ in range(10):
        candidato = f'NT-PAY-{anio}{secrets.token_hex(2).upper()}'
        if not Pedido.objects.filter(referencia_pago=candidato).exists():
            return candidato
    return f'NT-PAY-{anio}{secrets.token_hex(4).upper()}'


def _devolver_stock_pedido(pedido):
    """Devuelve al inventario las unidades de productos de un pedido."""
    detalles_producto = pedido.detalles.filter(
        tipo_item=DetallePedido.TIPO_PRODUCTO,
        producto__isnull=False,
    )
    for detalle in detalles_producto:
        producto = Producto.objects.select_for_update().filter(pk=detalle.producto_id).first()
        if producto is not None:
            producto.stock += detalle.cantidad
            producto.save(update_fields=['stock'])


@require_POST
def api_crear_pedido(request):
    """Registra de forma atómica un pedido con sus detalles y descuenta el stock."""
    if not request.user.is_authenticated:
        return JsonResponse(
            {'ok': False, 'mensaje': 'Debes iniciar sesión para confirmar tu compra.'},
            status=401,
        )

    try:
        payload = json.loads(request.body.decode('utf-8') or '{}')
    except (ValueError, UnicodeDecodeError):
        return JsonResponse({'ok': False, 'mensaje': 'Datos JSON inválidos.'}, status=400)

    direccion_entrega = (payload.get('direccion_entrega') or '').strip()
    observaciones = (payload.get('observaciones') or '').strip()
    metodo_pago = (payload.get('metodo_pago') or Pedido.METODO_TARJETA).strip()
    escenario_pago = (payload.get('escenario_pago') or Pedido.PAGO_APROBADO).strip()
    items_raw = payload.get('items')

    metodos_validos = {Pedido.METODO_TARJETA, Pedido.METODO_PSE, Pedido.METODO_NEQUI}
    escenarios_validos = {Pedido.PAGO_APROBADO, Pedido.PAGO_PENDIENTE, 'rechazado'}

    if metodo_pago not in metodos_validos:
        return JsonResponse({'ok': False, 'mensaje': 'Método de pago no válido.'}, status=400)

    if escenario_pago not in escenarios_validos:
        return JsonResponse({'ok': False, 'mensaje': 'Escenario de pago no válido.'}, status=400)

    if escenario_pago == 'rechazado':
        return JsonResponse(
            {
                'ok': False,
                'codigo': 'NP-402',
                'escenario': 'rechazado',
                'mensaje': 'Pago rechazado por fondos insuficientes (NovaPay Sandbox).',
            },
            status=402,
        )

    if not (5 <= len(direccion_entrega) <= 150):
        return JsonResponse(
            {'ok': False, 'mensaje': 'La dirección de entrega debe tener entre 5 y 150 caracteres.'},
            status=400,
        )

    if len(observaciones) > 500:
        return JsonResponse(
            {'ok': False, 'mensaje': 'Las observaciones no pueden superar 500 caracteres.'},
            status=400,
        )

    if not isinstance(items_raw, list) or len(items_raw) == 0:
        return JsonResponse(
            {'ok': False, 'mensaje': 'El carrito está vacío. Agrega al menos un ítem.'},
            status=400,
        )

    cantidades_agrupadas = defaultdict(int)
    for item in items_raw:
        if not isinstance(item, dict):
            return JsonResponse({'ok': False, 'mensaje': 'Formato de ítem inválido.'}, status=400)
        tipo = item.get('tipo')
        if tipo not in (DetallePedido.TIPO_PRODUCTO, DetallePedido.TIPO_SERVICIO):
            return JsonResponse({'ok': False, 'mensaje': 'Tipo de ítem no válido.'}, status=400)
        try:
            item_id = int(item.get('id'))
            cantidad = int(item.get('cantidad'))
        except (TypeError, ValueError):
            return JsonResponse({'ok': False, 'mensaje': 'Identificador o cantidad inválidos.'}, status=400)
        if item_id <= 0 or cantidad <= 0:
            return JsonResponse({'ok': False, 'mensaje': 'Las cantidades deben ser mayores a 0.'}, status=400)
        cantidades_agrupadas[(tipo, item_id)] += cantidad

    try:
        referencia_pago = _generar_referencia_pago()
        with transaction.atomic():
            pedido = Pedido.objects.create(
                cliente=request.user,
                estado=Pedido.ESTADO_PENDIENTE,
                metodo_pago=metodo_pago,
                estado_pago=escenario_pago,
                referencia_pago=referencia_pago,
                direccion_entrega=direccion_entrega,
                observaciones=observaciones,
                total=Decimal('0.00'),
            )
            total_pedido = Decimal('0.00')

            for (tipo, item_id), cantidad in cantidades_agrupadas.items():
                if tipo == DetallePedido.TIPO_PRODUCTO:
                    producto = (
                        Producto.objects.select_for_update()
                        .filter(pk=item_id, is_active=True)
                        .first()
                    )
                    if producto is None:
                        raise ErrorPedidoTransaccion('Uno de los productos seleccionados ya no está disponible.')
                    if producto.stock < cantidad:
                        raise ErrorPedidoTransaccion(
                            f'Stock insuficiente para {producto.nombre} (disponible: {producto.stock}).'
                        )
                    producto.stock -= cantidad
                    producto.save(update_fields=['stock'])

                    subtotal = producto.precio * cantidad
                    DetallePedido.objects.create(
                        pedido=pedido,
                        tipo_item=DetallePedido.TIPO_PRODUCTO,
                        producto=producto,
                        nombre_item_snapshot=producto.nombre,
                        cantidad=cantidad,
                        precio_unitario=producto.precio,
                        subtotal=subtotal,
                    )
                else:
                    servicio = Servicio.objects.filter(pk=item_id, is_active=True).first()
                    if servicio is None:
                        raise ErrorPedidoTransaccion('Uno de los servicios seleccionados ya no está disponible.')

                    subtotal = servicio.tarifa * cantidad
                    DetallePedido.objects.create(
                        pedido=pedido,
                        tipo_item=DetallePedido.TIPO_SERVICIO,
                        servicio=servicio,
                        nombre_item_snapshot=servicio.nombre,
                        cantidad=cantidad,
                        precio_unitario=servicio.tarifa,
                        subtotal=subtotal,
                    )

                total_pedido += subtotal

            pedido.total = total_pedido
            pedido.save(update_fields=['total'])

    except ErrorPedidoTransaccion as exc:
        return JsonResponse({'ok': False, 'mensaje': str(exc)}, status=400)

    return JsonResponse(
        {
            'ok': True,
            'pedido_id': pedido.id,
            'referencia_pago': pedido.referencia_pago,
            'metodo_pago': pedido.metodo_pago,
            'metodo_pago_label': pedido.get_metodo_pago_display(),
            'estado_pago': pedido.estado_pago,
            'estado_pago_label': pedido.get_estado_pago_display(),
            'total': str(pedido.total),
            'fecha_hora': timezone.localtime(pedido.fecha_pedido).strftime('%d/%m/%Y %H:%M'),
            'direccion_entrega': pedido.direccion_entrega,
            'mensaje': f'Pedido #{pedido.id} registrado exitosamente.',
        },
        status=201,
    )


@rol_requerido(Usuario.ROL_ADMIN)
def dashboard_admin(request):
    """Dashboard ejecutivo con 4 KPIs y datos para gráficos Chart.js."""
    ingresos_totales = (
        Pedido.objects.exclude(estado=Pedido.ESTADO_CANCELADO).aggregate(total=Sum('total'))['total']
        or Decimal('0.00')
    )
    total_pedidos = Pedido.objects.count()
    productos_activos = Producto.objects.filter(is_active=True).count()
    servicios_activos = Servicio.objects.filter(is_active=True).count()
    catalogo_activo = productos_activos + servicios_activos
    total_clientes = Usuario.objects.filter(rol=Usuario.ROL_CLIENTE, is_active=True).count()

    conteo_por_estado = {
        row['estado']: row['cantidad']
        for row in Pedido.objects.values('estado').annotate(cantidad=Count('id'))
    }
    chart_estados = {
        'labels': ['Pendiente', 'En proceso', 'Entregado', 'Cancelado'],
        'values': [
            conteo_por_estado.get(Pedido.ESTADO_PENDIENTE, 0),
            conteo_por_estado.get(Pedido.ESTADO_EN_PROCESO, 0),
            conteo_por_estado.get(Pedido.ESTADO_ENTREGADO, 0),
            conteo_por_estado.get(Pedido.ESTADO_CANCELADO, 0),
        ],
    }

    top_items_qs = (
        DetallePedido.objects.exclude(pedido__estado=Pedido.ESTADO_CANCELADO)
        .values('nombre_item_snapshot')
        .annotate(unidades=Sum('cantidad'))
        .order_by('-unidades')[:6]
    )
    chart_top_items = {
        'labels': [item['nombre_item_snapshot'] for item in top_items_qs],
        'values': [int(item['unidades']) for item in top_items_qs],
    }

    ultimos_pedidos = Pedido.objects.select_related('cliente').prefetch_related('detalles')[:5]
    mensajes_recientes = MensajeContacto.objects.all()[:5]
    mensajes_no_leidos = MensajeContacto.objects.filter(leido=False).count()

    return render(
        request,
        'ventas/dashboard_admin.html',
        {
            'ingresos_totales': ingresos_totales,
            'total_pedidos': total_pedidos,
            'productos_activos': productos_activos,
            'servicios_activos': servicios_activos,
            'catalogo_activo': catalogo_activo,
            'total_clientes': total_clientes,
            'chart_estados': chart_estados,
            'chart_top_items': chart_top_items,
            'ultimos_pedidos': ultimos_pedidos,
            'mensajes_recientes': mensajes_recientes,
            'mensajes_no_leidos': mensajes_no_leidos,
        },
    )


@rol_requerido(Usuario.ROL_ADMIN)
def gestion_ventas(request):
    """Gestión completa de ventas con filtro por estado y detalle de pedidos."""
    estado_filtro = (request.GET.get('estado') or '').strip()
    estados_validos = {
        Pedido.ESTADO_PENDIENTE,
        Pedido.ESTADO_EN_PROCESO,
        Pedido.ESTADO_ENTREGADO,
        Pedido.ESTADO_CANCELADO,
    }

    pedidos = Pedido.objects.select_related('cliente').prefetch_related('detalles').all()
    if estado_filtro in estados_validos:
        pedidos = pedidos.filter(estado=estado_filtro)
    else:
        estado_filtro = ''

    return render(
        request,
        'ventas/gestion_ventas.html',
        {
            'pedidos': pedidos,
            'estado_filtro': estado_filtro,
            'estados_choices': Pedido.ESTADO_CHOICES,
        },
    )


@rol_requerido(Usuario.ROL_ADMIN, Usuario.ROL_EMPLEADO)
@require_POST
def cambiar_estado_pedido(request, pk):
    """Actualiza el estado de un pedido con manejo atómico de devolución de stock."""
    es_admin = request.user.rol == Usuario.ROL_ADMIN
    ruta_retorno = 'ventas:gestion_ventas' if es_admin else 'ventas:dashboard_empleado'

    nuevo_estado = (request.POST.get('estado') or '').strip()
    estados_admin = {
        Pedido.ESTADO_PENDIENTE,
        Pedido.ESTADO_EN_PROCESO,
        Pedido.ESTADO_ENTREGADO,
        Pedido.ESTADO_CANCELADO,
    }
    estados_empleado = {
        Pedido.ESTADO_PENDIENTE,
        Pedido.ESTADO_EN_PROCESO,
        Pedido.ESTADO_ENTREGADO,
    }

    estados_permitidos = estados_admin if es_admin else estados_empleado
    if nuevo_estado not in estados_permitidos:
        messages.error(request, 'No tienes permiso o el estado seleccionado no es válido.')
        return redirect(ruta_retorno)

    try:
        with transaction.atomic():
            pedido = get_object_or_404(Pedido.objects.select_for_update(), pk=pk)
            estado_anterior = pedido.estado

            if not es_admin and estado_anterior == Pedido.ESTADO_CANCELADO:
                raise ErrorPedidoTransaccion('Un pedido cancelado solo puede ser gestionado por un administrador.')

            if estado_anterior == nuevo_estado:
                messages.info(request, f'El pedido #{pedido.pk} ya se encontraba en ese estado.')
                return redirect(ruta_retorno)

            if estado_anterior != Pedido.ESTADO_CANCELADO and nuevo_estado == Pedido.ESTADO_CANCELADO:
                _devolver_stock_pedido(pedido)
            elif estado_anterior == Pedido.ESTADO_CANCELADO and nuevo_estado != Pedido.ESTADO_CANCELADO:
                detalles_prod = pedido.detalles.filter(
                    tipo_item=DetallePedido.TIPO_PRODUCTO,
                    producto__isnull=False,
                )
                for detalle in detalles_prod:
                    producto = Producto.objects.select_for_update().filter(pk=detalle.producto_id).first()
                    if producto is None or producto.stock < detalle.cantidad:
                        raise ErrorPedidoTransaccion(
                            f'No hay stock suficiente de "{detalle.nombre_item_snapshot}" para reactivar el pedido.'
                        )
                    producto.stock -= detalle.cantidad
                    producto.save(update_fields=['stock'])

            pedido.estado = nuevo_estado
            pedido.save(update_fields=['estado'])

    except ErrorPedidoTransaccion as exc:
        messages.error(request, str(exc))
        return redirect(ruta_retorno)

    messages.success(
        request,
        f'Estado del pedido #{pedido.pk} actualizado a "{pedido.get_estado_display()}".',
    )
    return redirect(ruta_retorno)


@rol_requerido(Usuario.ROL_ADMIN)
@require_POST
def eliminar_pedido(request, pk):
    """Elimina un pedido devolviendo stock si no había sido cancelado previamente."""
    with transaction.atomic():
        pedido = get_object_or_404(Pedido.objects.select_for_update(), pk=pk)
        numero = pedido.pk
        if pedido.estado != Pedido.ESTADO_CANCELADO:
            _devolver_stock_pedido(pedido)
        pedido.delete()

    messages.success(request, f'Pedido #{numero} eliminado correctamente.')
    return redirect('ventas:gestion_ventas')


@rol_requerido(Usuario.ROL_EMPLEADO)
def dashboard_empleado(request):
    """Dashboard operativo de empleado con KPIs, alertas de stock bajo y soporte."""
    pedidos_pendientes = Pedido.objects.filter(estado=Pedido.ESTADO_PENDIENTE).count()
    pedidos_en_proceso = Pedido.objects.filter(estado=Pedido.ESTADO_EN_PROCESO).count()
    servicios_por_atender = DetallePedido.objects.filter(
        tipo_item=DetallePedido.TIPO_SERVICIO,
        pedido__estado__in=[Pedido.ESTADO_PENDIENTE, Pedido.ESTADO_EN_PROCESO],
    ).count()

    productos_stock_bajo_qs = Producto.objects.filter(
        is_active=True,
        stock__lte=5,
    ).select_related('categoria').order_by('stock', 'nombre')
    total_stock_bajo = productos_stock_bajo_qs.count()
    productos_stock_bajo = productos_stock_bajo_qs[:6]

    mensajes_recientes = MensajeContacto.objects.all()[:6]
    mensajes_no_leidos = MensajeContacto.objects.filter(leido=False).count()

    pedidos = Pedido.objects.select_related('cliente').prefetch_related('detalles').all()
    estados_empleado = [
        (Pedido.ESTADO_PENDIENTE, 'Pendiente'),
        (Pedido.ESTADO_EN_PROCESO, 'En proceso'),
        (Pedido.ESTADO_ENTREGADO, 'Entregado'),
    ]

    return render(
        request,
        'ventas/dashboard_empleado.html',
        {
            'pedidos_pendientes': pedidos_pendientes,
            'pedidos_en_proceso': pedidos_en_proceso,
            'servicios_por_atender': servicios_por_atender,
            'total_stock_bajo': total_stock_bajo,
            'productos_stock_bajo': productos_stock_bajo,
            'mensajes_recientes': mensajes_recientes,
            'mensajes_no_leidos': mensajes_no_leidos,
            'pedidos': pedidos,
            'estados_empleado': estados_empleado,
        },
    )


@rol_requerido(Usuario.ROL_ADMIN, Usuario.ROL_EMPLEADO)
@require_POST
def marcar_mensaje_leido(request, pk):
    """Marca un mensaje de contacto como atendido desde los paneles Admin o Empleado."""
    mensaje = get_object_or_404(MensajeContacto, pk=pk)
    if not mensaje.leido:
        mensaje.leido = True
        mensaje.save(update_fields=['leido'])
    idioma = obtener_idioma(request)
    messages.success(request, traducir('msg_leido_ok', idioma))
    if request.user.rol == Usuario.ROL_ADMIN:
        return redirect('ventas:dashboard_admin')
    return redirect('ventas:dashboard_empleado')


@rol_requerido(Usuario.ROL_CLIENTE)
def dashboard_cliente(request):
    """Dashboard personal del cliente con resumen de compras, tracking, perfil e historial."""
    pedidos = Pedido.objects.filter(cliente=request.user).prefetch_related('detalles')
    total_compras = pedidos.count()
    total_gastado = (
        pedidos.exclude(estado=Pedido.ESTADO_CANCELADO).aggregate(total=Sum('total'))['total']
        or Decimal('0.00')
    )
    pedidos_activos = pedidos.filter(
        estado__in=[Pedido.ESTADO_PENDIENTE, Pedido.ESTADO_EN_PROCESO]
    ).count()
    ultimo_pedido = pedidos.first()

    return render(
        request,
        'ventas/dashboard_cliente.html',
        {
            'pedidos': pedidos,
            'ultimo_pedido': ultimo_pedido,
            'total_compras': total_compras,
            'total_gastado': total_gastado,
            'pedidos_activos': pedidos_activos,
        },
    )


@rol_requerido(Usuario.ROL_CLIENTE)
@require_POST
def actualizar_perfil_cliente(request):
    """Permite al cliente actualizar su teléfono y dirección personal."""
    telefono = (request.POST.get('telefono') or '').strip()
    direccion = (request.POST.get('direccion') or '').strip()

    if not REGEX_TELEFONO.match(telefono):
        messages.error(request, 'El teléfono debe contener entre 7 y 12 dígitos numéricos.')
        return redirect('ventas:dashboard_cliente')

    if not (5 <= len(direccion) <= 50):
        messages.error(request, 'La dirección debe tener entre 5 y 50 caracteres.')
        return redirect('ventas:dashboard_cliente')

    request.user.telefono = telefono
    request.user.direccion = direccion
    request.user.save(update_fields=['telefono', 'direccion'])

    messages.success(request, 'Tus datos de contacto se actualizaron correctamente.')
    return redirect('ventas:dashboard_cliente')
