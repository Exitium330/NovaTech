from django.db import models


class Categoria(models.Model):
    """Categoría del catálogo de productos y servicios NovaTech."""

    nombre = models.CharField('nombre', max_length=80, unique=True)
    descripcion = models.TextField('descripción', blank=True, default='')
    is_active = models.BooleanField('activo', default=True)
    created_at = models.DateTimeField('fecha de creación', auto_now_add=True)

    class Meta:
        verbose_name = 'Categoría'
        verbose_name_plural = 'Categorías'
        ordering = ['nombre']

    def __str__(self):
        return self.nombre


class Producto(models.Model):
    """Producto tecnológico disponible en la tienda NovaTech."""

    categoria = models.ForeignKey(
        Categoria,
        on_delete=models.PROTECT,
        related_name='productos',
        verbose_name='categoría',
    )
    nombre = models.CharField('nombre', max_length=120)
    descripcion = models.TextField('descripción')
    precio = models.DecimalField('precio', max_digits=12, decimal_places=2)
    stock = models.PositiveIntegerField('stock', default=0)
    imagen = models.ImageField(
        'imagen',
        upload_to='productos/',
        blank=True,
        null=True,
    )
    is_active = models.BooleanField('activo', default=True)
    created_at = models.DateTimeField('fecha de creación', auto_now_add=True)

    class Meta:
        verbose_name = 'Producto'
        verbose_name_plural = 'Productos'
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.nombre} (${self.precio})'


class Servicio(models.Model):
    """Servicio técnico y soporte especializado de NovaTech."""

    nombre = models.CharField('nombre', max_length=120)
    descripcion = models.TextField('descripción')
    tarifa = models.DecimalField('tarifa', max_digits=12, decimal_places=2)
    duracion_estimada = models.CharField('duración estimada', max_length=50)
    imagen = models.ImageField(
        'imagen',
        upload_to='servicios/',
        blank=True,
        null=True,
    )
    is_active = models.BooleanField('activo', default=True)
    created_at = models.DateTimeField('fecha de creación', auto_now_add=True)

    class Meta:
        verbose_name = 'Servicio'
        verbose_name_plural = 'Servicios'
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.nombre} (${self.tarifa})'
