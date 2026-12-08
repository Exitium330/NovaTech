-- ===========================================================================
-- Proyecto NovaTech — Script SQL Entregable de Base de Datos (MySQL / MariaDB)
-- Generado: 2026-12-08 12:53:58 (Hora local Colombia)
-- Motor recomendado: InnoDB | Charset: utf8mb4 | Collation: utf8mb4_unicode_ci
-- ===========================================================================
--
-- ESTRUCTURA DE TABLAS DE NEGOCIO (8 tablas):
--   1. usuarios_usuario       -> Usuarios con rol (admin, empleado, cliente)
--   2. catalogo_categoria     -> Categorías de productos
--   3. catalogo_producto      -> Productos (FK categoria_id -> catalogo_categoria.id)
--   4. catalogo_servicio      -> Servicios técnicos especializados
--   5. ventas_pedido          -> Pedidos (FK cliente_id -> usuarios_usuario.id)
--   6. ventas_detallepedido   -> Líneas de pedido (FK pedido_id, producto_id, servicio_id)
--   7. ventas_citaservicio    -> Citas técnicas (FK servicio_id, cliente_id)
--   8. core_mensajecontacto   -> Mensajes del formulario Contáctenos
--
-- CREDENCIALES DE PRUEBA INCLUIDAS (contraseñas hasheadas con pbkdf2_sha256):
--   * admin_novatech  (admin@novatech.com)    -> AdminNova2026!   [Rol: admin]
--   * empleado_tech   (empleado@novatech.com) -> EmpleNova2026!   [Rol: empleado]
--   * cliente_demo    (cliente@novatech.com)  -> ClienNova2026!   [Rol: cliente]
--
-- INSTRUCCIONES DE IMPORTACIÓN:
--   * phpMyAdmin: pestaña 'Importar' -> seleccionar database.sql -> Continuar.
--   * Consola Windows (XAMPP): & "C:\xampp\mysql\bin\mysql.exe" -u root < database.sql
--   * Consola Linux (MariaDB): mariadb -u root < database.sql
-- ===========================================================================

SET NAMES utf8mb4;
SET TIME_ZONE = '+00:00';
SET FOREIGN_KEY_CHECKS = 0;
SET SQL_MODE = 'NO_AUTO_VALUE_ON_ZERO';

CREATE DATABASE IF NOT EXISTS `novatech_db`
  DEFAULT CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;
USE `novatech_db`;

-- ===========================================================================
-- SECCIÓN A: TABLAS DE NEGOCIO (8)
-- ===========================================================================

-- ---------------------------------------------------------------------------
-- Tabla: `usuarios_usuario` — Usuarios del sistema (clientes, empleados y administradores)
-- ---------------------------------------------------------------------------
DROP TABLE IF EXISTS `usuarios_usuario`;
CREATE TABLE `usuarios_usuario` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `password` varchar(128) NOT NULL,
  `last_login` datetime(6) DEFAULT NULL,
  `is_superuser` tinyint(1) NOT NULL,
  `is_staff` tinyint(1) NOT NULL,
  `is_active` tinyint(1) NOT NULL,
  `date_joined` datetime(6) NOT NULL,
  `username` varchar(20) NOT NULL,
  `email` varchar(40) NOT NULL,
  `first_name` varchar(30) NOT NULL,
  `last_name` varchar(30) NOT NULL,
  `documento` varchar(15) NOT NULL,
  `telefono` varchar(12) NOT NULL,
  `direccion` varchar(50) NOT NULL,
  `rol` varchar(15) NOT NULL,
  `acepto_datos` tinyint(1) NOT NULL,
  `avatar` varchar(100) DEFAULT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `username` (`username`),
  UNIQUE KEY `email` (`email`),
  UNIQUE KEY `documento` (`documento`)
) ENGINE=InnoDB AUTO_INCREMENT=5 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

