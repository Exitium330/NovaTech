import json
from decimal import Decimal

from django.test import Client, TestCase
from django.urls import reverse

from catalogo.models import Categoria, Producto, Servicio
from usuarios.models import Usuario

from .models import DetallePedido, Pedido


class VentasCarritoDashboardsTests(TestCase):
    """Pruebas del carrito/API transaccional, devolución de stock y dashboards por rol."""

    def setUp(self):
        self.client = Client()
        self.admin = Usuario.objects.create_user(
            username='v_admin',
            email='v_admin@novatech.com',
            password='AdminNova2026!',
            first_name='Admin',
            last_name='Ventas',
            documento='7001001001',
            telefono='3001112233',
            direccion='Medellín',
            rol=Usuario.ROL_ADMIN,
            is_staff=True,
        )
        self.empleado = Usuario.objects.create_user(
            username='v_empleado',
            email='v_empleado@novatech.com',
            password='EmpleNova2026!',
            first_name='Emple',
            last_name='Ventas',
            documento='7002002002',
            telefono='3012223344',
            direccion='Medellín',
            rol=Usuario.ROL_EMPLEADO,
        )
        self.cliente = Usuario.objects.create_user(
            username='v_cliente',
            email='v_cliente@novatech.com',
            password='ClienNova2026!',
            first_name='Cliente',
            last_name='Ventas',
            documento='7003003003',
            telefono='3023334455',
            direccion='Calle 50 # 45-20, Medellin',
            rol=Usuario.ROL_CLIENTE,
        )
        self.categoria = Categoria.objects.create(nombre='Hardware Ventas')
        self.producto = Producto.objects.create(
            categoria=self.categoria,
            nombre='SSD 1TB Test',
            descripcion='Unidad NVMe rápida',
            precio=Decimal('400000.00'),
            stock=5,
            is_active=True,
        )
        self.servicio = Servicio.objects.create(
            nombre='Instalación Test',
            descripcion='Instalación completa',
            tarifa=Decimal('100000.00'),
            duracion_estimada='1 hora',
            is_active=True,
        )

    def test_api_crear_pedido_transaccional_y_rollback(self):
        url_api = reverse('ventas:api_crear_pedido')
        payload = {
            'direccion_entrega': 'Calle 50 # 45-20, Medellin',
            'observaciones': 'Entregar en portería',
            'items': [
                {'tipo': 'producto', 'id': self.producto.pk, 'cantidad': 2},
                {'tipo': 'servicio', 'id': self.servicio.pk, 'cantidad': 1},
            ],
        }

        # Anónimo recibe 401
        resp_anon = self.client.post(
            url_api,
            data=json.dumps(payload),
            content_type='application/json',
        )
        self.assertEqual(resp_anon.status_code, 401)

        # Autenticado con stock insuficiente recibe 400 y NO descuenta ni crea pedido
        self.client.force_login(self.cliente)
        payload_exceso = {
            'direccion_entrega': 'Calle 50 # 45-20, Medellin',
            'observaciones': '',
            'items': [
                {'tipo': 'producto', 'id': self.producto.pk, 'cantidad': 10},
                {'tipo': 'servicio', 'id': self.servicio.pk, 'cantidad': 1},
            ],
        }
        resp_err = self.client.post(
            url_api,
            data=json.dumps(payload_exceso),
            content_type='application/json',
        )
        self.assertEqual(resp_err.status_code, 400)
        self.producto.refresh_from_db()
        self.assertEqual(self.producto.stock, 5)
        self.assertEqual(Pedido.objects.count(), 0)

        # Pedido válido crea orden, detalles congelados y descuenta stock exacto
        resp_ok = self.client.post(
            url_api,
            data=json.dumps(payload),
            content_type='application/json',
        )
        self.assertEqual(resp_ok.status_code, 201)
        data_ok = resp_ok.json()
        self.assertTrue(data_ok['ok'])

        self.producto.refresh_from_db()
        self.assertEqual(self.producto.stock, 3)

        pedido = Pedido.objects.get(pk=data_ok['pedido_id'])
        self.assertEqual(pedido.total, Decimal('900000.00'))
        self.assertEqual(pedido.detalles.count(), 2)

    def test_cambio_estado_devuelve_stock_y_permisos_empleado(self):
        pedido = Pedido.objects.create(
            cliente=self.cliente,
            direccion_entrega='Calle 50 # 45-20',
            total=Decimal('800000.00'),
        )
        DetallePedido.objects.create(
            pedido=pedido,
            tipo_item=DetallePedido.TIPO_PRODUCTO,
            producto=self.producto,
            nombre_item_snapshot=self.producto.nombre,
            cantidad=2,
            precio_unitario=self.producto.precio,
            subtotal=Decimal('800000.00'),
        )
        self.producto.stock = 3
        self.producto.save()

        # Empleado pasa pendiente -> en_proceso, pero NO puede cancelar
        self.client.force_login(self.empleado)
        resp_emp_ok = self.client.post(
            reverse('ventas:cambiar_estado_pedido', args=[pedido.pk]),
            {'estado': Pedido.ESTADO_EN_PROCESO},
        )
        self.assertEqual(resp_emp_ok.status_code, 302)
        pedido.refresh_from_db()
        self.assertEqual(pedido.estado, Pedido.ESTADO_EN_PROCESO)

        resp_emp_cancel = self.client.post(
            reverse('ventas:cambiar_estado_pedido', args=[pedido.pk]),
            {'estado': Pedido.ESTADO_CANCELADO},
        )
        self.assertEqual(resp_emp_cancel.status_code, 302)
        pedido.refresh_from_db()
        self.assertEqual(pedido.estado, Pedido.ESTADO_EN_PROCESO)

        # Admin cancela y devuelve las 2 unidades (3 -> 5), y repetir cancelación no duplica
        self.client.force_login(self.admin)
        self.client.post(
            reverse('ventas:cambiar_estado_pedido', args=[pedido.pk]),
            {'estado': Pedido.ESTADO_CANCELADO},
        )
        self.producto.refresh_from_db()
        self.assertEqual(self.producto.stock, 5)

        self.client.post(
            reverse('ventas:cambiar_estado_pedido', args=[pedido.pk]),
            {'estado': Pedido.ESTADO_CANCELADO},
        )
        self.producto.refresh_from_db()
        self.assertEqual(self.producto.stock, 5)

    def test_dashboards_y_perfil_cliente(self):
        self.client.force_login(self.admin)
        resp_admin = self.client.get(reverse('ventas:dashboard_admin'))
        self.assertEqual(resp_admin.status_code, 200)
        self.assertIn('no-store', resp_admin.headers.get('Cache-Control', ''))
        self.assertEqual(self.client.get(reverse('ventas:gestion_ventas')).status_code, 200)

        self.client.force_login(self.empleado)
        resp_emp = self.client.get(reverse('ventas:dashboard_empleado'))
        self.assertEqual(resp_emp.status_code, 200)

        self.client.force_login(self.cliente)
        resp_cli = self.client.get(reverse('ventas:dashboard_cliente'))
        self.assertEqual(resp_cli.status_code, 200)

        resp_perfil = self.client.post(
            reverse('ventas:actualizar_perfil_cliente'),
            {'telefono': '3159998877', 'direccion': 'Carrera 80 # 30-10, Medellin'},
        )
        self.assertEqual(resp_perfil.status_code, 302)
        self.cliente.refresh_from_db()
        self.assertEqual(self.cliente.telefono, '3159998877')
        self.assertEqual(self.cliente.direccion, 'Carrera 80 # 30-10, Medellin')
