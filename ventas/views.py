import json
import re
import secrets
from collections import defaultdict
from datetime import date
from decimal import Decimal

from django.contrib import messages
from django.core.exceptions import ValidationError
from django.core.validators import validate_email
from django.db import transaction
from django.db.models import Count, Q, Sum
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_GET, require_POST

from catalogo.models import Producto, Servicio
from core.i18n import obtener_idioma, traducir
from core.models import MensajeContacto
from usuarios.decorators import rol_requerido
from usuarios.models import Usuario

from .models import CitaServicio, DetallePedido, Pedido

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


def _generar_codigo_cita():
    """Genera un código único de cita técnica (NT-CITA-YYYYXXXX)."""
    anio = timezone.localtime().year
    for _ in range(10):
        candidato = f'NT-CITA-{anio}{secrets.token_hex(2).upper()}'
        if not CitaServicio.objects.filter(codigo_cita=candidato).exists():
            return candidato
    return f'NT-CITA-{anio}{secrets.token_hex(4).upper()}'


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
    citas_servicios = CitaServicio.objects.select_related('servicio', 'cliente').all()[:12]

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
            'citas_servicios': citas_servicios,
            'estados_cita': CitaServicio.ESTADO_CHOICES,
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
    citas_servicios = CitaServicio.objects.select_related('servicio', 'cliente').all()[:12]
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
            'citas_servicios': citas_servicios,
            'estados_cita': CitaServicio.ESTADO_CHOICES,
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
    citas = (
        CitaServicio.objects.filter(
            Q(cliente=request.user) | Q(correo_cliente__iexact=request.user.email)
        )
        .select_related('servicio')
        .order_by('-fecha_cita', '-created_at')
    )

    return render(
        request,
        'ventas/dashboard_cliente.html',
        {
            'pedidos': pedidos,
            'ultimo_pedido': ultimo_pedido,
            'total_compras': total_compras,
            'total_gastado': total_gastado,
            'pedidos_activos': pedidos_activos,
            'citas': citas,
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


@require_GET
def api_citas_disponibilidad(request):
    """Retorna los días bloqueados en el calendario de citas para un mes YYYY-MM."""
    hoy_local = timezone.localdate()
    mes_param = (request.GET.get('mes') or '').strip()

    if mes_param:
        match = re.match(r'^(\d{4})-(\d{2})$', mes_param)
        if not match:
            return JsonResponse({'ok': False, 'mensaje': 'Formato de mes inválido (use YYYY-MM).'}, status=400)
        anio = int(match.group(1))
        mes = int(match.group(2))
        if not (2020 <= anio <= 2100 and 1 <= mes <= 12):
            return JsonResponse({'ok': False, 'mensaje': 'Mes fuera de rango válido.'}, status=400)
    else:
        anio = hoy_local.year
        mes = hoy_local.month

    conteo_dias = (
        CitaServicio.objects.filter(
            fecha_cita__year=anio,
            fecha_cita__month=mes,
            estado__in=CitaServicio.ESTADOS_QUE_BLOQUEAN,
        )
        .values('fecha_cita')
        .annotate(cantidad=Count('id'))
    )
    dias_bloqueados = sorted(
        fila['fecha_cita'].isoformat()
        for fila in conteo_dias
        if fila['cantidad'] >= CitaServicio.CUPO_CITAS_POR_DIA
    )

    return JsonResponse(
        {
            'ok': True,
            'mes': f'{anio:04d}-{mes:02d}',
            'hoy': hoy_local.isoformat(),
            'cupo_diario': CitaServicio.CUPO_CITAS_POR_DIA,
            'dias_bloqueados': dias_bloqueados,
            'direccion_tienda': CitaServicio.DIRECCION_TIENDA_FISICA,
        }
    )


@require_POST
def api_citas_agendar(request):
    """Registra una cita técnica validando datos, modalidad y disponibilidad diaria atómica."""
    try:
        payload = json.loads(request.body.decode('utf-8') or '{}')
    except (ValueError, UnicodeDecodeError):
        return JsonResponse({'ok': False, 'mensaje': 'Datos JSON inválidos.'}, status=400)

    try:
        servicio_id = int(payload.get('servicio_id'))
    except (TypeError, ValueError):
        return JsonResponse({'ok': False, 'mensaje': 'Servicio seleccionado no válido.'}, status=400)

    servicio = Servicio.objects.filter(pk=servicio_id, is_active=True).first()
    if servicio is None:
        return JsonResponse({'ok': False, 'mensaje': 'El servicio seleccionado ya no está disponible.'}, status=404)

    nombre_cliente = (payload.get('nombre_cliente') or '').strip()
    correo_cliente = (payload.get('correo_cliente') or '').strip()
    telefono_cliente = (payload.get('telefono_cliente') or '').strip()
    modalidad = (payload.get('modalidad') or '').strip()
    direccion_raw = (payload.get('direccion') or '').strip()
    fecha_raw = (payload.get('fecha_cita') or '').strip()
    observaciones = (payload.get('observaciones') or '').strip()
    metodo_pago = (payload.get('metodo_pago') or Pedido.METODO_TARJETA).strip()
    escenario_pago = (payload.get('escenario_pago') or Pedido.PAGO_APROBADO).strip()

    metodos_validos = {Pedido.METODO_TARJETA, Pedido.METODO_PSE, Pedido.METODO_NEQUI}
    escenarios_validos = {Pedido.PAGO_APROBADO, Pedido.PAGO_PENDIENTE, 'rechazado'}
    if metodo_pago not in metodos_validos:
        return JsonResponse({'ok': False, 'mensaje': 'Método de pago no válido.'}, status=400)
    if escenario_pago not in escenarios_validos:
        return JsonResponse({'ok': False, 'mensaje': 'Escenario de pago no válido.'}, status=400)

    if not (2 <= len(nombre_cliente) <= 80):
        return JsonResponse({'ok': False, 'mensaje': 'El nombre completo debe tener entre 2 y 80 caracteres.'}, status=400)

    if not (6 <= len(correo_cliente) <= 80):
        return JsonResponse({'ok': False, 'mensaje': 'El correo debe tener entre 6 y 80 caracteres.'}, status=400)
    try:
        validate_email(correo_cliente)
    except ValidationError:
        return JsonResponse({'ok': False, 'mensaje': 'Ingresa un correo electrónico válido.'}, status=400)

    if not REGEX_TELEFONO.match(telefono_cliente):
        return JsonResponse({'ok': False, 'mensaje': 'El teléfono debe contener entre 7 y 12 dígitos.'}, status=400)

    if modalidad not in (CitaServicio.MODALIDAD_DOMICILIO, CitaServicio.MODALIDAD_TIENDA):
        return JsonResponse({'ok': False, 'mensaje': 'Modalidad de atención no válida.'}, status=400)

    if modalidad == CitaServicio.MODALIDAD_DOMICILIO:
        if not (5 <= len(direccion_raw) <= 160):
            return JsonResponse(
                {'ok': False, 'mensaje': 'Para servicio a domicilio ingresa una dirección válida (5 a 160 caracteres).'},
                status=400,
            )
        direccion_final = direccion_raw
    else:
        direccion_final = CitaServicio.DIRECCION_TIENDA_FISICA

    if len(observaciones) > 500:
        return JsonResponse({'ok': False, 'mensaje': 'Las observaciones no pueden superar 500 caracteres.'}, status=400)

    try:
        fecha_cita = date.fromisoformat(fecha_raw)
    except ValueError:
        return JsonResponse({'ok': False, 'mensaje': 'Selecciona una fecha válida en el calendario (YYYY-MM-DD).'}, status=400)

    hoy_local = timezone.localdate()
    if fecha_cita < hoy_local:
        return JsonResponse({'ok': False, 'mensaje': 'No es posible agendar citas en fechas pasadas.'}, status=400)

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

    try:
        referencia_pago = _generar_referencia_pago()
        with transaction.atomic():
            citas_dia = (
                CitaServicio.objects.select_for_update()
                .filter(fecha_cita=fecha_cita, estado__in=CitaServicio.ESTADOS_QUE_BLOQUEAN)
                .count()
            )
            if citas_dia >= CitaServicio.CUPO_CITAS_POR_DIA:
                raise ErrorPedidoTransaccion(
                    f'El día {fecha_cita.strftime("%d/%m/%Y")} ya tiene cita agendada y está bloqueado. Elige otra fecha.'
                )

            cita = CitaServicio.objects.create(
                codigo_cita=_generar_codigo_cita(),
                servicio=servicio,
                cliente=request.user if request.user.is_authenticated else None,
                nombre_cliente=nombre_cliente,
                correo_cliente=correo_cliente,
                telefono_cliente=telefono_cliente,
                modalidad=modalidad,
                direccion=direccion_final,
                fecha_cita=fecha_cita,
                observaciones=observaciones,
                tarifa_snapshot=servicio.tarifa,
                metodo_pago=metodo_pago,
                estado_pago=escenario_pago,
                referencia_pago=referencia_pago,
                estado=CitaServicio.ESTADO_PENDIENTE,
            )
    except ErrorPedidoTransaccion as exc:
        return JsonResponse(
            {'ok': False, 'codigo': 'DIA_BLOQUEADO', 'mensaje': str(exc)},
            status=409,
        )

    return JsonResponse(
        {
            'ok': True,
            'cita_id': cita.id,
            'codigo_cita': cita.codigo_cita,
            'servicio_nombre': servicio.nombre,
            'tarifa': str(cita.tarifa_snapshot),
            'total': str(cita.tarifa_snapshot),
            'fecha_cita': cita.fecha_cita.isoformat(),
            'fecha_cita_fmt': cita.fecha_cita.strftime('%d/%m/%Y'),
            'fecha_hora': timezone.localtime(cita.created_at).strftime('%d/%m/%Y %H:%M'),
            'modalidad': cita.modalidad,
            'modalidad_label': cita.get_modalidad_display(),
            'direccion': cita.direccion,
            'direccion_entrega': cita.direccion,
            'referencia_pago': cita.referencia_pago,
            'metodo_pago': cita.metodo_pago,
            'metodo_pago_label': cita.get_metodo_pago_display(),
            'estado_pago': cita.estado_pago,
            'estado_pago_label': cita.get_estado_pago_display(),
            'estado': cita.estado,
            'estado_label': cita.get_estado_display(),
            'mensaje': f'Cita {cita.codigo_cita} agendada para el {cita.fecha_cita.strftime("%d/%m/%Y")}.',
        },
        status=201,
    )


@rol_requerido(Usuario.ROL_ADMIN, Usuario.ROL_EMPLEADO)
@require_POST
def cambiar_estado_cita(request, pk):
    """Permite a Admin o Empleado actualizar el estado de una cita (al cancelar, el día se libera)."""
    ruta_retorno = (
        'ventas:dashboard_admin'
        if request.user.rol == Usuario.ROL_ADMIN
        else 'ventas:dashboard_empleado'
    )
    nuevo_estado = (request.POST.get('estado') or '').strip()
    estados_validos = {
        CitaServicio.ESTADO_PENDIENTE,
        CitaServicio.ESTADO_CONFIRMADA,
        CitaServicio.ESTADO_COMPLETADA,
        CitaServicio.ESTADO_CANCELADA,
    }
    if nuevo_estado not in estados_validos:
        messages.error(request, 'Estado de cita no válido.')
        return redirect(ruta_retorno)

    cita = get_object_or_404(CitaServicio, pk=pk)
    cita.estado = nuevo_estado
    cita.save(update_fields=['estado'])
    messages.success(
        request,
        f'Cita {cita.codigo_cita} actualizada a "{cita.get_estado_display()}".',
    )
    return redirect(ruta_retorno)