INSERT INTO `usuarios_usuario` (`id`, `password`, `last_login`, `is_superuser`, `is_staff`, `is_active`, `date_joined`, `username`, `email`, `first_name`, `last_name`, `documento`, `telefono`, `direccion`, `rol`, `acepto_datos`, `avatar`) VALUES
  (1, 'pbkdf2_sha256$600000$JL8IoMUNaoZO0iddxiyStz$zuqJ8Xu4kl+eUkt0sdRF+gfwnq1bVlSpGpZpecZojNQ=', '2026-12-08 17:51:02.726080', 1, 1, 1, '2026-12-01 20:21:11.018484', 'admin_novatech', 'admin@novatech.com', 'Raúl', 'Vélez', '1000100101', '3001112233', 'Calle 50 # 45-20, Medellin', 'admin', 1, ''),
  (2, 'pbkdf2_sha256$600000$IetcwMFMIMGycyRMB1XDzL$rf4GIBUdSGdtE8tbB0ymlJFXI+7mGXd73lAEziBhtGE=', '2026-12-02 01:20:41.917215', 0, 0, 1, '2026-12-01 20:21:11.238998', 'empleado_tech', 'empleado@novatech.com', 'Laura', 'Gomez', '1000200202', '3012223344', 'Carrera 43A # 14-30, Medellin', 'empleado', 1, NULL),
  (3, 'pbkdf2_sha256$600000$LrHSKYr2d0ymO0n9naM8wl$hpsIRl6Sy/5Zhgm77Zr6t5k8OtJ+qb4x1YhtUK46RVM=', '2026-12-02 01:23:18.320973', 0, 0, 1, '2026-12-01 20:21:11.449650', 'cliente_demo', 'cliente@novatech.com', 'Andres', 'Rojas', '1000300303', '3023334455', 'Circular 4 # 70-15, Medellin', 'cliente', 1, NULL),
  (4, 'pbkdf2_sha256$600000$EnNeKqNafAe6RZg50LBNUn$mYJMoWPL7H2md2RskHWL4IAwr0Iyed06ynX/0lOJ17E=', '2026-12-08 17:47:32.326229', 0, 0, 1, '2026-12-06 22:25:52.142742', 'Andres_Tech', 'andrestech@gmail.com', 'Andres', 'Cano', '123456745', '3002345434', 'Calle Fake #2-34', 'cliente', 1, '');

-- ---------------------------------------------------------------------------
-- Tabla: `catalogo_categoria` — Categorías de productos tecnológicos
-- ---------------------------------------------------------------------------
DROP TABLE IF EXISTS `catalogo_categoria`;
CREATE TABLE `catalogo_categoria` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `nombre` varchar(80) NOT NULL,
  `descripcion` longtext NOT NULL,
  `is_active` tinyint(1) NOT NULL,
  `created_at` datetime(6) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `nombre` (`nombre`)
) ENGINE=InnoDB AUTO_INCREMENT=6 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

INSERT INTO `catalogo_categoria` (`id`, `nombre`, `descripcion`, `is_active`, `created_at`) VALUES
  (1, 'Laptops', 'Portátiles empresariales, ultrabooks y equipos para desarrollo.', 1, '2026-12-01 20:21:11.660492'),
  (2, 'Periféricos', 'Teclados mecánicos, mouse ergonómicos, diademas y webcams.', 1, '2026-12-01 20:21:11.661394'),
  (3, 'Componentes', 'Unidades SSD NVMe, memorias RAM, fuentes y tarjetas gráficas.', 1, '2026-12-01 20:21:11.662161'),
  (4, 'Monitores', 'Pantallas IPS, QHD y 4K para productividad y diseño.', 1, '2026-12-01 20:21:11.662852'),
  (5, 'Redes y Conectividad', 'Routers Wi-Fi 6, switches gigabit y cableado estructurado.', 1, '2026-12-01 20:21:11.663639');

-- ---------------------------------------------------------------------------
-- Tabla: `catalogo_producto` — Catálogo de productos físicos e inventario
-- ---------------------------------------------------------------------------
DROP TABLE IF EXISTS `catalogo_producto`;
CREATE TABLE `catalogo_producto` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `nombre` varchar(120) NOT NULL,
  `descripcion` longtext NOT NULL,
  `precio` decimal(12,2) NOT NULL,
  `stock` int(10) unsigned NOT NULL CHECK (`stock` >= 0),
  `imagen` varchar(100) DEFAULT NULL,
  `is_active` tinyint(1) NOT NULL,
  `created_at` datetime(6) NOT NULL,
  `categoria_id` bigint(20) NOT NULL,
  PRIMARY KEY (`id`),
  KEY `catalogo_producto_categoria_id_19eecf17_fk_catalogo_categoria_id` (`categoria_id`),
  CONSTRAINT `catalogo_producto_categoria_id_19eecf17_fk_catalogo_categoria_id` FOREIGN KEY (`categoria_id`) REFERENCES `catalogo_categoria` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=7 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

