from decimal import Decimal

from django.test import Client, TestCase
from django.urls import reverse

from catalogo.models import Categoria, Producto, Servicio

from .models import MensajeContacto


class SitioPublicoCoreTests(TestCase):
    """Pruebas del sitio web público informativo y formulario de contacto."""

    def setUp(self):
        self.client = Client()
        self.categoria = Categoria.objects.create(nombre='Laptops Core', is_active=True)
        self.producto_activo = Producto.objects.create(
            categoria=self.categoria,
            nombre='NovaBook Test Activo',
            descripcion='Portátil de pruebas activo',
            precio=Decimal('2500000.00'),
            stock=4,
            is_active=True,
        )
        self.producto_inactivo = Producto.objects.create(
            categoria=self.categoria,
            nombre='NovaBook Oculto',
            descripcion='No debe verse en el sitio público',
            precio=Decimal('1800000.00'),
            stock=2,
            is_active=False,
        )
        self.servicio_activo = Servicio.objects.create(
            nombre='Mantenimiento Test Activo',
            descripcion='Limpieza profunda y pasta térmica',
            tarifa=Decimal('90000.00'),
            duracion_estimada='2 horas',
            is_active=True,
        )

    def test_paginas_publicas_y_sincronizacion_catalogo(self):
        self.assertEqual(self.client.get(reverse('core:inicio')).status_code, 200)
        self.assertEqual(self.client.get(reverse('core:nosotros')).status_code, 200)

        resp_prod = self.client.get(reverse('core:productos'))
        self.assertEqual(resp_prod.status_code, 200)
        self.assertContains(resp_prod, 'NovaBook Test Activo')
        self.assertNotContains(resp_prod, 'NovaBook Oculto')

        resp_serv = self.client.get(reverse('core:servicios'))
        self.assertEqual(resp_serv.status_code, 200)
        self.assertContains(resp_serv, 'Mantenimiento Test Activo')

    def test_formulario_contacto_valida_y_guarda(self):
        resp_get = self.client.get(reverse('core:contacto'))
        self.assertEqual(resp_get.status_code, 200)

        resp_bad = self.client.post(
            reverse('core:contacto'),
            {'nombre': ' ', 'correo': 'invalido', 'asunto': 'x', 'mensaje': 'corto'},
        )
        self.assertEqual(resp_bad.status_code, 400)
        self.assertEqual(MensajeContacto.objects.count(), 0)

        resp_ok = self.client.post(
            reverse('core:contacto'),
            {
                'nombre': 'Juan Camilo',
                'correo': 'juan@novatech.com',
                'asunto': 'Cotización de soporte',
                'mensaje': 'Requiero información sobre mantenimiento para 10 equipos.',
            },
            follow=True,
        )
        self.assertEqual(resp_ok.status_code, 200)
        self.assertEqual(MensajeContacto.objects.count(), 1)
        self.assertContains(resp_ok, 'Mensaje enviado exitosamente')
