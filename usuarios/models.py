from django.contrib.auth.models import AbstractUser
from django.db import models


class Usuario(AbstractUser):
    """Modelo de usuario personalizado de NovaTech con control de roles."""

    ROL_ADMIN = 'admin'
    ROL_EMPLEADO = 'empleado'
    ROL_CLIENTE = 'cliente'
    ROL_CHOICES = [
        (ROL_ADMIN, 'Administrador'),
        (ROL_EMPLEADO, 'Empleado'),
        (ROL_CLIENTE, 'Cliente'),
    ]

    username = models.CharField(
        'nombre de usuario',
        max_length=20,
        unique=True,
        validators=[AbstractUser.username_validator],
        error_messages={
            'unique': 'Ya existe un usuario con este nombre de usuario.',
        },
    )
    email = models.EmailField('correo electrónico', max_length=40, unique=True)
    first_name = models.CharField('nombres', max_length=30)
    last_name = models.CharField('apellidos', max_length=30)
    documento = models.CharField('número de documento', max_length=15, unique=True)
    telefono = models.CharField('teléfono', max_length=12)
    direccion = models.CharField('dirección', max_length=50)
    rol = models.CharField(
        'rol',
        max_length=15,
        choices=ROL_CHOICES,
        default=ROL_CLIENTE,
    )
    avatar = models.ImageField(
        'imagen de perfil',
        upload_to='perfiles/',
        null=True,
        blank=True,
    )
    acepto_datos = models.BooleanField('acepto tratamiento de datos', default=True)

    REQUIRED_FIELDS = ['email', 'first_name', 'last_name', 'documento']

    class Meta:
        verbose_name = 'Usuario'
        verbose_name_plural = 'Usuarios'
        ordering = ['-date_joined']

    def __str__(self):
        nombre_completo = self.get_full_name().strip()
        etiqueta = nombre_completo if nombre_completo else self.username
        return f'{etiqueta} ({self.get_rol_display()})'

    @property
    def iniciales(self):
        """Retorna 1 o 2 iniciales en mayúsculas para el avatar por defecto."""
        nombre = (self.first_name or '').strip()
        apellido = (self.last_name or '').strip()
        if nombre and apellido:
            return f'{nombre[0]}{apellido[0]}'.upper()
        if nombre:
            return nombre[:2].upper()
        return (self.username or 'NT')[:2].upper()