INSERT INTO `catalogo_producto` (`id`, `nombre`, `descripcion`, `precio`, `stock`, `imagen`, `is_active`, `created_at`, `categoria_id`) VALUES
  (1, 'Laptop NovaBook Pro 14\"', 'Procesador Intel Core i7, 16 GB RAM DDR5, SSD NVMe 512 GB y pantalla FHD IPS.', 3850000.00, 7, 'productos/novabook-pro-14.png', 1, '2026-12-01 20:21:11.665055', 1),
  (2, 'Ultrabook ZenWork 15 Ryzen 7', 'Equipo ligero en aluminio con Ryzen 7, 16 GB RAM y 1 TB SSD NVMe.', 4290000.00, 5, 'productos/ultrabook-zenwork-15.png', 1, '2026-12-01 20:21:11.666075', 1),
  (3, 'Teclado Mecánico NovaKey RGB', 'Teclado mecánico TKL con switches táctiles silenciosos y retroiluminación LED.', 285000.00, 19, 'productos/teclado-novakey-rgb.png', 1, '2026-12-01 20:21:11.666924', 2),
  (4, 'Mouse Inalámbrico ErgoPro', 'Sensor óptico de 4000 DPI, conexión dual Bluetooth y receptor USB 2.4 GHz.', 165000.00, 24, 'productos/mouse-ergopro.png', 1, '2026-12-01 20:21:11.667791', 2),
  (5, 'SSD NVMe PCIe 4.0 1 TB', 'Unidad de estado sólido M.2 con lectura de hasta 5000 MB/s para alto rendimiento.', 420000.00, 14, 'productos/ssd-nvme-1tb.png', 1, '2026-12-01 20:21:11.668628', 3),
  (6, 'Monitor IPS 27\" QHD 144Hz', 'Resolución 2560x1440, bordes ultrafinos, entrada HDMI/DisplayPort y filtro azul.', 760000.00, 0, 'productos/monitor-ips-27-qhd.png', 1, '2026-12-01 20:21:11.669464', 4);

-- ---------------------------------------------------------------------------
-- Tabla: `catalogo_servicio` — Catálogo de servicios técnicos especializados
-- ---------------------------------------------------------------------------
DROP TABLE IF EXISTS `catalogo_servicio`;
CREATE TABLE `catalogo_servicio` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `nombre` varchar(120) NOT NULL,
  `descripcion` longtext NOT NULL,
  `tarifa` decimal(12,2) NOT NULL,
  `duracion_estimada` varchar(50) NOT NULL,
  `imagen` varchar(100) DEFAULT NULL,
  `is_active` tinyint(1) NOT NULL,
  `created_at` datetime(6) NOT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=5 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

INSERT INTO `catalogo_servicio` (`id`, `nombre`, `descripcion`, `tarifa`, `duracion_estimada`, `imagen`, `is_active`, `created_at`) VALUES
  (1, 'Mantenimiento Preventivo Completo', 'Limpieza interna ultrasónica, cambio de pasta térmica de alto rendimiento y diagnóstico.', 95000.00, '2 horas', 'servicios/mantenimiento-preventivo.png', 1, '2026-12-01 20:21:11.670709'),
  (2, 'Formateo y Optimización de Sistema', 'Instalación limpia de sistema operativo, respaldo de datos, drivers oficiales y suite básica.', 120000.00, '3 horas', 'servicios/formateo-optimizacion.png', 1, '2026-12-01 20:21:11.671488'),
  (3, 'Actualización SSD + Clonación de Datos', 'Instalación física de unidad SSD o memoria RAM y migración exacta del sistema sin pérdida.', 110000.00, '2 horas', 'servicios/actualizacion-ssd.png', 1, '2026-12-01 20:21:11.672289'),
  (4, 'Configuración de Red Wi-Fi Empresarial', 'Instalación de router o access point, segmentación segura y optimización de cobertura.', 180000.00, '4 horas', 'servicios/red-wifi-empresarial.png', 1, '2026-12-01 20:21:11.673080');

-- ---------------------------------------------------------------------------
-- Tabla: `ventas_pedido` — Pedidos de productos físicos y pagos NovaPay
-- ---------------------------------------------------------------------------
DROP TABLE IF EXISTS `ventas_pedido`;
CREATE TABLE `ventas_pedido` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `fecha_pedido` datetime(6) NOT NULL,
  `estado` varchar(20) NOT NULL,
  `direccion_entrega` varchar(150) NOT NULL,
  `observaciones` longtext NOT NULL,
  `total` decimal(12,2) NOT NULL,
  `cliente_id` bigint(20) NOT NULL,
  `estado_pago` varchar(25) NOT NULL,
  `metodo_pago` varchar(20) NOT NULL,
  `referencia_pago` varchar(32) NOT NULL,
  PRIMARY KEY (`id`),
  KEY `ventas_pedido_cliente_id_a0af3b9c_fk_usuarios_usuario_id` (`cliente_id`),
  KEY `ventas_pedido_referencia_pago_6eb5dc67` (`referencia_pago`),
  CONSTRAINT `ventas_pedido_cliente_id_a0af3b9c_fk_usuarios_usuario_id` FOREIGN KEY (`cliente_id`) REFERENCES `usuarios_usuario` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=9 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

