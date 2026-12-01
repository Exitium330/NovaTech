import io
import shutil
import tempfile
from decimal import Decimal

from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import Client, TestCase, override_settings
from django.urls import reverse
from PIL import Image

from usuarios.models import Usuario

from .models import Categoria, Producto, Servicio

TEMP_MEDIA = tempfile.mkdtemp(prefix='novatech_test_media_')


@override_settings(MEDIA_ROOT=TEMP_MEDIA)
class CatalogoCrudPermisosTests(TestCase):
    """Pruebas del módulo CRUD de Categorías, Productos y Servicios con imágenes y roles."""

    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        shutil.rmtree(TEMP_MEDIA, ignore_errors=True)

    def setUp(self):
        self.client = Client()
        self.admin = Usuario.objects.create_user(
            username='cat_admin',
            email='cat_admin@novatech.com',
            password='AdminNova2026!',
            first_name='Admin',
            last_name='Catalogo',
            documento='8001001001',
            telefono='3001112233',
            direccion='Medellín',
            rol=Usuario.ROL_ADMIN,
            is_staff=True,
        )
        self.empleado = Usuario.objects.create_user(
            username='cat_empleado',
            email='cat_empleado@novatech.com',
            password='EmpleNova2026!',
            first_name='Emple',
            last_name='Catalogo',
            documento='8002002002',
            telefono='3012223344',
            direccion='Medellín',
            rol=Usuario.ROL_EMPLEADO,
        )
        self.cliente = Usuario.objects.create_user(
            username='cat_cliente',
            email='cat_cliente@novatech.com',
            password='ClienNova2026!',
            first_name='Cliente',
            last_name='Catalogo',
            documento='8003003003',
            telefono='3023334455',
            direccion='Medellín',
            rol=Usuario.ROL_CLIENTE,
        )
        self.categoria = Categoria.objects.create(nombre='Periféricos Test')

    def _crear_png_en_memoria(self, nombre='foto.png'):
        buffer = io.BytesIO()
        img = Image.new('RGB', (60, 60), color=(29, 78, 216))
        img.save(buffer, format='PNG')
        buffer.seek(0)
        return SimpleUploadedFile(nombre, buffer.read(), content_type='image/png')

    def test_crud_producto_con_imagen_como_admin(self):
        self.client.force_login(self.admin)

        imagen_png = self._crear_png_en_memoria('teclado.png')
        resp_crear = self.client.post(
            reverse('catalogo:producto_crear'),
            {
                'categoria': str(self.categoria.pk),
                'nombre': 'Teclado Pro Test',
                'descripcion': 'Teclado mecánico con switches silenciosos.',
                'precio': '250000.00',
                'stock': '12',
                'imagen': imagen_png,
                'is_active': 'on',
            },
        )
        self.assertEqual(resp_crear.status_code, 302)
        prod = Producto.objects.get(nombre='Teclado Pro Test')
        self.assertTrue(bool(prod.imagen.name))

        # No puede eliminar categoría mientras tenga el producto asociado
        resp_cat_prot = self.client.post(
            reverse('catalogo:categoria_eliminar', args=[self.categoria.pk]),
            follow=True,
        )
        self.assertTrue(Categoria.objects.filter(pk=self.categoria.pk).exists())
        self.assertContains(resp_cat_prot, 'productos asociados')

        # Eliminar producto y verificar
        resp_del = self.client.post(reverse('catalogo:producto_eliminar', args=[prod.pk]))
        self.assertEqual(resp_del.status_code, 302)
        self.assertFalse(Producto.objects.filter(pk=prod.pk).exists())

    def test_permisos_empleado_y_bloqueo_cliente(self):
        prod = Producto.objects.create(
            categoria=self.categoria,
            nombre='Mouse Test',
            descripcion='Mouse óptico',
            precio=Decimal('80000.00'),
            stock=10,
            is_active=True,
        )
        serv = Servicio.objects.create(
            nombre='Diagnóstico Test',
            descripcion='Revisión completa',
            tarifa=Decimal('50000.00'),
            duracion_estimada='1 hora',
            is_active=True,
        )

        # Cliente bloqueado en catálogo administrativo
        self.client.force_login(self.cliente)
        resp_cli = self.client.get(reverse('catalogo:productos_lista'))
        self.assertEqual(resp_cli.status_code, 302)
        self.assertEqual(resp_cli.url, '/ventas/dashboard/cliente/')

        # Empleado no puede crear productos ni abrir categorías, pero sí editar stock
        self.client.force_login(self.empleado)
        resp_emp_cat = self.client.get(reverse('catalogo:categorias_lista'))
        self.assertEqual(resp_emp_cat.status_code, 302)
        self.assertEqual(resp_emp_cat.url, '/ventas/dashboard/empleado/')

        resp_emp_stock = self.client.post(
            reverse('catalogo:producto_editar', args=[prod.pk]),
            {'stock': '25', 'is_active': 'on'},
        )
        self.assertEqual(resp_emp_stock.status_code, 302)
        prod.refresh_from_db()
        self.assertEqual(prod.stock, 25)

        resp_emp_serv = self.client.post(
            reverse('catalogo:servicio_editar', args=[serv.pk]),
            {},
        )
        self.assertEqual(resp_emp_serv.status_code, 302)
        serv.refresh_from_db()
        self.assertFalse(serv.is_active)
