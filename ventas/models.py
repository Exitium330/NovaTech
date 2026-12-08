from decimal import Decimal

from django.conf import settings
from django.db import models


class Pedido(models.Model):
    """Pedido o solicitud de servicio registrada por un cliente."""

    ESTADO_PENDIENTE = 'pendiente'
    ESTADO_EN_PROCESO = 'en_proceso'
    ESTADO_ENTREGADO = 'entregado'
    ESTADO_CANCELADO = 'cancelado'
    ESTADO_CHOICES = [
        (ESTADO_PENDIENTE, 'Pendiente'),
        (ESTADO_EN_PROCESO, 'En proceso'),
        (ESTADO_ENTREGADO, 'Entregado'),
        (ESTADO_CANCELADO, 'Cancelado'),
    ]

    METODO_TARJETA = 'tarjeta'
    METODO_PSE = 'pse'
    METODO_NEQUI = 'nequi'
    METODO_PAGO_CHOICES = [
        (METODO_TARJETA, 'Tarjeta Crédito/Débito'),
        (METODO_PSE, 'PSE Simulado'),
        (METODO_NEQUI, 'Nequi / Transferencia'),
    ]

    PAGO_APROBADO = 'aprobado'
    PAGO_PENDIENTE = 'pendiente_verificacion'
    ESTADO_PAGO_CHOICES = [
        (PAGO_APROBADO, 'Aprobado'),
        (PAGO_PENDIENTE, 'Pendiente de verificación'),
    ]

    cliente = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='pedidos',
        verbose_name='cliente',
    )
    fecha_pedido = models.DateTimeField('fecha del pedido', auto_now_add=True)
    estado = models.CharField(
        'estado',
        max_length=20,
        choices=ESTADO_CHOICES,
        default=ESTADO_PENDIENTE,
    )
    metodo_pago = models.CharField(
        'método de pago',
        max_length=20,
        choices=METODO_PAGO_CHOICES,
        default=METODO_TARJETA,
    )
    estado_pago = models.CharField(
        'estado de pago',
        max_length=25,
        choices=ESTADO_PAGO_CHOICES,
        default=PAGO_APROBADO,
    )
    referencia_pago = models.CharField(
        'referencia de pago',
        max_length=32,
        blank=True,
        default='',
        db_index=True,
    )
    direccion_entrega = models.CharField('dirección de entrega', max_length=150)
    observaciones = models.TextField('observaciones', blank=True, default='')
    total = models.DecimalField(
        'total',
        max_digits=12,
        decimal_places=2,
        default=Decimal('0.00'),
    )

    class Meta:
        verbose_name = 'Pedido'
        verbose_name_plural = 'Pedidos'
        ordering = ['-fecha_pedido']

    def __str__(self):
        return f'Pedido #{self.pk} - {self.cliente.username} ({self.get_estado_display()})'


class DetallePedido(models.Model):
    """Línea de detalle de un pedido (producto físico o servicio técnico)."""

    TIPO_PRODUCTO = 'producto'
    TIPO_SERVICIO = 'servicio'
    TIPO_ITEM_CHOICES = [
        (TIPO_PRODUCTO, 'Producto'),
        (TIPO_SERVICIO, 'Servicio'),
    ]

    pedido = models.ForeignKey(
        Pedido,
        related_name='detalles',
        on_delete=models.CASCADE,
        verbose_name='pedido',
    )
    tipo_item = models.CharField('tipo de ítem', max_length=15, choices=TIPO_ITEM_CHOICES)
    producto = models.ForeignKey(
        'catalogo.Producto',
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name='detalles_pedido',
        verbose_name='producto',
    )
    servicio = models.ForeignKey(
        'catalogo.Servicio',
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name='detalles_pedido',
        verbose_name='servicio',
    )
    nombre_item_snapshot = models.CharField('nombre del ítem', max_length=120)
    cantidad = models.PositiveIntegerField('cantidad', default=1)
    precio_unitario = models.DecimalField('precio unitario', max_digits=12, decimal_places=2)
    subtotal = models.DecimalField('subtotal', max_digits=12, decimal_places=2)

    class Meta:
        verbose_name = 'Detalle de Pedido'
        verbose_name_plural = 'Detalles de Pedido'

    def __str__(self):
        return f'{self.nombre_item_snapshot} x{self.cantidad} (${self.subtotal})'