INSERT INTO `ventas_pedido` (`id`, `fecha_pedido`, `estado`, `direccion_entrega`, `observaciones`, `total`, `cliente_id`, `estado_pago`, `metodo_pago`, `referencia_pago`) VALUES
  (1, '2026-12-01 20:21:11.674284', 'entregado', 'Circular 4 # 70-15, Medellin', 'Pedido semilla #1 entregado en recepción.', 615000.00, 3, 'aprobado', 'tarjeta', ''),
  (2, '2026-12-01 20:21:11.676086', 'en_proceso', 'Circular 4 # 70-15, Medellin', 'Pedido semilla #2 con actualización SSD en laboratorio.', 500000.00, 3, 'aprobado', 'tarjeta', ''),
  (3, '2026-12-01 20:21:11.677069', 'pendiente', 'Circular 4 # 70-15, Medellin', 'Pedido semilla #3 pendiente de alistamiento.', 1215000.00, 3, 'aprobado', 'tarjeta', ''),
  (4, '2026-12-01 21:06:17.454836', 'en_proceso', 'Circular 4 # 70-15, Medellin', '', 1510000.00, 3, 'aprobado', 'tarjeta', ''),
  (5, '2026-12-06 23:19:16.553186', 'pendiente', 'Calle Fake #2-34', '', 1210000.00, 4, 'aprobado', 'tarjeta', 'NT-PAY-20264D13'),
  (6, '2026-12-06 23:22:35.429030', 'pendiente', 'Calle Fake #2-34', '', 3850000.00, 4, 'aprobado', 'tarjeta', 'NT-PAY-20264982'),
  (7, '2026-12-08 17:24:10.453955', 'en_proceso', 'Calle Fake #2-34', '', 120000.00, 4, 'aprobado', 'tarjeta', 'NT-PAY-202618DD'),
  (8, '2026-12-08 17:38:17.384911', 'pendiente', 'Calle Fake #2-34', '', 110000.00, 4, 'aprobado', 'tarjeta', 'NT-PAY-202652A1');

-- ---------------------------------------------------------------------------
-- Tabla: `ventas_detallepedido` — Detalle de ítems por pedido con snapshot histórico
-- ---------------------------------------------------------------------------
DROP TABLE IF EXISTS `ventas_detallepedido`;
CREATE TABLE `ventas_detallepedido` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `tipo_item` varchar(15) NOT NULL,
  `nombre_item_snapshot` varchar(120) NOT NULL,
  `cantidad` int(10) unsigned NOT NULL CHECK (`cantidad` >= 0),
  `precio_unitario` decimal(12,2) NOT NULL,
  `subtotal` decimal(12,2) NOT NULL,
  `pedido_id` bigint(20) NOT NULL,
  `producto_id` bigint(20) DEFAULT NULL,
  `servicio_id` bigint(20) DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `ventas_detallepedido_pedido_id_fc93f642_fk_ventas_pedido_id` (`pedido_id`),
  KEY `ventas_detallepedido_producto_id_b36898a5_fk_catalogo_` (`producto_id`),
  KEY `ventas_detallepedido_servicio_id_c43724ea_fk_catalogo_` (`servicio_id`),
  CONSTRAINT `ventas_detallepedido_pedido_id_fc93f642_fk_ventas_pedido_id` FOREIGN KEY (`pedido_id`) REFERENCES `ventas_pedido` (`id`),
  CONSTRAINT `ventas_detallepedido_producto_id_b36898a5_fk_catalogo_` FOREIGN KEY (`producto_id`) REFERENCES `catalogo_producto` (`id`),
  CONSTRAINT `ventas_detallepedido_servicio_id_c43724ea_fk_catalogo_` FOREIGN KEY (`servicio_id`) REFERENCES `catalogo_servicio` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=15 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

