from decimal import Decimal
from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand
from django.db import transaction

from catalogo.models import Categoria, Producto, Servicio
from core.models import MensajeContacto
from usuarios.models import Usuario
from ventas.models import DetallePedido, Pedido


class Command(BaseCommand):
    """Pobla datos iniciales de prueba para NovaTech de forma idempotente."""

    help = 'Carga usuarios, categorías, productos, servicios, pedidos y contacto iniciales.'

    @transaction.atomic
    def handle(self, *args, **options):
        usuarios_creados = self._crear_usuarios()
        categorias = self._crear_categorias()
        productos = self._crear_productos(categorias)
        servicios = self._crear_servicios()
        self._crear_pedidos(usuarios_creados['cliente'], productos, servicios)
        self._crear_mensaje_contacto()

        self.stdout.write(
            self.style.SUCCESS(
                'Seed de NovaTech ejecutado correctamente '
                f'(Usuarios: {Usuario.objects.count()}, '
                f'Categorías: {Categoria.objects.count()}, '
                f'Productos: {Producto.objects.count()}, '
                f'Servicios: {Servicio.objects.count()}, '
                f'Pedidos: {Pedido.objects.count()}, '
                f'Detalles: {DetallePedido.objects.count()}, '
                f'Mensajes: {MensajeContacto.objects.count()}).'
            )
        )

    def _crear_usuarios(self):
        datos_usuarios = [
            {
                'clave_rol': 'admin',
                'username': 'admin_novatech',
                'email': 'admin@novatech.com',
                'first_name': 'Carlos',
                'last_name': 'Mendoza',
                'documento': '1000100101',
                'telefono': '3001112233',
                'direccion': 'Calle 50 # 45-20, Medellin',
                'rol': Usuario.ROL_ADMIN,
                'is_staff': True,
                'is_superuser': True,
                'password_plana': 'AdminNova2026!',
            },
            {
                'clave_rol': 'empleado',
                'username': 'empleado_tech',
                'email': 'empleado@novatech.com',
                'first_name': 'Laura',
                'last_name': 'Gomez',
                'documento': '1000200202',
                'telefono': '3012223344',
                'direccion': 'Carrera 43A # 14-30, Medellin',
                'rol': Usuario.ROL_EMPLEADO,
                'is_staff': False,
                'is_superuser': False,
                'password_plana': 'EmpleNova2026!',
            },
            {
                'clave_rol': 'cliente',
                'username': 'cliente_demo',
                'email': 'cliente@novatech.com',
                'first_name': 'Andres',
                'last_name': 'Rojas',
                'documento': '1000300303',
                'telefono': '3023334455',
                'direccion': 'Circular 4 # 70-15, Medellin',
                'rol': Usuario.ROL_CLIENTE,
                'is_staff': False,
                'is_superuser': False,
                'password_plana': 'ClienNova2026!',
            },
        ]

        resultado = {}
        for item in datos_usuarios:
            usuario, creado = Usuario.objects.get_or_create(
                username=item['username'],
                defaults={
                    'email': item['email'],
                    'first_name': item['first_name'],
                    'last_name': item['last_name'],
                    'documento': item['documento'],
                    'telefono': item['telefono'],
                    'direccion': item['direccion'],
                    'rol': item['rol'],
                    'is_staff': item['is_staff'],
                    'is_superuser': item['is_superuser'],
                    'acepto_datos': True,
                    'is_active': True,
                },
            )
            if creado:
                usuario.set_password(item['password_plana'])
                usuario.save()
            resultado[item['clave_rol']] = usuario
        return resultado

    def _crear_categorias(self):
        datos_categorias = [
            ('Laptops', 'Portátiles empresariales, ultrabooks y equipos para desarrollo.'),
            ('Periféricos', 'Teclados mecánicos, mouse ergonómicos, diademas y webcams.'),
            ('Componentes', 'Unidades SSD NVMe, memorias RAM, fuentes y tarjetas gráficas.'),
            ('Monitores', 'Pantallas IPS, QHD y 4K para productividad y diseño.'),
            ('Redes y Conectividad', 'Routers Wi-Fi 6, switches gigabit y cableado estructurado.'),
        ]
        mapa = {}
        for nombre, descripcion in datos_categorias:
            cat, _ = Categoria.objects.get_or_create(
                nombre=nombre,
                defaults={'descripcion': descripcion, 'is_active': True},
            )
            mapa[nombre] = cat
        return mapa

    def _crear_productos(self, categorias):
        datos_productos = [
            (
                'Laptops',
                'Laptop NovaBook Pro 14"',
                'Procesador Intel Core i7, 16 GB RAM DDR5, SSD NVMe 512 GB y pantalla FHD IPS.',
                Decimal('3850000.00'),
                8,
                'productos/novabook-pro-14.png',
            ),
            (
                'Laptops',
                'Ultrabook ZenWork 15 Ryzen 7',
                'Equipo ligero en aluminio con Ryzen 7, 16 GB RAM y 1 TB SSD NVMe.',
                Decimal('4290000.00'),
                5,
                'productos/ultrabook-zenwork-15.png',
            ),
            (
                'Periféricos',
                'Teclado Mecánico NovaKey RGB',
                'Teclado mecánico TKL con switches táctiles silenciosos y retroiluminación LED.',
                Decimal('285000.00'),
                20,
                'productos/teclado-novakey-rgb.png',
            ),
            (
                'Periféricos',
                'Mouse Inalámbrico ErgoPro',
                'Sensor óptico de 4000 DPI, conexión dual Bluetooth y receptor USB 2.4 GHz.',
                Decimal('165000.00'),
                25,
                'productos/mouse-ergopro.png',
            ),
            (
                'Componentes',
                'SSD NVMe PCIe 4.0 1 TB',
                'Unidad de estado sólido M.2 con lectura de hasta 5000 MB/s para alto rendimiento.',
                Decimal('390000.00'),
                15,
                'productos/ssd-nvme-1tb.png',
            ),
            (
                'Monitores',
                'Monitor IPS 27" QHD 100Hz',
                'Resolución 2560x1440, bordes ultrafinos, entrada HDMI/DisplayPort y filtro azul.',
                Decimal('1120000.00'),
                10,
                'productos/monitor-ips-27-qhd.png',
            ),
        ]
        mapa = {}
        media_root = Path(settings.MEDIA_ROOT)
        for cat_nombre, nombre, descripcion, precio, stock, rel_img in datos_productos:
            imagen_val = rel_img if (media_root / rel_img).exists() else ''
            prod, _ = Producto.objects.get_or_create(
                nombre=nombre,
                defaults={
                    'categoria': categorias[cat_nombre],
                    'descripcion': descripcion,
                    'precio': precio,
                    'stock': stock,
                    'imagen': imagen_val,
                    'is_active': True,
                },
            )
            if not prod.imagen and imagen_val:
                prod.imagen = imagen_val
                prod.save(update_fields=['imagen'])
            mapa[nombre] = prod
        return mapa

    def _crear_servicios(self):
        datos_servicios = [
            (
                'Mantenimiento Preventivo Completo',
                'Limpieza interna ultrasónica, cambio de pasta térmica de alto rendimiento y diagnóstico.',
                Decimal('95000.00'),
                '2 horas',
                'servicios/mantenimiento-preventivo.png',
            ),
            (
                'Formateo y Optimización de Sistema',
                'Instalación limpia de sistema operativo, respaldo de datos, drivers oficiales y suite básica.',
                Decimal('120000.00'),
                '3 horas',
                'servicios/formateo-optimizacion.png',
            ),
            (
                'Actualización SSD + Clonación de Datos',
                'Instalación física de unidad SSD o memoria RAM y migración exacta del sistema sin pérdida.',
                Decimal('110000.00'),
                '2 horas',
                'servicios/actualizacion-ssd.png',
            ),
            (
                'Configuración de Red Wi-Fi Empresarial',
                'Instalación de router o access point, segmentación segura y optimización de cobertura.',
                Decimal('180000.00'),
                '4 horas',
                'servicios/red-wifi-empresarial.png',
            ),
        ]
        mapa = {}
        media_root = Path(settings.MEDIA_ROOT)
        for nombre, descripcion, tarifa, duracion, rel_img in datos_servicios:
            imagen_val = rel_img if (media_root / rel_img).exists() else ''
            serv, _ = Servicio.objects.get_or_create(
                nombre=nombre,
                defaults={
                    'descripcion': descripcion,
                    'tarifa': tarifa,
                    'duracion_estimada': duracion,
                    'imagen': imagen_val,
                    'is_active': True,
                },
            )
            if not serv.imagen and imagen_val:
                serv.imagen = imagen_val
                serv.save(update_fields=['imagen'])
            mapa[nombre] = serv
        return mapa

    def _crear_pedidos(self, cliente, productos, servicios):
        if Pedido.objects.filter(cliente=cliente).exists():
            return

        especificaciones = [
            {
                'estado': Pedido.ESTADO_ENTREGADO,
                'direccion': 'Circular 4 # 70-15, Medellin',
                'observaciones': 'Pedido semilla #1 entregado en recepción.',
                'items': [
                    (DetallePedido.TIPO_PRODUCTO, productos['Teclado Mecánico NovaKey RGB'], None, 1),
                    (DetallePedido.TIPO_PRODUCTO, productos['Mouse Inalámbrico ErgoPro'], None, 2),
                ],
            },
            {
                'estado': Pedido.ESTADO_EN_PROCESO,
                'direccion': 'Circular 4 # 70-15, Medellin',
                'observaciones': 'Pedido semilla #2 con actualización SSD en laboratorio.',
                'items': [
                    (DetallePedido.TIPO_PRODUCTO, productos['SSD NVMe PCIe 4.0 1 TB'], None, 1),
                    (DetallePedido.TIPO_SERVICIO, None, servicios['Actualización SSD + Clonación de Datos'], 1),
                ],
            },
            {
                'estado': Pedido.ESTADO_PENDIENTE,
                'direccion': 'Circular 4 # 70-15, Medellin',
                'observaciones': 'Pedido semilla #3 pendiente de alistamiento.',
                'items': [
                    (DetallePedido.TIPO_PRODUCTO, productos['Monitor IPS 27" QHD 100Hz'], None, 1),
                    (DetallePedido.TIPO_SERVICIO, None, servicios['Mantenimiento Preventivo Completo'], 1),
                ],
            },
        ]

        for spec in especificaciones:
            pedido = Pedido.objects.create(
                cliente=cliente,
                estado=spec['estado'],
                direccion_entrega=spec['direccion'],
                observaciones=spec['observaciones'],
                total=Decimal('0.00'),
            )
            total_pedido = Decimal('0.00')
            for tipo_item, prod, serv, cantidad in spec['items']:
                if tipo_item == DetallePedido.TIPO_PRODUCTO:
                    nombre_snap = prod.nombre
                    precio_unit = prod.precio
                else:
                    nombre_snap = serv.nombre
                    precio_unit = serv.tarifa

                subtotal = precio_unit * cantidad
                DetallePedido.objects.create(
                    pedido=pedido,
                    tipo_item=tipo_item,
                    producto=prod,
                    servicio=serv,
                    nombre_item_snapshot=nombre_snap,
                    cantidad=cantidad,
                    precio_unitario=precio_unit,
                    subtotal=subtotal,
                )
                total_pedido += subtotal

            pedido.total = total_pedido
            pedido.save(update_fields=['total'])

    def _crear_mensaje_contacto(self):
        MensajeContacto.objects.get_or_create(
            correo='contacto.prueba@novatech.com',
            asunto='Cotización equipos corporativos',
            defaults={
                'nombre': 'Mariana Restrepo',
                'mensaje': 'Hola, requerimos cotización de 5 laptops NovaBook Pro para oficina en Medellín.',
                'leido': False,
            },
        )
