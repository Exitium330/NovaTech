/*M!999999\- enable the sandbox mode */ 
-- MariaDB dump 10.19  Distrib 10.11.19-MariaDB, for Win64 (AMD64)
--
-- Host: 127.0.0.1    Database: novatech_db
-- ------------------------------------------------------
-- Server version	10.11.19-MariaDB

/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8mb4 */;
/*!40103 SET @OLD_TIME_ZONE=@@TIME_ZONE */;
/*!40103 SET TIME_ZONE='+00:00' */;
/*!40014 SET @OLD_UNIQUE_CHECKS=@@UNIQUE_CHECKS, UNIQUE_CHECKS=0 */;
/*!40014 SET @OLD_FOREIGN_KEY_CHECKS=@@FOREIGN_KEY_CHECKS, FOREIGN_KEY_CHECKS=0 */;
/*!40101 SET @OLD_SQL_MODE=@@SQL_MODE, SQL_MODE='NO_AUTO_VALUE_ON_ZERO' */;
/*!40111 SET @OLD_SQL_NOTES=@@SQL_NOTES, SQL_NOTES=0 */;

--
-- Current Database: `novatech_db`
--

CREATE DATABASE /*!32312 IF NOT EXISTS*/ `novatech_db` /*!40100 DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci */;

USE `novatech_db`;

--
-- Table structure for table `auth_group`
--