INSERT INTO `ventas_detallepedido` (`id`, `tipo_item`, `nombre_item_snapshot`, `cantidad`, `precio_unitario`, `subtotal`, `pedido_id`, `producto_id`, `servicio_id`) VALUES
  (1, 'producto', 'Teclado Mecánico NovaKey RGB', 1, 285000.00, 285000.00, 1, 3, NULL),
  (2, 'producto', 'Mouse Inalámbrico ErgoPro', 2, 165000.00, 330000.00, 1, 4, NULL),
  (3, 'producto', 'SSD NVMe PCIe 4.0 1 TB', 1, 390000.00, 390000.00, 2, 5, NULL),
  (4, 'servicio', 'Actualización SSD + Clonación de Datos', 1, 110000.00, 110000.00, 2, NULL, 3),
  (5, 'producto', 'Monitor IPS 27\" QHD 100Hz', 1, 1120000.00, 1120000.00, 3, 6, NULL),
  (6, 'servicio', 'Mantenimiento Preventivo Completo', 1, 95000.00, 95000.00, 3, NULL, 1),
  (7, 'producto', 'SSD NVMe PCIe 4.0 1 TB', 1, 390000.00, 390000.00, 4, 5, NULL),
  (8, 'producto', 'Monitor IPS 27\" QHD 100Hz', 1, 1120000.00, 1120000.00, 4, 6, NULL),
  (9, 'producto', 'Monitor IPS 27\" QHD 144Hz', 1, 760000.00, 760000.00, 5, 6, NULL),
  (10, 'producto', 'Teclado Mecánico NovaKey RGB', 1, 285000.00, 285000.00, 5, 3, NULL),
  (11, 'producto', 'Mouse Inalámbrico ErgoPro', 1, 165000.00, 165000.00, 5, 4, NULL),
  (12, 'producto', 'Laptop NovaBook Pro 14\"', 1, 3850000.00, 3850000.00, 6, 1, NULL),
  (13, 'servicio', 'Formateo y Optimización de Sistema', 1, 120000.00, 120000.00, 7, NULL, 2),
  (14, 'servicio', 'Actualización SSD + Clonación de Datos', 1, 110000.00, 110000.00, 8, NULL, 3);

-- ---------------------------------------------------------------------------
-- Tabla: `ventas_citaservicio` — Citas técnicas agendadas por modalidad y fecha
-- ---------------------------------------------------------------------------
DROP TABLE IF EXISTS `ventas_citaservicio`;
CREATE TABLE `ventas_citaservicio` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `codigo_cita` varchar(24) NOT NULL,
  `nombre_cliente` varchar(80) NOT NULL,
  `correo_cliente` varchar(80) NOT NULL,
  `telefono_cliente` varchar(12) NOT NULL,
  `modalidad` varchar(15) NOT NULL,
  `direccion` varchar(160) NOT NULL,
  `fecha_cita` date NOT NULL,
  `observaciones` longtext NOT NULL,
  `tarifa_snapshot` decimal(12,2) NOT NULL,
  `estado` varchar(20) NOT NULL,
  `created_at` datetime(6) NOT NULL,
  `cliente_id` bigint(20) DEFAULT NULL,
  `servicio_id` bigint(20) NOT NULL,
  `estado_pago` varchar(25) NOT NULL,
  `metodo_pago` varchar(20) NOT NULL,
  `referencia_pago` varchar(32) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `codigo_cita` (`codigo_cita`),
  KEY `ventas_citaservicio_cliente_id_d3fb2166_fk_usuarios_usuario_id` (`cliente_id`),
  KEY `ventas_citaservicio_servicio_id_c53cbfaf_fk_catalogo_servicio_id` (`servicio_id`),
  KEY `ventas_citaservicio_fecha_cita_e75512d1` (`fecha_cita`),
  KEY `ventas_citaservicio_referencia_pago_9eea519b` (`referencia_pago`),
  CONSTRAINT `ventas_citaservicio_cliente_id_d3fb2166_fk_usuarios_usuario_id` FOREIGN KEY (`cliente_id`) REFERENCES `usuarios_usuario` (`id`),
  CONSTRAINT `ventas_citaservicio_servicio_id_c53cbfaf_fk_catalogo_servicio_id` FOREIGN KEY (`servicio_id`) REFERENCES `catalogo_servicio` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

INSERT INTO `ventas_citaservicio` (`id`, `codigo_cita`, `nombre_cliente`, `correo_cliente`, `telefono_cliente`, `modalidad`, `direccion`, `fecha_cita`, `observaciones`, `tarifa_snapshot`, `estado`, `created_at`, `cliente_id`, `servicio_id`, `estado_pago`, `metodo_pago`, `referencia_pago`) VALUES
  (1, 'NT-CITA-2026B799', 'Andres Cano', 'andrestech@gmail.com', '3002345434', 'tienda', 'Punto físico NovaTech — Calle 50 # 45-20, Medellín', '2026-12-10', 'Portátil lento', 120000.00, 'confirmada', '2026-12-08 17:46:31.943927', 4, 2, 'aprobado', 'tarjeta', 'NT-PAY-20260BA8');