class CitaServicio(models.Model):
    """Reserva o cita agendada para un servicio técnico (a domicilio o en punto físico)."""

    MODALIDAD_DOMICILIO = 'domicilio'
    MODALIDAD_TIENDA = 'tienda'
    MODALIDAD_CHOICES = [
        (MODALIDAD_DOMICILIO, 'A domicilio'),
        (MODALIDAD_TIENDA, 'Punto físico (tienda)'),
    ]

    ESTADO_PENDIENTE = 'pendiente'
    ESTADO_CONFIRMADA = 'confirmada'
    ESTADO_COMPLETADA = 'completada'
    ESTADO_CANCELADA = 'cancelada'
    ESTADO_CHOICES = [
        (ESTADO_PENDIENTE, 'Pendiente'),
        (ESTADO_CONFIRMADA, 'Confirmada'),
        (ESTADO_COMPLETADA, 'Completada'),
        (ESTADO_CANCELADA, 'Cancelada'),
    ]

    ESTADOS_QUE_BLOQUEAN = (
        ESTADO_PENDIENTE,
        ESTADO_CONFIRMADA,
        ESTADO_COMPLETADA,
    )
    CUPO_CITAS_POR_DIA = 1
    DIRECCION_TIENDA_FISICA = 'Punto físico NovaTech — Calle 50 # 45-20, Medellín'

    codigo_cita = models.CharField('código de cita', max_length=24, unique=True, db_index=True)
    servicio = models.ForeignKey(
        'catalogo.Servicio',
        on_delete=models.PROTECT,
        related_name='citas',
        verbose_name='servicio',
    )
    cliente = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name='citas_servicios',
        verbose_name='cliente',
    )
    nombre_cliente = models.CharField('nombre completo', max_length=80)
    correo_cliente = models.EmailField('correo electrónico', max_length=80)
    telefono_cliente = models.CharField('teléfono', max_length=12)
    modalidad = models.CharField(
        'modalidad de atención',
        max_length=15,
        choices=MODALIDAD_CHOICES,
        default=MODALIDAD_DOMICILIO,
    )
    direccion = models.CharField('dirección o sede', max_length=160)
    fecha_cita = models.DateField('fecha de la cita', db_index=True)
    observaciones = models.TextField('observaciones del equipo', blank=True, default='')
    tarifa_snapshot = models.DecimalField(
        'tarifa acordada',
        max_digits=12,
        decimal_places=2,
        default=Decimal('0.00'),
    )
    metodo_pago = models.CharField(
        'método de pago',
        max_length=20,
        choices=Pedido.METODO_PAGO_CHOICES,
        default=Pedido.METODO_TARJETA,
    )
    estado_pago = models.CharField(
        'estado de pago',
        max_length=25,
        choices=Pedido.ESTADO_PAGO_CHOICES,
        default=Pedido.PAGO_APROBADO,
    )
    referencia_pago = models.CharField(
        'referencia de pago',
        max_length=32,
        blank=True,
        default='',
        db_index=True,
    )
    estado = models.CharField(
        'estado',
        max_length=20,
        choices=ESTADO_CHOICES,
        default=ESTADO_PENDIENTE,
    )
    created_at = models.DateTimeField('fecha de registro', auto_now_add=True)

    class Meta:
        verbose_name = 'Cita de Servicio'
        verbose_name_plural = 'Citas de Servicios'
        ordering = ['fecha_cita', '-created_at']

    def __str__(self):
        return f'{self.codigo_cita} — {self.servicio.nombre} ({self.fecha_cita})'