DROP TABLE IF EXISTS `auth_group`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `auth_group` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `name` varchar(150) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `name` (`name`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `auth_group`
--

LOCK TABLES `auth_group` WRITE;
/*!40000 ALTER TABLE `auth_group` DISABLE KEYS */;
/*!40000 ALTER TABLE `auth_group` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `auth_group_permissions`
--

DROP TABLE IF EXISTS `auth_group_permissions`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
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
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `auth_group_permissions`
--

LOCK TABLES `auth_group_permissions` WRITE;
/*!40000 ALTER TABLE `auth_group_permissions` DISABLE KEYS */;
/*!40000 ALTER TABLE `auth_group_permissions` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `auth_permission`
--

DROP TABLE IF EXISTS `auth_permission`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `auth_permission` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `name` varchar(255) NOT NULL,
  `content_type_id` int(11) NOT NULL,
  `codename` varchar(100) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `auth_permission_content_type_id_codename_01ab375a_uniq` (`content_type_id`,`codename`),
  CONSTRAINT `auth_permission_content_type_id_2f476e4b_fk_django_co` FOREIGN KEY (`content_type_id`) REFERENCES `django_content_type` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=45 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `auth_permission`
--

LOCK TABLES `auth_permission` WRITE;
/*!40000 ALTER TABLE `auth_permission` DISABLE KEYS */;
INSERT INTO `auth_permission` VALUES
(1,'Can add permission',1,'add_permission'),
(2,'Can change permission',1,'change_permission'),
(3,'Can delete permission',1,'delete_permission'),
(4,'Can view permission',1,'view_permission'),
(5,'Can add group',2,'add_group'),
(6,'Can change group',2,'change_group'),
(7,'Can delete group',2,'delete_group'),
(8,'Can view group',2,'view_group'),
(9,'Can add content type',3,'add_contenttype'),
(10,'Can change content type',3,'change_contenttype'),
(11,'Can delete content type',3,'delete_contenttype'),
(12,'Can view content type',3,'view_contenttype'),
(13,'Can add session',4,'add_session'),
(14,'Can change session',4,'change_session'),
(15,'Can delete session',4,'delete_session'),
(16,'Can view session',4,'view_session'),
(17,'Can add Mensaje de Contacto',5,'add_mensajecontacto'),
(18,'Can change Mensaje de Contacto',5,'change_mensajecontacto'),
(19,'Can delete Mensaje de Contacto',5,'delete_mensajecontacto'),
(20,'Can view Mensaje de Contacto',5,'view_mensajecontacto'),
(21,'Can add Usuario',6,'add_usuario'),
(22,'Can change Usuario',6,'change_usuario'),
(23,'Can delete Usuario',6,'delete_usuario'),
(24,'Can view Usuario',6,'view_usuario'),
(25,'Can add Categoría',7,'add_categoria'),
(26,'Can change Categoría',7,'change_categoria'),
(27,'Can delete Categoría',7,'delete_categoria'),
(28,'Can view Categoría',7,'view_categoria'),
(29,'Can add Servicio',8,'add_servicio'),
(30,'Can change Servicio',8,'change_servicio'),
(31,'Can delete Servicio',8,'delete_servicio'),
(32,'Can view Servicio',8,'view_servicio'),
(33,'Can add Producto',9,'add_producto'),
(34,'Can change Producto',9,'change_producto'),
(35,'Can delete Producto',9,'delete_producto'),
(36,'Can view Producto',9,'view_producto'),
(37,'Can add Pedido',10,'add_pedido'),
(38,'Can change Pedido',10,'change_pedido'),
(39,'Can delete Pedido',10,'delete_pedido'),
(40,'Can view Pedido',10,'view_pedido'),
(41,'Can add Detalle de Pedido',11,'add_detallepedido'),
(42,'Can change Detalle de Pedido',11,'change_detallepedido'),
(43,'Can delete Detalle de Pedido',11,'delete_detallepedido'),
(44,'Can view Detalle de Pedido',11,'view_detallepedido');
/*!40000 ALTER TABLE `auth_permission` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `catalogo_categoria`
--

DROP TABLE IF EXISTS `catalogo_categoria`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `catalogo_categoria` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `nombre` varchar(80) NOT NULL,
  `descripcion` longtext NOT NULL,
  `is_active` tinyint(1) NOT NULL,
  `created_at` datetime(6) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `nombre` (`nombre`)
) ENGINE=InnoDB AUTO_INCREMENT=6 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `catalogo_categoria`
--

LOCK TABLES `catalogo_categoria` WRITE;
/*!40000 ALTER TABLE `catalogo_categoria` DISABLE KEYS */;
INSERT INTO `catalogo_categoria` VALUES
(1,'Laptops','Portátiles empresariales, ultrabooks y equipos para desarrollo.',1,'2026-12-01 20:21:11.660492'),
(2,'Periféricos','Teclados mecánicos, mouse ergonómicos, diademas y webcams.',1,'2026-12-01 20:21:11.661394'),
(3,'Componentes','Unidades SSD NVMe, memorias RAM, fuentes y tarjetas gráficas.',1,'2026-12-01 20:21:11.662161'),
(4,'Monitores','Pantallas IPS, QHD y 4K para productividad y diseño.',1,'2026-12-01 20:21:11.662852'),
(5,'Redes y Conectividad','Routers Wi-Fi 6, switches gigabit y cableado estructurado.',1,'2026-12-01 20:21:11.663639');
/*!40000 ALTER TABLE `catalogo_categoria` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `catalogo_producto`
--

DROP TABLE IF EXISTS `catalogo_producto`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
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
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `catalogo_producto`
--

LOCK TABLES `catalogo_producto` WRITE;
/*!40000 ALTER TABLE `catalogo_producto` DISABLE KEYS */;
INSERT INTO `catalogo_producto` VALUES
(1,'Laptop NovaBook Pro 14\"','Procesador Intel Core i7, 16 GB RAM DDR5, SSD NVMe 512 GB y pantalla FHD IPS.',3850000.00,8,'productos/novabook-pro-14.png',1,'2026-12-01 20:21:11.665055',1),
(2,'Ultrabook ZenWork 15 Ryzen 7','Equipo ligero en aluminio con Ryzen 7, 16 GB RAM y 1 TB SSD NVMe.',4290000.00,5,'productos/ultrabook-zenwork-15.png',1,'2026-12-01 20:21:11.666075',1),
(3,'Teclado Mecánico NovaKey RGB','Teclado mecánico TKL con switches táctiles silenciosos y retroiluminación LED.',285000.00,20,'productos/teclado-novakey-rgb.png',1,'2026-12-01 20:21:11.666924',2),
(4,'Mouse Inalámbrico ErgoPro','Sensor óptico de 4000 DPI, conexión dual Bluetooth y receptor USB 2.4 GHz.',165000.00,25,'productos/mouse-ergopro.png',1,'2026-12-01 20:21:11.667791',2),
(5,'SSD NVMe PCIe 4.0 1 TB','Unidad de estado sólido M.2 con lectura de hasta 5000 MB/s para alto rendimiento.',390000.00,14,'productos/ssd-nvme-1tb.png',1,'2026-12-01 20:21:11.668628',3),
(6,'Monitor IPS 27\" QHD 100Hz','Resolución 2560x1440, bordes ultrafinos, entrada HDMI/DisplayPort y filtro azul.',1120000.00,9,'productos/monitor-ips-27-qhd.png',1,'2026-12-01 20:21:11.669464',4);
/*!40000 ALTER TABLE `catalogo_producto` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `catalogo_servicio`
--

DROP TABLE IF EXISTS `catalogo_servicio`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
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
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `catalogo_servicio`
--

LOCK TABLES `catalogo_servicio` WRITE;
/*!40000 ALTER TABLE `catalogo_servicio` DISABLE KEYS */;
INSERT INTO `catalogo_servicio` VALUES
(1,'Mantenimiento Preventivo Completo','Limpieza interna ultrasónica, cambio de pasta térmica de alto rendimiento y diagnóstico.',95000.00,'2 horas','servicios/mantenimiento-preventivo.png',1,'2026-12-01 20:21:11.670709'),
(2,'Formateo y Optimización de Sistema','Instalación limpia de sistema operativo, respaldo de datos, drivers oficiales y suite básica.',120000.00,'3 horas','servicios/formateo-optimizacion.png',1,'2026-12-01 20:21:11.671488'),
(3,'Actualización SSD + Clonación de Datos','Instalación física de unidad SSD o memoria RAM y migración exacta del sistema sin pérdida.',110000.00,'2 horas','servicios/actualizacion-ssd.png',1,'2026-12-01 20:21:11.672289'),
(4,'Configuración de Red Wi-Fi Empresarial','Instalación de router o access point, segmentación segura y optimización de cobertura.',180000.00,'4 horas','servicios/red-wifi-empresarial.png',1,'2026-12-01 20:21:11.673080');
/*!40000 ALTER TABLE `catalogo_servicio` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `core_mensajecontacto`
--

DROP TABLE IF EXISTS `core_mensajecontacto`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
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
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `core_mensajecontacto`
--

LOCK TABLES `core_mensajecontacto` WRITE;
/*!40000 ALTER TABLE `core_mensajecontacto` DISABLE KEYS */;
INSERT INTO `core_mensajecontacto` VALUES
(1,'Mariana Restrepo','contacto.prueba@novatech.com','Cotización equipos corporativos','Hola, requerimos cotización de 5 laptops NovaBook Pro para oficina en Medellín.',0,'2026-12-01 20:21:11.679006');
/*!40000 ALTER TABLE `core_mensajecontacto` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `django_content_type`
--

DROP TABLE IF EXISTS `django_content_type`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `django_content_type` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `app_label` varchar(100) NOT NULL,
  `model` varchar(100) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `django_content_type_app_label_model_76bd3d3b_uniq` (`app_label`,`model`)
) ENGINE=InnoDB AUTO_INCREMENT=12 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `django_content_type`
--

LOCK TABLES `django_content_type` WRITE;
/*!40000 ALTER TABLE `django_content_type` DISABLE KEYS */;
INSERT INTO `django_content_type` VALUES
(2,'auth','group'),
(1,'auth','permission'),
(7,'catalogo','categoria'),
(9,'catalogo','producto'),
(8,'catalogo','servicio'),
(3,'contenttypes','contenttype'),
(5,'core','mensajecontacto'),
(4,'sessions','session'),
(6,'usuarios','usuario'),
(11,'ventas','detallepedido'),
(10,'ventas','pedido');
/*!40000 ALTER TABLE `django_content_type` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `django_migrations`
--

DROP TABLE IF EXISTS `django_migrations`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `django_migrations` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `app` varchar(255) NOT NULL,
  `name` varchar(255) NOT NULL,
  `applied` datetime(6) NOT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=20 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `django_migrations`
--

LOCK TABLES `django_migrations` WRITE;
/*!40000 ALTER TABLE `django_migrations` DISABLE KEYS */;
INSERT INTO `django_migrations` VALUES
(1,'contenttypes','0001_initial','2026-12-01 20:20:32.435948'),
(2,'contenttypes','0002_remove_content_type_name','2026-12-01 20:20:32.473359'),
(3,'auth','0001_initial','2026-12-01 20:20:32.606204'),
(4,'auth','0002_alter_permission_name_max_length','2026-12-01 20:20:32.619885'),
(5,'auth','0003_alter_user_email_max_length','2026-12-01 20:20:32.622572'),
(6,'auth','0004_alter_user_username_opts','2026-12-01 20:20:32.625159'),
(7,'auth','0005_alter_user_last_login_null','2026-12-01 20:20:32.628447'),
(8,'auth','0006_require_contenttypes_0002','2026-12-01 20:20:32.629724'),
(9,'auth','0007_alter_validators_add_error_messages','2026-12-01 20:20:32.632131'),
(10,'auth','0008_alter_user_username_max_length','2026-12-01 20:20:32.634582'),
(11,'auth','0009_alter_user_last_name_max_length','2026-12-01 20:20:32.639537'),
(12,'auth','0010_alter_group_name_max_length','2026-12-01 20:20:32.648308'),
(13,'auth','0011_update_proxy_permissions','2026-12-01 20:20:32.651372'),
(14,'auth','0012_alter_user_first_name_max_length','2026-12-01 20:20:32.653837'),
(15,'catalogo','0001_initial','2026-12-01 20:20:32.698680'),
(16,'core','0001_initial','2026-12-01 20:20:32.711037'),
(17,'sessions','0001_initial','2026-12-01 20:20:32.740327'),
(18,'usuarios','0001_initial','2026-12-01 20:20:32.867846'),
(19,'ventas','0001_initial','2026-12-01 20:20:32.985552');
/*!40000 ALTER TABLE `django_migrations` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `django_session`
--

DROP TABLE IF EXISTS `django_session`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `django_session` (
  `session_key` varchar(40) NOT NULL,
  `session_data` longtext NOT NULL,
  `expire_date` datetime(6) NOT NULL,
  PRIMARY KEY (`session_key`),
  KEY `django_session_expire_date_a5c62663` (`expire_date`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `django_session`
--

LOCK TABLES `django_session` WRITE;
/*!40000 ALTER TABLE `django_session` DISABLE KEYS */;
/*!40000 ALTER TABLE `django_session` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `usuarios_usuario`
--

DROP TABLE IF EXISTS `usuarios_usuario`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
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
  PRIMARY KEY (`id`),
  UNIQUE KEY `username` (`username`),
  UNIQUE KEY `email` (`email`),
  UNIQUE KEY `documento` (`documento`)
) ENGINE=InnoDB AUTO_INCREMENT=4 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `usuarios_usuario`
--

LOCK TABLES `usuarios_usuario` WRITE;
/*!40000 ALTER TABLE `usuarios_usuario` DISABLE KEYS */;
INSERT INTO `usuarios_usuario` VALUES
(1,'pbkdf2_sha256$600000$JL8IoMUNaoZO0iddxiyStz$zuqJ8Xu4kl+eUkt0sdRF+gfwnq1bVlSpGpZpecZojNQ=','2026-12-01 21:07:23.412033',1,1,1,'2026-12-01 20:21:11.018484','admin_novatech','admin@novatech.com','Carlos','Mendoza','1000100101','3001112233','Calle 50 # 45-20, Medellin','admin',1),
(2,'pbkdf2_sha256$600000$IetcwMFMIMGycyRMB1XDzL$rf4GIBUdSGdtE8tbB0ymlJFXI+7mGXd73lAEziBhtGE=','2026-12-01 20:55:49.424951',0,0,1,'2026-12-01 20:21:11.238998','empleado_tech','empleado@novatech.com','Laura','Gomez','1000200202','3012223344','Carrera 43A # 14-30, Medellin','empleado',1),
(3,'pbkdf2_sha256$600000$LrHSKYr2d0ymO0n9naM8wl$hpsIRl6Sy/5Zhgm77Zr6t5k8OtJ+qb4x1YhtUK46RVM=','2026-12-01 21:06:12.668977',0,0,1,'2026-12-01 20:21:11.449650','cliente_demo','cliente@novatech.com','Andres','Rojas','1000300303','3023334455','Circular 4 # 70-15, Medellin','cliente',1);
/*!40000 ALTER TABLE `usuarios_usuario` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `usuarios_usuario_groups`
--

DROP TABLE IF EXISTS `usuarios_usuario_groups`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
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
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `usuarios_usuario_groups`
--

LOCK TABLES `usuarios_usuario_groups` WRITE;
/*!40000 ALTER TABLE `usuarios_usuario_groups` DISABLE KEYS */;
/*!40000 ALTER TABLE `usuarios_usuario_groups` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `usuarios_usuario_user_permissions`
--

DROP TABLE IF EXISTS `usuarios_usuario_user_permissions`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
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
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `usuarios_usuario_user_permissions`
--

LOCK TABLES `usuarios_usuario_user_permissions` WRITE;
/*!40000 ALTER TABLE `usuarios_usuario_user_permissions` DISABLE KEYS */;
/*!40000 ALTER TABLE `usuarios_usuario_user_permissions` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `ventas_detallepedido`
--

DROP TABLE IF EXISTS `ventas_detallepedido`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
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
) ENGINE=InnoDB AUTO_INCREMENT=9 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `ventas_detallepedido`
--

LOCK TABLES `ventas_detallepedido` WRITE;
/*!40000 ALTER TABLE `ventas_detallepedido` DISABLE KEYS */;
INSERT INTO `ventas_detallepedido` VALUES
(1,'producto','Teclado Mecánico NovaKey RGB',1,285000.00,285000.00,1,3,NULL),
(2,'producto','Mouse Inalámbrico ErgoPro',2,165000.00,330000.00,1,4,NULL),
(3,'producto','SSD NVMe PCIe 4.0 1 TB',1,390000.00,390000.00,2,5,NULL),
(4,'servicio','Actualización SSD + Clonación de Datos',1,110000.00,110000.00,2,NULL,3),
(5,'producto','Monitor IPS 27\" QHD 100Hz',1,1120000.00,1120000.00,3,6,NULL),
(6,'servicio','Mantenimiento Preventivo Completo',1,95000.00,95000.00,3,NULL,1),
(7,'producto','SSD NVMe PCIe 4.0 1 TB',1,390000.00,390000.00,4,5,NULL),
(8,'producto','Monitor IPS 27\" QHD 100Hz',1,1120000.00,1120000.00,4,6,NULL);
/*!40000 ALTER TABLE `ventas_detallepedido` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `ventas_pedido`
--

DROP TABLE IF EXISTS `ventas_pedido`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `ventas_pedido` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `fecha_pedido` datetime(6) NOT NULL,
  `estado` varchar(20) NOT NULL,
  `direccion_entrega` varchar(150) NOT NULL,
  `observaciones` longtext NOT NULL,
  `total` decimal(12,2) NOT NULL,
  `cliente_id` bigint(20) NOT NULL,
  PRIMARY KEY (`id`),
  KEY `ventas_pedido_cliente_id_a0af3b9c_fk_usuarios_usuario_id` (`cliente_id`),
  CONSTRAINT `ventas_pedido_cliente_id_a0af3b9c_fk_usuarios_usuario_id` FOREIGN KEY (`cliente_id`) REFERENCES `usuarios_usuario` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=5 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `ventas_pedido`
--

LOCK TABLES `ventas_pedido` WRITE;
/*!40000 ALTER TABLE `ventas_pedido` DISABLE KEYS */;
INSERT INTO `ventas_pedido` VALUES
(1,'2026-12-01 20:21:11.674284','entregado','Circular 4 # 70-15, Medellin','Pedido semilla #1 entregado en recepción.',615000.00,3),
(2,'2026-12-01 20:21:11.676086','en_proceso','Circular 4 # 70-15, Medellin','Pedido semilla #2 con actualización SSD en laboratorio.',500000.00,3),
(3,'2026-12-01 20:21:11.677069','pendiente','Circular 4 # 70-15, Medellin','Pedido semilla #3 pendiente de alistamiento.',1215000.00,3),
(4,'2026-12-01 21:06:17.454836','pendiente','Circular 4 # 70-15, Medellin','',1510000.00,3);
/*!40000 ALTER TABLE `ventas_pedido` ENABLE KEYS */;
UNLOCK TABLES;
/*!40103 SET TIME_ZONE=@OLD_TIME_ZONE */;

/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
/*!40111 SET SQL_NOTES=@OLD_SQL_NOTES */;

-- Dump completed on 2026-12-01 16:25:29