-- ---------------------------------------------------------------------------
-- Tabla: `core_mensajecontacto` — Mensajes recibidos desde el formulario de contacto
-- ---------------------------------------------------------------------------
DROP TABLE IF EXISTS `core_mensajecontacto`;
CREATE TABLE `core_mensajecontacto` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `nombre` varchar(80) NOT NULL,
  `correo` varchar(80) NOT NULL,
  `asunto` varchar(120) NOT NULL,
  `mensaje` longtext NOT NULL,
  `leido` tinyint(1) NOT NULL,
  `created_at` datetime(6) NOT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

INSERT INTO `core_mensajecontacto` (`id`, `nombre`, `correo`, `asunto`, `mensaje`, `leido`, `created_at`) VALUES
  (1, 'Mariana Restrepo', 'contacto.prueba@novatech.com', 'Cotización equipos corporativos', 'Hola, requerimos cotización de 5 laptops NovaBook Pro para oficina en Medellín.', 1, '2026-12-01 20:21:11.679006');

-- ===========================================================================
-- SECCIÓN B: TABLAS DE SOPORTE DE DJANGO (8)
-- ===========================================================================

-- ---------------------------------------------------------------------------
-- Tabla: `django_content_type` — Registro interno de modelos para Django
-- ---------------------------------------------------------------------------
DROP TABLE IF EXISTS `django_content_type`;
CREATE TABLE `django_content_type` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `app_label` varchar(100) NOT NULL,
  `model` varchar(100) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `django_content_type_app_label_model_76bd3d3b_uniq` (`app_label`,`model`)
) ENGINE=InnoDB AUTO_INCREMENT=13 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

INSERT INTO `django_content_type` (`id`, `app_label`, `model`) VALUES
  (2, 'auth', 'group'),
  (1, 'auth', 'permission'),
  (7, 'catalogo', 'categoria'),
  (9, 'catalogo', 'producto'),
  (8, 'catalogo', 'servicio'),
  (3, 'contenttypes', 'contenttype'),
  (5, 'core', 'mensajecontacto'),
  (4, 'sessions', 'session'),
  (6, 'usuarios', 'usuario'),
  (12, 'ventas', 'citaservicio'),
  (11, 'ventas', 'detallepedido'),
  (10, 'ventas', 'pedido');

-- ---------------------------------------------------------------------------
-- Tabla: `auth_permission` — Permisos asociados a los modelos de Django
-- ---------------------------------------------------------------------------
DROP TABLE IF EXISTS `auth_permission`;
CREATE TABLE `auth_permission` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `name` varchar(255) NOT NULL,
  `content_type_id` int(11) NOT NULL,
  `codename` varchar(100) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `auth_permission_content_type_id_codename_01ab375a_uniq` (`content_type_id`,`codename`),
  CONSTRAINT `auth_permission_content_type_id_2f476e4b_fk_django_co` FOREIGN KEY (`content_type_id`) REFERENCES `django_content_type` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=49 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

