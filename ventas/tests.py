import json
from datetime import timedelta
from decimal import Decimal

from django.test import Client, TestCase
from django.urls import reverse
from django.utils import timezone

from catalogo.models import Categoria, Producto, Servicio
from core.models import MensajeContacto
from usuarios.models import Usuario

from .models import CitaServicio, DetallePedido, Pedido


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

    def test_diferenciacion_dashboards_y_auditoria_seguridad_rutas(self):
        # Crear datos de stock bajo, pedido cliente y mensaje de contacto
        prod_critico = Producto.objects.create(
            categoria=self.categoria,
            nombre='Router Critico Stock',
            descripcion='Stock en nivel crítico',
            precio=Decimal('150000.00'),
            stock=2,
            is_active=True,
        )
        pedido_cli = Pedido.objects.create(
            cliente=self.cliente,
            direccion_entrega='Calle 50 # 45-20',
            estado=Pedido.ESTADO_EN_PROCESO,
            total=Decimal('400000.00'),
        )
        msg = MensajeContacto.objects.create(
            nombre='Visitante Web',
            correo='visitante@novatech.com',
            asunto='Consulta técnica urgente',
            mensaje='Necesito soporte preventivo para equipo portátil.',
            leido=False,
        )

        # 1. Cliente: bloqueado en rutas Admin y Empleado con Toast de permisos + barra de progreso propia
        self.client.force_login(self.cliente)
        rutas_prohibidas_cliente = [
            ('get', reverse('ventas:dashboard_admin')),
            ('get', reverse('ventas:dashboard_empleado')),
            ('get', reverse('ventas:gestion_ventas')),
            ('get', reverse('usuarios:gestion_lista')),
            ('get', reverse('catalogo:categorias_lista')),
            ('get', reverse('catalogo:productos_lista')),
            ('get', reverse('catalogo:servicios_lista')),
            ('post', reverse('ventas:marcar_mensaje_leido', args=[msg.pk])),
        ]
        for metodo, url in rutas_prohibidas_cliente:
            resp = self.client.get(url, follow=True) if metodo == 'get' else self.client.post(url, follow=True)
            self.assertEqual(resp.redirect_chain[-1][0], reverse('ventas:dashboard_cliente'))
            self.assertContains(resp, 'No tienes permisos para acceder a esa sección')

        resp_cli = self.client.get(reverse('ventas:dashboard_cliente'))
        self.assertEqual(resp_cli.status_code, 200)
        self.assertContains(resp_cli, 'Portal Cliente')
        self.assertContains(resp_cli, 'Seguimiento de tu Último Pedido')
        self.assertContains(resp_cli, f'#{pedido_cli.id}')

        # 2. Empleado: bloqueado en rutas Admin/Cliente, ve stock bajo y puede atender mensajes
        self.client.force_login(self.empleado)
        rutas_prohibidas_empleado = [
            reverse('ventas:dashboard_admin'),
            reverse('ventas:gestion_ventas'),
            reverse('usuarios:gestion_lista'),
            reverse('catalogo:categorias_lista'),
            reverse('ventas:dashboard_cliente'),
        ]
        for url in rutas_prohibidas_empleado:
            resp = self.client.get(url, follow=True)
            self.assertEqual(resp.redirect_chain[-1][0], reverse('ventas:dashboard_empleado'))
            self.assertContains(resp, 'No tienes permisos para acceder a esa sección')

        resp_emp = self.client.get(reverse('ventas:dashboard_empleado'))
        self.assertEqual(resp_emp.status_code, 200)
        self.assertContains(resp_emp, 'Modo Operativo • Empleado')
        self.assertContains(resp_emp, prod_critico.nombre)
        self.assertContains(resp_emp, msg.asunto)

        resp_leido = self.client.post(
            reverse('ventas:marcar_mensaje_leido', args=[msg.pk]),
            follow=True,
        )
        self.assertEqual(resp_leido.status_code, 200)
        msg.refresh_from_db()
        self.assertTrue(msg.leido)

        # 3. Admin: ve badge gerencial y no accede cruzado a dashboards de Empleado/Cliente
        self.client.force_login(self.admin)
        resp_adm = self.client.get(reverse('ventas:dashboard_admin'))
        self.assertEqual(resp_adm.status_code, 200)
        self.assertContains(resp_adm, 'Modo Gerencial • Admin')

        for url in [reverse('ventas:dashboard_empleado'), reverse('ventas:dashboard_cliente')]:
            resp_cross = self.client.get(url, follow=True)
            self.assertEqual(resp_cross.redirect_chain[-1][0], reverse('ventas:dashboard_admin'))
            self.assertContains(resp_cross, 'No tienes permisos para acceder a esa sección')

    def test_novapay_sandbox_escenarios_y_comprobante(self):
        url_api = reverse('ventas:api_crear_pedido')
        self.client.force_login(self.cliente)

        # 1. Método o escenario inválido -> 400
        resp_bad_metodo = self.client.post(
            url_api,
            data=json.dumps({
                'direccion_entrega': 'Calle 50 # 45-20, Medellin',
                'metodo_pago': 'cripto_invalido',
                'escenario_pago': 'aprobado',
                'items': [{'tipo': 'producto', 'id': self.producto.pk, 'cantidad': 1}],
            }),
            content_type='application/json',
        )
        self.assertEqual(resp_bad_metodo.status_code, 400)

        resp_bad_esc = self.client.post(
            url_api,
            data=json.dumps({
                'direccion_entrega': 'Calle 50 # 45-20, Medellin',
                'metodo_pago': 'tarjeta',
                'escenario_pago': 'invalido',
                'items': [{'tipo': 'producto', 'id': self.producto.pk, 'cantidad': 1}],
            }),
            content_type='application/json',
        )
        self.assertEqual(resp_bad_esc.status_code, 400)

        # 2. Escenario rechazado -> 402 sin crear pedido ni descontar stock
        resp_rechazado = self.client.post(
            url_api,
            data=json.dumps({
                'direccion_entrega': 'Calle 50 # 45-20, Medellin',
                'metodo_pago': 'tarjeta',
                'escenario_pago': 'rechazado',
                'items': [{'tipo': 'producto', 'id': self.producto.pk, 'cantidad': 2}],
            }),
            content_type='application/json',
        )
        self.assertEqual(resp_rechazado.status_code, 402)
        data_rech = resp_rechazado.json()
        self.assertFalse(data_rech['ok'])
        self.assertEqual(data_rech['codigo'], 'NP-402')
        self.producto.refresh_from_db()
        self.assertEqual(self.producto.stock, 5)
        self.assertEqual(Pedido.objects.count(), 0)

        # 3. Escenario aprobado con tarjeta -> 201, referencia NT-PAY- y descuenta stock
        resp_aprobado = self.client.post(
            url_api,
            data=json.dumps({
                'direccion_entrega': 'Calle 50 # 45-20, Medellin',
                'metodo_pago': 'tarjeta',
                'escenario_pago': 'aprobado',
                'items': [{'tipo': 'producto', 'id': self.producto.pk, 'cantidad': 1}],
            }),
            content_type='application/json',
        )
        self.assertEqual(resp_aprobado.status_code, 201)
        data_apr = resp_aprobado.json()
        self.assertTrue(data_apr['ok'])
        self.assertTrue(data_apr['referencia_pago'].startswith('NT-PAY-'))
        self.assertEqual(data_apr['metodo_pago'], Pedido.METODO_TARJETA)
        self.assertEqual(data_apr['estado_pago'], Pedido.PAGO_APROBADO)
        self.producto.refresh_from_db()
        self.assertEqual(self.producto.stock, 4)

        # 4. Escenario pendiente_verificacion con PSE -> 201, referencia única visible en dashboard_cliente
        resp_pse = self.client.post(
            url_api,
            data=json.dumps({
                'direccion_entrega': 'Carrera 80 # 30-10, Medellin',
                'metodo_pago': 'pse',
                'escenario_pago': 'pendiente_verificacion',
                'items': [{'tipo': 'servicio', 'id': self.servicio.pk, 'cantidad': 1}],
            }),
            content_type='application/json',
        )
        self.assertEqual(resp_pse.status_code, 201)
        data_pse = resp_pse.json()
        self.assertEqual(data_pse['metodo_pago'], Pedido.METODO_PSE)
        self.assertEqual(data_pse['estado_pago'], Pedido.PAGO_PENDIENTE)
        self.assertTrue(data_pse['referencia_pago'].startswith('NT-PAY-'))
        self.assertNotEqual(data_pse['referencia_pago'], data_apr['referencia_pago'])

        resp_cli = self.client.get(reverse('ventas:dashboard_cliente'))
        self.assertEqual(resp_cli.status_code, 200)
        self.assertContains(resp_cli, data_pse['referencia_pago'])
        self.assertContains(resp_cli, 'PSE Simulado')

    def test_api_citas_disponibilidad_agendamiento_bloqueo_y_cancelacion(self):
        url_disp = reverse('ventas:api_citas_disponibilidad')
        url_agendar = reverse('ventas:api_citas_agendar')
        hoy = timezone.localdate()
        dia_1 = hoy + timedelta(days=1)
        dia_2 = hoy + timedelta(days=2)
        mes_d1 = f'{dia_1.year:04d}-{dia_1.month:02d}'

        # 1. Rechaza fecha pasada y domicilio sin dirección válida
        resp_pasada = self.client.post(
            url_agendar,
            data=json.dumps({
                'servicio_id': self.servicio.pk,
                'nombre_cliente': 'Laura Gómez',
                'correo_cliente': 'laura@novatech.com',
                'telefono_cliente': '3001234567',
                'modalidad': 'domicilio',
                'direccion': 'Calle 10 # 20-30',
                'fecha_cita': (hoy - timedelta(days=1)).isoformat(),
            }),
            content_type='application/json',
        )
        self.assertEqual(resp_pasada.status_code, 400)

        resp_sin_dir = self.client.post(
            url_agendar,
            data=json.dumps({
                'servicio_id': self.servicio.pk,
                'nombre_cliente': 'Laura Gómez',
                'correo_cliente': 'laura@novatech.com',
                'telefono_cliente': '3001234567',
                'modalidad': 'domicilio',
                'direccion': '12',
                'fecha_cita': dia_1.isoformat(),
            }),
            content_type='application/json',
        )
        self.assertEqual(resp_sin_dir.status_code, 400)

        # 1b. Pago rechazado en NovaPay Sandbox (402) NO crea cita ni bloquea día
        resp_rech = self.client.post(
            url_agendar,
            data=json.dumps({
                'servicio_id': self.servicio.pk,
                'nombre_cliente': 'Laura Gómez',
                'correo_cliente': 'laura@novatech.com',
                'telefono_cliente': '3001234567',
                'modalidad': 'domicilio',
                'direccion': 'Calle 10 # 20-30, Medellín',
                'fecha_cita': dia_1.isoformat(),
                'metodo_pago': 'tarjeta',
                'escenario_pago': 'rechazado',
            }),
            content_type='application/json',
        )
        self.assertEqual(resp_rech.status_code, 402)
        self.assertEqual(resp_rech.json()['codigo'], 'NP-402')
        self.assertEqual(CitaServicio.objects.count(), 0)
        self.assertNotIn(dia_1.isoformat(), self.client.get(url_disp, {'mes': mes_d1}).json()['dias_bloqueados'])

        # 2. Agenda cita válida a domicilio con pago aprobado -> 201, referencia NT-PAY- y bloquea ese día
        self.client.force_login(self.cliente)
        resp_ok1 = self.client.post(
            url_agendar,
            data=json.dumps({
                'servicio_id': self.servicio.pk,
                'nombre_cliente': 'Cliente Ventas',
                'correo_cliente': self.cliente.email,
                'telefono_cliente': '3023334455',
                'modalidad': 'domicilio',
                'direccion': 'Carrera 43A # 14-30, Medellín',
                'fecha_cita': dia_1.isoformat(),
                'observaciones': 'Portátil lento al iniciar',
                'metodo_pago': 'nequi',
                'escenario_pago': 'aprobado',
            }),
            content_type='application/json',
        )
        self.assertEqual(resp_ok1.status_code, 201)
        data_ok1 = resp_ok1.json()
        self.assertTrue(data_ok1['codigo_cita'].startswith('NT-CITA-'))
        self.assertTrue(data_ok1['referencia_pago'].startswith('NT-PAY-'))
        self.assertEqual(data_ok1['metodo_pago'], Pedido.METODO_NEQUI)

        resp_disp = self.client.get(url_disp, {'mes': mes_d1})
        self.assertEqual(resp_disp.status_code, 200)
        self.assertIn(dia_1.isoformat(), resp_disp.json()['dias_bloqueados'])

        # 3. Intentar agendar otra cita en el mismo día bloqueado -> 409
        resp_conflict = self.client.post(
            url_agendar,
            data=json.dumps({
                'servicio_id': self.servicio.pk,
                'nombre_cliente': 'Otro Usuario',
                'correo_cliente': 'otro@novatech.com',
                'telefono_cliente': '3112223344',
                'modalidad': 'tienda',
                'fecha_cita': dia_1.isoformat(),
            }),
            content_type='application/json',
        )
        self.assertEqual(resp_conflict.status_code, 409)
        self.assertEqual(resp_conflict.json()['codigo'], 'DIA_BLOQUEADO')
        self.assertEqual(CitaServicio.objects.count(), 1)

        # 4. Agendar otro día en punto físico (tienda) asigna dirección física de tienda
        resp_ok2 = self.client.post(
            url_agendar,
            data=json.dumps({
                'servicio_id': self.servicio.pk,
                'nombre_cliente': 'Cliente Ventas',
                'correo_cliente': self.cliente.email,
                'telefono_cliente': '3023334455',
                'modalidad': 'tienda',
                'fecha_cita': dia_2.isoformat(),
            }),
            content_type='application/json',
        )
        self.assertEqual(resp_ok2.status_code, 201)
        self.assertEqual(resp_ok2.json()['direccion'], CitaServicio.DIRECCION_TIENDA_FISICA)

        # 5. Cliente ve sus citas y NO puede cambiar estado; Empleado cancela y libera día_1
        resp_cli = self.client.get(reverse('ventas:dashboard_cliente'))
        self.assertContains(resp_cli, 'Mis Citas Técnicas')
        self.assertContains(resp_cli, data_ok1['codigo_cita'])

        cita_1_id = data_ok1['cita_id']
        resp_forbid = self.client.post(
            reverse('ventas:cambiar_estado_cita', args=[cita_1_id]),
            {'estado': CitaServicio.ESTADO_CANCELADA},
            follow=True,
        )
        self.assertContains(resp_forbid, 'No tienes permisos para acceder a esa sección')

        self.client.force_login(self.empleado)
        resp_emp = self.client.get(reverse('ventas:dashboard_empleado'))
        self.assertContains(resp_emp, 'Agenda de Citas Técnicas')
        self.assertContains(resp_emp, data_ok1['codigo_cita'])

        self.client.post(
            reverse('ventas:cambiar_estado_cita', args=[cita_1_id]),
            {'estado': CitaServicio.ESTADO_CANCELADA},
        )
        resp_disp_post = self.client.get(url_disp, {'mes': mes_d1})
        self.assertNotIn(dia_1.isoformat(), resp_disp_post.json()['dias_bloqueados'])

        # Admin también visualiza la agenda
        self.client.force_login(self.admin)
        self.assertContains(self.client.get(reverse('ventas:dashboard_admin')), 'Agenda de Citas Técnicas')
