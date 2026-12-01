from django.db import models


class MensajeContacto(models.Model):
    """Mensaje enviado desde el formulario público de Contáctenos."""

    nombre = models.CharField('nombre', max_length=80)
    correo = models.EmailField('correo electrónico', max_length=80)
    asunto = models.CharField('asunto', max_length=120)
    mensaje = models.TextField('mensaje')
    leido = models.BooleanField('leído', default=False)
    created_at = models.DateTimeField('fecha de envío', auto_now_add=True)

    class Meta:
        verbose_name = 'Mensaje de Contacto'
        verbose_name_plural = 'Mensajes de Contacto'
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.asunto} - {self.nombre}'