INSERT INTO `auth_permission` (`id`, `name`, `content_type_id`, `codename`) VALUES
  (1, 'Can add permission', 1, 'add_permission'),
  (2, 'Can change permission', 1, 'change_permission'),
  (3, 'Can delete permission', 1, 'delete_permission'),
  (4, 'Can view permission', 1, 'view_permission'),
  (5, 'Can add group', 2, 'add_group'),
  (6, 'Can change group', 2, 'change_group'),
  (7, 'Can delete group', 2, 'delete_group'),
  (8, 'Can view group', 2, 'view_group'),
  (9, 'Can add content type', 3, 'add_contenttype'),
  (10, 'Can change content type', 3, 'change_contenttype'),
  (11, 'Can delete content type', 3, 'delete_contenttype'),
  (12, 'Can view content type', 3, 'view_contenttype'),
  (13, 'Can add session', 4, 'add_session'),
  (14, 'Can change session', 4, 'change_session'),
  (15, 'Can delete session', 4, 'delete_session'),
  (16, 'Can view session', 4, 'view_session'),
  (17, 'Can add Mensaje de Contacto', 5, 'add_mensajecontacto'),
  (18, 'Can change Mensaje de Contacto', 5, 'change_mensajecontacto'),
  (19, 'Can delete Mensaje de Contacto', 5, 'delete_mensajecontacto'),
  (20, 'Can view Mensaje de Contacto', 5, 'view_mensajecontacto'),
  (21, 'Can add Usuario', 6, 'add_usuario'),
  (22, 'Can change Usuario', 6, 'change_usuario'),
  (23, 'Can delete Usuario', 6, 'delete_usuario'),
  (24, 'Can view Usuario', 6, 'view_usuario'),
  (25, 'Can add Categoría', 7, 'add_categoria'),
  (26, 'Can change Categoría', 7, 'change_categoria'),
  (27, 'Can delete Categoría', 7, 'delete_categoria'),
  (28, 'Can view Categoría', 7, 'view_categoria'),
  (29, 'Can add Servicio', 8, 'add_servicio'),
  (30, 'Can change Servicio', 8, 'change_servicio'),
  (31, 'Can delete Servicio', 8, 'delete_servicio'),
  (32, 'Can view Servicio', 8, 'view_servicio'),
  (33, 'Can add Producto', 9, 'add_producto'),
  (34, 'Can change Producto', 9, 'change_producto'),
  (35, 'Can delete Producto', 9, 'delete_producto'),
  (36, 'Can view Producto', 9, 'view_producto'),
  (37, 'Can add Pedido', 10, 'add_pedido'),
  (38, 'Can change Pedido', 10, 'change_pedido'),
  (39, 'Can delete Pedido', 10, 'delete_pedido'),
  (40, 'Can view Pedido', 10, 'view_pedido'),
  (41, 'Can add Detalle de Pedido', 11, 'add_detallepedido'),
  (42, 'Can change Detalle de Pedido', 11, 'change_detallepedido'),
  (43, 'Can delete Detalle de Pedido', 11, 'delete_detallepedido'),
  (44, 'Can view Detalle de Pedido', 11, 'view_detallepedido'),
  (45, 'Can add Cita de Servicio', 12, 'add_citaservicio'),
  (46, 'Can change Cita de Servicio', 12, 'change_citaservicio'),
  (47, 'Can delete Cita de Servicio', 12, 'delete_citaservicio'),
  (48, 'Can view Cita de Servicio', 12, 'view_citaservicio');

