import json

from decimal import Decimal

from django.test import Client, TestCase
from django.urls import reverse

from catalogo.models import Categoria, Producto
from ventas.models import DetallePedido, Pedido

from .models import Usuario


class AutenticacionYRolesTests(TestCase):
    """Pruebas unitarias e integración para registro, login en 2 vistas y protección de roles."""

    def setUp(self):
        self.client = Client()
        self.admin = Usuario.objects.create_user(
            username='admin_test',
            email='admin_test@novatech.com',
            password='AdminNova2026!',
            first_name='Carlos',
            last_name='Mendoza',
            documento='9001001001',
            telefono='3001112233',
            direccion='Calle 50 # 45-20, Medellin',
            rol=Usuario.ROL_ADMIN,
            is_staff=True,
            is_superuser=True,
        )
        self.empleado = Usuario.objects.create_user(
            username='empleado_test',
            email='empleado_test@novatech.com',
            password='EmpleNova2026!',
            first_name='Laura',
            last_name='Gomez',
            documento='9002002002',
            telefono='3012223344',
            direccion='Carrera 43A # 14-30, Medellin',
            rol=Usuario.ROL_EMPLEADO,
        )
        self.cliente = Usuario.objects.create_user(
            username='cliente_test',
            email='cliente_test@novatech.com',
            password='ClienNova2026!',
            first_name='Andres',
            last_name='Rojas',
            documento='9003003003',
            telefono='3023334455',
            direccion='Circular 4 # 70-15, Medellin',
            rol=Usuario.ROL_CLIENTE,
        )

    def test_vistas_publicas_auth_responden_200(self):
        self.assertEqual(self.client.get(reverse('core:inicio')).status_code, 200)
        self.assertEqual(self.client.get(reverse('usuarios:registro')).status_code, 200)
        self.assertEqual(self.client.get(reverse('usuarios:login')).status_code, 200)

    def test_api_verificar_correo(self):
        resp_existe = self.client.get(
            reverse('usuarios:api_verificar_correo'),
            {'email': 'admin_test@novatech.com'},
        )
        self.assertEqual(resp_existe.status_code, 200)
        self.assertTrue(resp_existe.json()['existe'])

        resp_libre = self.client.get(
            reverse('usuarios:api_verificar_correo'),
            {'email': 'nuevo_libre@novatech.com'},
        )
        self.assertEqual(resp_libre.status_code, 200)
        self.assertFalse(resp_libre.json()['existe'])

    def test_api_verificar_usuario_dos_pasos(self):
        resp_ok = self.client.post(
            reverse('usuarios:api_verificar_usuario'),
            data=json.dumps({'identificador': 'admin_test@novatech.com'}),
            content_type='application/json',
        )
        self.assertEqual(resp_ok.status_code, 200)
        data_ok = resp_ok.json()
        self.assertTrue(data_ok['existe'])
        self.assertEqual(data_ok['nombre_mostrar'], 'Carlos Mendoza')

        resp_404 = self.client.post(
            reverse('usuarios:api_verificar_usuario'),
            data=json.dumps({'identificador': 'noexiste@novatech.com'}),
            content_type='application/json',
        )
        self.assertEqual(resp_404.status_code, 404)
        self.assertFalse(resp_404.json()['existe'])

    def test_registro_rechaza_datos_invalidos_y_crea_cliente_valido(self):
        payload_invalido = {
            'first_name': '   ',
            'last_name': 'Pérez',
            'username': 'usr',
            'email': 'admin_test@novatech.com',
            'documento': '12',
            'telefono': 'abc',
            'direccion': '123',
            'password': 'debil',
            'confirm_password': 'otra',
        }
        resp_bad = self.client.post(reverse('usuarios:registro'), payload_invalido)
        self.assertEqual(resp_bad.status_code, 400)
        self.assertFalse(Usuario.objects.filter(username='usr').exists())

        payload_valido = {
            'first_name': 'Sofia',
            'last_name': 'Ramirez',
            'username': 'sofia_client',
            'email': 'sofia.ramirez@novatech.com',
            'documento': '1020304099',
            'telefono': '3104567890',
            'direccion': 'Avenida Oriental # 45-12',
            'password': 'SofiaNova2026!',
            'confirm_password': 'SofiaNova2026!',
            'acepto_datos': 'on',
        }
        resp_ok = self.client.post(reverse('usuarios:registro'), payload_valido)
        self.assertEqual(resp_ok.status_code, 302)
        self.assertEqual(resp_ok.url, reverse('usuarios:login'))

        creado = Usuario.objects.get(username='sofia_client')
        self.assertEqual(creado.rol, Usuario.ROL_CLIENTE)
        self.assertTrue(creado.check_password('SofiaNova2026!'))
        self.assertNotEqual(creado.password, 'SofiaNova2026!')

    def test_login_redirecciona_por_rol_y_rechaza_clave_incorrecta(self):
        casos = [
            ('admin_test@novatech.com', 'AdminNova2026!', '/ventas/dashboard/admin/'),
            ('empleado_test', 'EmpleNova2026!', '/ventas/dashboard/empleado/'),
            ('cliente_test@novatech.com', 'ClienNova2026!', '/ventas/dashboard/cliente/'),
        ]
        for identificador, clave, ruta_esperada in casos:
            resp = self.client.post(
                reverse('usuarios:login'),
                data=json.dumps({'identificador': identificador, 'password': clave}),
                content_type='application/json',
            )
            self.assertEqual(resp.status_code, 200)
            self.assertTrue(resp.json()['ok'])
            self.assertEqual(resp.json()['redirect_url'], ruta_esperada)
            self.client.post(reverse('usuarios:logout'))

        resp_fail = self.client.post(
            reverse('usuarios:login'),
            data=json.dumps({'identificador': 'admin_test@novatech.com', 'password': 'WrongPassword1!'}),
            content_type='application/json',
        )
        self.assertEqual(resp_fail.status_code, 401)
        self.assertFalse(resp_fail.json()['ok'])

    def test_proteccion_rutas_por_rol(self):
        # Anónimo redirige a login
        resp_anon = self.client.get(reverse('ventas:dashboard_admin'))
        self.assertEqual(resp_anon.status_code, 302)
        self.assertTrue(resp_anon.url.startswith('/usuarios/login/'))

        # Cliente intentando acceder al dashboard admin es redirigido a su propio dashboard
        self.client.force_login(self.cliente)
        resp_cross = self.client.get(reverse('ventas:dashboard_admin'))
        self.assertEqual(resp_cross.status_code, 302)
        self.assertEqual(resp_cross.url, '/ventas/dashboard/cliente/')

        # Admin accede correctamente a su dashboard
        self.client.force_login(self.admin)
        resp_admin = self.client.get(reverse('ventas:dashboard_admin'))
        self.assertEqual(resp_admin.status_code, 200)
        self.assertIn('no-store', resp_admin.headers.get('Cache-Control', ''))
        self.assertEqual(resp_admin.headers.get('Pragma'), 'no-cache')

    def test_logout_notifica_limpia_sesion_y_bloquea_regreso(self):
        self.client.force_login(self.admin)
        resp_logout = self.client.post(reverse('usuarios:logout'), follow=True)
        self.assertEqual(resp_logout.status_code, 200)
        self.assertContains(resp_logout, 'Sesión cerrada correctamente')

        # Intentar volver al dashboard privado después de cerrar sesión redirige a login
        resp_despues = self.client.get(reverse('ventas:dashboard_admin'))
        self.assertEqual(resp_despues.status_code, 302)
        self.assertTrue(resp_despues.url.startswith('/usuarios/login/'))
        self.assertIn('no-store', resp_despues.headers.get('Cache-Control', ''))

    def test_crud_administrativo_usuarios_y_protecciones(self):
        # Cliente no puede abrir gestión de usuarios
        self.client.force_login(self.cliente)
        resp_forbid = self.client.get(reverse('usuarios:gestion_lista'))
        self.assertEqual(resp_forbid.status_code, 302)
        self.assertEqual(resp_forbid.url, '/ventas/dashboard/cliente/')

        # Admin lista, filtra, crea, edita y protege autodesactivación/ProtectedError
        self.client.force_login(self.admin)
        self.assertEqual(self.client.get(reverse('usuarios:gestion_lista')).status_code, 200)

        resp_crear = self.client.post(
            reverse('usuarios:gestion_crear'),
            {
                'first_name': 'Mateo',
                'last_name': 'Salazar',
                'username': 'mateo_emp',
                'email': 'mateo@novatech.com',
                'documento': '9004004004',
                'telefono': '3045556677',
                'direccion': 'Calle 10 # 20-30',
                'rol': Usuario.ROL_EMPLEADO,
                'password': 'MateoNova2026!',
                'is_active': 'on',
            },
        )
        self.assertEqual(resp_crear.status_code, 302)
        mateo = Usuario.objects.get(username='mateo_emp')
        self.assertEqual(mateo.rol, Usuario.ROL_EMPLEADO)
        self.assertTrue(mateo.check_password('MateoNova2026!'))

        # Admin no puede desactivarse ni eliminarse a sí mismo
        resp_self = self.client.post(
            reverse('usuarios:gestion_toggle_activo', args=[self.admin.pk]),
            follow=True,
        )
        self.admin.refresh_from_db()
        self.assertTrue(self.admin.is_active)
        self.assertContains(resp_self, 'No puedes desactivar tu propia cuenta')

        # Si el cliente tiene un pedido asociado, eliminar captura ProtectedError
        cat = Categoria.objects.create(nombre='CatTestUser')
        prod = Producto.objects.create(
            categoria=cat,
            nombre='ProdTestUser',
            descripcion='Producto de prueba',
            precio=Decimal('100000.00'),
            stock=5,
        )
        pedido = Pedido.objects.create(
            cliente=self.cliente,
            direccion_entrega='Calle 1 # 2-3',
            total=Decimal('100000.00'),
        )
        DetallePedido.objects.create(
            pedido=pedido,
            tipo_item=DetallePedido.TIPO_PRODUCTO,
            producto=prod,
            nombre_item_snapshot=prod.nombre,
            cantidad=1,
            precio_unitario=prod.precio,
            subtotal=prod.precio,
        )
        resp_del_prot = self.client.post(
            reverse('usuarios:gestion_eliminar', args=[self.cliente.pk]),
            follow=True,
        )
        self.assertTrue(Usuario.objects.filter(pk=self.cliente.pk).exists())
        self.assertContains(resp_del_prot, 'tiene pedidos asociados')

        # Eliminar empleado creado sin pedidos sí funciona
        resp_del_ok = self.client.post(
            reverse('usuarios:gestion_eliminar', args=[mateo.pk]),
            follow=True,
        )
        self.assertEqual(resp_del_ok.status_code, 200)
        self.assertFalse(Usuario.objects.filter(pk=mateo.pk).exists())
