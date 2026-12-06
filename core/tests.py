from decimal import Decimal

from django.contrib.auth import get_user_model
from django.test import Client, TestCase
from django.urls import reverse

from catalogo.models import Categoria, Producto, Servicio

from .models import MensajeContacto

Usuario = get_user_model()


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

    def test_cambio_idioma_sesion_y_json(self):
        # Idioma por defecto: español
        resp_es = self.client.get(reverse('core:inicio'))
        self.assertEqual(resp_es.status_code, 200)
        self.assertContains(resp_es, '<html lang="es"')
        self.assertContains(resp_es, 'Quiénes somos')

        # Cambiar a inglés vía GET
        resp_switch = self.client.get(reverse('core:cambiar_idioma') + '?idioma=en')
        self.assertEqual(resp_switch.status_code, 302)
        self.assertEqual(self.client.session.get('idioma'), 'en')

        resp_en = self.client.get(reverse('core:inicio'))
        self.assertEqual(resp_en.status_code, 200)
        self.assertContains(resp_en, '<html lang="en"')
        self.assertContains(resp_en, 'About Us')
        self.assertContains(resp_en, 'Sign In')

        # Idioma inválido no rompe ni cambia el idioma actual vía JSON
        resp_bad_json = self.client.get(
            reverse('core:cambiar_idioma') + '?idioma=fr',
            HTTP_ACCEPT='application/json',
        )
        self.assertEqual(resp_bad_json.status_code, 400)
        self.assertEqual(self.client.session.get('idioma'), 'en')

        # Volver a español vía POST JSON
        resp_ok_json = self.client.post(
            reverse('core:cambiar_idioma'),
            {'idioma': 'es'},
            HTTP_ACCEPT='application/json',
        )
        self.assertEqual(resp_ok_json.status_code, 200)
        self.assertEqual(resp_ok_json.json(), {'ok': True, 'idioma': 'es'})

    def test_dashboard_boton_unico_salida_y_controles_tema_idioma(self):
        admin_user = Usuario.objects.create_user(
            username='admin_paso5',
            email='admin_paso5@novatech.com',
            password='Password123@',
            first_name='Admin',
            last_name='Paso5',
            documento='900100200',
            telefono='3001112233',
            direccion='Calle 50 # 45-20',
            rol='admin',
            is_active=True,
        )
        self.client.force_login(admin_user)
        resp = self.client.get(reverse('ventas:dashboard_admin'))
        self.assertEqual(resp.status_code, 200)
        html = resp.content.decode('utf-8')
        # Único formulario de cierre de sesión (solo en sidebar, eliminado del header)
        self.assertEqual(html.count('action="/usuarios/logout/"'), 1)
        self.assertIn('Cerrar sesión', html)
        self.assertNotIn('> Salir', html)
        # Controles de modo oscuro y selector de idioma presentes
        self.assertIn('data-theme-toggle', html)
        self.assertIn('data-lang-switch="es"', html)
        self.assertIn('data-lang-switch="en"', html)

    def test_modal_detalle_productos_y_servicios_en_inicio(self):
        resp = self.client.get(reverse('core:inicio'))
        self.assertEqual(resp.status_code, 200)
        html = resp.content.decode('utf-8')
        # Contenedor modal enriquecido fuera de <main> y visor de zoom
        self.assertIn('id="modalDetalleCatalogo"', html)
        self.assertGreater(html.index('id="modalDetalleCatalogo"'), html.index('</main>'))
        self.assertIn('id="detalle-zoom-stage"', html)
        self.assertIn('id="detalle-cantidad-box"', html)
        self.assertIn('id="btn-detalle-accion"', html)
        # Tarjetas interactivas con atributos completos para producto y servicio
        self.assertIn('data-detalle-card', html)
        self.assertIn('data-detalle-trigger', html)
        self.assertIn(self.producto_activo.nombre, html)
        self.assertIn(self.producto_activo.descripcion, html)
        self.assertIn(self.servicio_activo.nombre, html)
        self.assertIn(self.servicio_activo.duracion_estimada, html)
        # Carga de módulos JS en base_publica, pasarela NovaPay Sandbox fuera de <main> y data-imagen
        self.assertIn('id="modalNovaPaySandbox"', html)
        self.assertGreater(html.index('id="modalNovaPaySandbox"'), html.index('</main>'))
        self.assertIn('novapay_sandbox.js?v=9.0', html)
        self.assertIn('carrito.js?v=9.0', html)
        self.assertIn('catalogo_preview.js?v=8.2', html)
        self.assertIn('data-imagen=', html)
        self.assertIn('data-imagen=', self.client.get(reverse('core:productos')).content.decode('utf-8'))
        self.assertIn('data-imagen=', self.client.get(reverse('core:servicios')).content.decode('utf-8'))