-- ---------------------------------------------------------------------------
-- Tabla: `auth_group` — Grupos de permisos de Django
-- ---------------------------------------------------------------------------
DROP TABLE IF EXISTS `auth_group`;
CREATE TABLE `auth_group` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `name` varchar(150) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `name` (`name`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Sin registros iniciales en `auth_group`.

-- ---------------------------------------------------------------------------
-- Tabla: `auth_group_permissions` — Relación grupos-permisos de Django
-- ---------------------------------------------------------------------------
DROP TABLE IF EXISTS `auth_group_permissions`;
CREATE TABLE `auth_group_permissions` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `group_id` int(11) NOT NULL,
  `permission_id` int(11) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `auth_group_permissions_group_id_permission_id_0cd325b0_uniq` (`group_id`,`permission_id`),
  KEY `auth_group_permissio_permission_id_84c5c92e_fk_auth_perm` (`permission_id`),
  CONSTRAINT `auth_group_permissio_permission_id_84c5c92e_fk_auth_perm` FOREIGN KEY (`permission_id`) REFERENCES `auth_permission` (`id`),
  CONSTRAINT `auth_group_permissions_group_id_b120cbf9_fk_auth_group_id` FOREIGN KEY (`group_id`) REFERENCES `auth_group` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Sin registros iniciales en `auth_group_permissions`.

-- ---------------------------------------------------------------------------
-- Tabla: `usuarios_usuario_groups` — Relación usuarios-grupos de Django
-- ---------------------------------------------------------------------------
DROP TABLE IF EXISTS `usuarios_usuario_groups`;
CREATE TABLE `usuarios_usuario_groups` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `usuario_id` bigint(20) NOT NULL,
  `group_id` int(11) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `usuarios_usuario_groups_usuario_id_group_id_4ed5b09e_uniq` (`usuario_id`,`group_id`),
  KEY `usuarios_usuario_groups_group_id_e77f6dcf_fk_auth_group_id` (`group_id`),
  CONSTRAINT `usuarios_usuario_gro_usuario_id_7a34077f_fk_usuarios_` FOREIGN KEY (`usuario_id`) REFERENCES `usuarios_usuario` (`id`),
  CONSTRAINT `usuarios_usuario_groups_group_id_e77f6dcf_fk_auth_group_id` FOREIGN KEY (`group_id`) REFERENCES `auth_group` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Sin registros iniciales en `usuarios_usuario_groups`.

-- ---------------------------------------------------------------------------
-- Tabla: `usuarios_usuario_user_permissions` — Relación usuarios-permisos directos
-- ---------------------------------------------------------------------------
DROP TABLE IF EXISTS `usuarios_usuario_user_permissions`;
CREATE TABLE `usuarios_usuario_user_permissions` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `usuario_id` bigint(20) NOT NULL,
  `permission_id` int(11) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `usuarios_usuario_user_pe_usuario_id_permission_id_217cadcd_uniq` (`usuario_id`,`permission_id`),
  KEY `usuarios_usuario_use_permission_id_4e5c0f2f_fk_auth_perm` (`permission_id`),
  CONSTRAINT `usuarios_usuario_use_permission_id_4e5c0f2f_fk_auth_perm` FOREIGN KEY (`permission_id`) REFERENCES `auth_permission` (`id`),
  CONSTRAINT `usuarios_usuario_use_usuario_id_60aeea80_fk_usuarios_` FOREIGN KEY (`usuario_id`) REFERENCES `usuarios_usuario` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Sin registros iniciales en `usuarios_usuario_user_permissions`.

-- ---------------------------------------------------------------------------
-- Tabla: `django_migrations` — Historial de migraciones aplicadas en novatech_db
-- ---------------------------------------------------------------------------
DROP TABLE IF EXISTS `django_migrations`;
CREATE TABLE `django_migrations` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `app` varchar(255) NOT NULL,
  `name` varchar(255) NOT NULL,
  `applied` datetime(6) NOT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=24 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

INSERT INTO `django_migrations` (`id`, `app`, `name`, `applied`) VALUES
  (1, 'contenttypes', '0001_initial', '2026-12-01 20:20:32.435948'),
  (2, 'contenttypes', '0002_remove_content_type_name', '2026-12-01 20:20:32.473359'),
  (3, 'auth', '0001_initial', '2026-12-01 20:20:32.606204'),
  (4, 'auth', '0002_alter_permission_name_max_length', '2026-12-01 20:20:32.619885'),
  (5, 'auth', '0003_alter_user_email_max_length', '2026-12-01 20:20:32.622572'),
  (6, 'auth', '0004_alter_user_username_opts', '2026-12-01 20:20:32.625159'),
  (7, 'auth', '0005_alter_user_last_login_null', '2026-12-01 20:20:32.628447'),
  (8, 'auth', '0006_require_contenttypes_0002', '2026-12-01 20:20:32.629724'),
  (9, 'auth', '0007_alter_validators_add_error_messages', '2026-12-01 20:20:32.632131'),
  (10, 'auth', '0008_alter_user_username_max_length', '2026-12-01 20:20:32.634582'),
  (11, 'auth', '0009_alter_user_last_name_max_length', '2026-12-01 20:20:32.639537'),
  (12, 'auth', '0010_alter_group_name_max_length', '2026-12-01 20:20:32.648308'),
  (13, 'auth', '0011_update_proxy_permissions', '2026-12-01 20:20:32.651372'),
  (14, 'auth', '0012_alter_user_first_name_max_length', '2026-12-01 20:20:32.653837'),
  (15, 'catalogo', '0001_initial', '2026-12-01 20:20:32.698680'),
  (16, 'core', '0001_initial', '2026-12-01 20:20:32.711037'),
  (17, 'sessions', '0001_initial', '2026-12-01 20:20:32.740327'),
  (18, 'usuarios', '0001_initial', '2026-12-01 20:20:32.867846'),
  (19, 'ventas', '0001_initial', '2026-12-01 20:20:32.985552'),
  (20, 'usuarios', '0002_usuario_avatar', '2026-12-06 22:06:46.484765'),
  (21, 'ventas', '0002_pedido_estado_pago_pedido_metodo_pago_and_more', '2026-12-06 23:04:51.478741'),
  (22, 'ventas', '0003_citaservicio', '2026-12-08 17:32:38.519677'),
  (23, 'ventas', '0004_citaservicio_estado_pago_citaservicio_metodo_pago_and_more', '2026-12-08 17:41:08.488108');

-- ---------------------------------------------------------------------------
-- Tabla: `django_session` — Tabla de sesiones (estructura sin sesiones activas)
-- ---------------------------------------------------------------------------
DROP TABLE IF EXISTS `django_session`;
CREATE TABLE `django_session` (
  `session_key` varchar(40) NOT NULL,
  `session_data` longtext NOT NULL,
  `expire_date` datetime(6) NOT NULL,
  PRIMARY KEY (`session_key`),
  KEY `django_session_expire_date_a5c62663` (`expire_date`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Tabla de sesiones exportada sin filas por seguridad (no exponer cookies activas).

SET FOREIGN_KEY_CHECKS = 1;
-- Fin de database.sql — NovaTech
