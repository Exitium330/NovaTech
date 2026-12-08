# NovaTech — Sistema Web y POS de Tecnología y Soporte Especializado

Plataforma web integral desarrollada con **Python (Django 4.2)**, **MySQL / MariaDB**, **Tailwind CSS** y **JavaScript nativo (ES6+)** para la tienda de tecnología y laboratorio técnico **NovaTech** *(Proyecto SENA — Ficha 3533840)*.

Integra en un único repositorio un sitio web público dinámico, registro con validaciones en tiempo real, inicio de sesión animado en 2 vistas estilo Google, carrito de compras interactivo con transacciones atómicas en MySQL y tres paneles administrativos diferenciados por rol (`admin`, `empleado` y `cliente`), sin depender del `/admin/` nativo de Django.

---

## Tabla de Contenidos

1. [Módulos del Sistema](#módulos-del-sistema)
2. [Herramientas y Stack Tecnológico](#herramientas-y-stack-tecnológico)
3. [Estructura del Proyecto](#estructura-del-proyecto)
4. [Guía de Instalación en Windows (XAMPP)](#guía-de-instalación-en-windows-xampp)
5. [Guía de Instalación en Linux (Linux Mint / Ubuntu / Debian)](#guía-de-instalación-en-linux-linux-mint--ubuntu--debian)
6. [Credenciales de Prueba (`seed_novatech` / `database.sql`)](#credenciales-de-prueba-seed_novatech--databasesql)
7. [Mapa de Rutas Principales](#mapa-de-rutas-principales)
8. [Pruebas Automatizadas y Actualización](#pruebas-automatizadas-y-actualización)
9. [Solución de Problemas Frecuentes](#solución-de-problemas-frecuentes)

---

## Módulos del Sistema

* **`core` (Sitio Público e Internacionalización):** Inicio con slider hero de 3 diapositivas (cambio automático cada 10 s), Quiénes somos, catálogo dinámico de productos con filtros/búsqueda, catálogo de servicios técnicos, modales con zoom, cambio de idioma **ES/EN** (incluyendo títulos y descripciones del catálogo con `|tr_cat:idioma`), Dark Mode y formulario de Contáctenos persistido en MySQL.
* **`usuarios` (Autenticación, Roles y Gestión):** Modelo personalizado `Usuario` (`AbstractUser`), registro con validación en tiempo real + espejo backend, consulta en vivo de correo/usuario duplicado (`fetch`), login animado en 2 pasos estilo Google, edición de perfil (`/usuarios/perfil/`) con avatar, seguridad anti-caché y anti-retroceso al cerrar sesión, decoradores `@rol_requerido` y CRUD administrativo de usuarios y clientes.
* **`catalogo` (Gestión de Inventario):** CRUD completo de categorías, productos y servicios con validación de imágenes (`Pillow`), vista previa instantánea y control de stock/disponibilidad para empleados.
* **`ventas` (Carrito, Agendamiento de Citas, NovaPay y Dashboards):** Carrito lateral para productos físicos (`localStorage` + `POST /ventas/api/crear-pedido/` con `transaction.atomic` y `select_for_update`), agendamiento de servicios técnicos fuera del carrito con formulario de modalidad (*a domicilio* / *punto físico*), calendario mensual interactivo con bloqueo diario (`CitaServicio` + `/ventas/api/citas/disponibilidad/` + `/ventas/api/citas/agendar/`), pasarela simulada **NovaPay Sandbox** y tres dashboards operativos (`admin`, `empleado`, `cliente`).

---

## Herramientas y Stack Tecnológico

| Categoría | Herramienta / Tecnología | Uso en NovaTech |
| :--- | :--- | :--- |
| **Lenguaje Backend** | Python 3 (3.10+ / 3.13) | Lógica de servidor y scripts de gestión |
| **Framework Web** | Django `4.2` LTS | Arquitectura MVT, ORM, sesiones, CSRF y endpoints `JsonResponse` |
| **Base de Datos** | MySQL / MariaDB (`novatech_db`, `utf8mb4`) | Almacenamiento relacional de los 8 modelos de negocio del sistema |
| **Conector MySQL** | PyMySQL (`1.2.4` en `requirements.txt`) | Driver puro Python registrado mediante `pymysql.install_as_MySQLdb()` |
| **Procesamiento de Imágenes** | Pillow (`13.0.0`) | Validación y carga de imágenes en `media/productos/` y `media/servicios/` |
| **Estilos y Diseño** | Tailwind CSS v3.4 (Local en `static/js/tailwindcss.js`) + CSS3 (`animaciones.css`) | Sistema de diseño "Modern Tech Store & SaaS" servido localmente para evitar pantalla en blanco o pérdida de estilos sin internet (sin Bootstrap) |
| **Iconografía y Tipografía** | Lucide Icons (CDN jsDelivr) + Google Fonts | Iconos vectoriales + `Plus Jakarta Sans`, `Inter` y `JetBrains Mono` |
| **Interactividad Frontend** | Vanilla JS (ES6+, `fetch API`, `localStorage`) | Validaciones en vivo, login 2 vistas, carrito lateral, calendario de citas, NovaPay Sandbox, modales con zoom y navegación fluida PJAX (sin jQuery ni React) |
| **Gráficas Estadísticas** | Chart.js `4.4.3` (CDN) | Gráficos dinámicos de pedidos por estado y top productos/servicios vendidos |
| **Gestión Local de BD** | XAMPP / phpMyAdmin y `mysqldump` | Administración visual en Windows y respaldo relacional en `database.sql` |
| **Entorno y Control de Versiones** | Python `venv`, Git y GitHub | Aislamiento de dependencias y despliegue multiplataforma |

> **Nota sobre versiones en `requirements.txt`:** `Django==4.2`, `PyMySQL==1.2.4`, `pillow==13.0.0`, `asgiref==3.13.0`, `sqlparse==0.6.1`, `tzdata==2026.6`.

---

## Estructura del Proyecto

```text
NovaTech/
├── novatech/               # Configuración central (settings.py, urls.py, __init__.py)
├── core/                   # Sitio público informativo y MensajeContacto
├── usuarios/               # Modelo Usuario, Auth en 2 pasos, roles, CRUD y seed_novatech
├── catalogo/               # CRUD de Categorías, Productos y Servicios + templatetags
├── ventas/                 # Carrito API transaccional, Pedido/DetallePedido, CitaServicio, NovaPay y 3 Dashboards
├── templates/              # Plantillas HTML (base_publica.html, base_dashboard.html y apps)
├── static/                 # CSS3 (animaciones.css), Tailwind local (tailwindcss.js) y Vanilla JS
├── media/                  # Imágenes reales precargadas (productos/ y servicios/)
├── database.sql            # Respaldo SQL completo de novatech_db (tablas + datos semilla)
├── requirements.txt        # Dependencias Python del proyecto
├── manage.py               # CLI de Django
├── PRD.md                  # Especificación técnica del proyecto
├── AGENTS.md               # Reglas de arquitectura y calidad
└── STATUS.md               # Estado actualizado del proyecto
```

---

## Guía de Instalación en Windows (XAMPP)

### Requisitos previos
* **Python 3.10+** instalado (marcar *"Add Python to PATH"* durante la instalación).
* **Git for Windows**.
* **XAMPP** (con **Apache** y **MySQL** iniciados desde el Panel de Control de XAMPP).

### Pasos de instalación

1. **Clonar el repositorio:**
   ```powershell
   git clone https://github.com/Exitium330/NovaTech.git
   cd NovaTech
   ```

2. **Importar la base de datos (`database.sql`):**
   * **Opción A (Visual con phpMyAdmin):**
     1. Abre `http://localhost/phpmyadmin/` en tu navegador.
     2. Ve a la pestaña **Importar**, selecciona el archivo `database.sql` de la raíz del proyecto y haz clic en **Importar / Continuar** *(creará automáticamente el esquema `novatech_db` con todas las tablas y datos iniciales)*.
   * **Opción B (Por consola desde PowerShell):**
     ```powershell
     & "C:\xampp\mysql\bin\mysql.exe" -u root < database.sql
     ```

3. **Crear y activar el entorno virtual (`venv`):**
   ```powershell
   python -m venv venv
   .\venv\Scripts\Activate.ps1
   ```
   > Si PowerShell bloquea la activación por políticas de ejecución, usa `.\venv\Scripts\activate.bat` desde CMD o ejecuta una sola vez `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`.

4. **Instalar las dependencias:**
   ```powershell
   pip install -r requirements.txt
   ```

5. **Verificar la configuración y arrancar el servidor:**
   ```powershell
   python manage.py check
   python manage.py runserver
   ```
   Abre tu navegador en **`http://127.0.0.1:8000/`**.

> *(Opcional)* Si prefieres crear las tablas desde cero con Django en lugar de importar `database.sql`, crea la base de datos vacía `novatech_db` (`utf8mb4_general_ci`) en phpMyAdmin y ejecuta:
> ```powershell
> python manage.py migrate
> python manage.py seed_novatech
> ```

---

## Guía de Instalación en Linux (Linux Mint / Ubuntu / Debian)

### Requisitos previos e instalación de paquetes base

Abre una terminal e instala Python 3, `venv`, Git y MariaDB Server:

```bash
sudo apt update
sudo apt install -y python3 python3-pip python3-venv git mariadb-server
sudo systemctl enable --now mariadb
```

### Pasos de instalación

1. **Clonar el repositorio:**
   ```bash
   git clone https://github.com/Exitium330/NovaTech.git
   cd NovaTech
   ```

2. **Configurar acceso de MySQL/MariaDB para `root` en `127.0.0.1:3306`:**
   En Linux Mint / Ubuntu recientes, MariaDB usa el plugin `unix_socket` por defecto para `root`, lo cual impide que `PyMySQL` se conecte por TCP (`127.0.0.1:3306`) sin contraseña. Configura `root` con `mysql_native_password` (para entorno de desarrollo local) e importa `database.sql`:

   ```bash
   sudo mariadb -e "ALTER USER 'root'@'localhost' IDENTIFIED VIA mysql_native_password USING PASSWORD(''); CREATE USER IF NOT EXISTS 'root'@'127.0.0.1' IDENTIFIED VIA mysql_native_password USING PASSWORD(''); GRANT ALL PRIVILEGES ON *.* TO 'root'@'127.0.0.1' WITH GRANT OPTION; FLUSH PRIVILEGES;"
   ```

   > Si prefieres asignar una contraseña a `root` en MariaDB en lugar de dejarla vacía, actualiza `'PASSWORD'` en `novatech/settings.py` antes de iniciar el servidor.

3. **Importar la base de datos `database.sql`:**
   ```bash
   mariadb -u root < database.sql
   ```
   *(Si en tu sistema el comando es `mysql`, puedes usar `mysql -u root < database.sql`).*

4. **Crear el entorno virtual e instalar dependencias:**
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   pip install --upgrade pip
   pip install -r requirements.txt
   ```

5. **Verificar e iniciar el servidor Django:**
   ```bash
   python manage.py check
   python manage.py runserver
   ```
   Abre tu navegador en **`http://127.0.0.1:8000/`**.

> *(Opcional sin `database.sql`)* Si deseas inicializar la base de datos manualmente:
> ```bash
> mariadb -u root -e "CREATE DATABASE IF NOT EXISTS novatech_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;"
> python manage.py migrate
> python manage.py seed_novatech
> ```

---

## Credenciales de Prueba (`seed_novatech` / `database.sql`)

| Rol | Usuario (`username`) | Correo electrónico | Contraseña | Panel de destino |
| :--- | :--- | :--- | :--- | :--- |
| **Administrador** | `admin_novatech` | `admin@novatech.com` | `AdminNova2026!` | `/ventas/dashboard/admin/` |
| **Empleado** | `empleado_tech` | `empleado@novatech.com` | `EmpleNova2026!` | `/ventas/dashboard/empleado/` |
| **Cliente** | `cliente_demo` | `cliente@novatech.com` | `ClienNova2026!` | `/ventas/dashboard/cliente/` |

*(Todas las contraseñas en MySQL se almacenan hasheadas con `pbkdf2_sha256`).*

---

## Mapa de Rutas Principales

* **Sitio Público (`core`):** `/`, `/nosotros/`, `/productos/`, `/servicios/`, `/contacto/`, `/cambiar-idioma/`
* **Autenticación y Usuarios (`usuarios`):** `/usuarios/registro/`, `/usuarios/login/`, `/usuarios/logout/`, `/usuarios/perfil/`, `/usuarios/gestion/`
* **APIs JSON (`fetch`):**
  * `GET /usuarios/api/verificar-correo/?email=...`
  * `GET /usuarios/api/verificar-username/?username=...`
  * `POST /usuarios/api/verificar-usuario/`
  * `POST /ventas/api/crear-pedido/`
  * `GET /ventas/api/citas/disponibilidad/?mes=YYYY-MM`
  * `POST /ventas/api/citas/agendar/`
* **Catálogo (`catalogo`):** `/catalogo/categorias/`, `/catalogo/productos/`, `/catalogo/servicios/`
* **Ventas, Citas y Dashboards (`ventas`):** `/ventas/dashboard/admin/`, `/ventas/dashboard/empleado/`, `/ventas/dashboard/cliente/`, `/ventas/gestion/`, `POST /ventas/citas/<id>/estado/`

---

## Pruebas Automatizadas y Actualización

Para ejecutar la suite completa de **26 pruebas** (autenticación, seguridad anti-caché post-logout, sitio público, i18n catálogo, CRUD con imágenes, transacciones de pedidos y citas técnicas con calendario):

```bash
python manage.py test usuarios core catalogo ventas -v 2
```

*(Nota: el ejecutor de pruebas crea y destruye automáticamente una base temporal `test_novatech_db` usando el mismo usuario de MySQL, por lo que ese usuario debe tener permiso de creación de bases de datos como en el paso de instalación).*

Para traer los últimos cambios en cualquier equipo ya instalado:

```bash
git pull origin main
```

Si hubo cambios en dependencias o modelos:

```bash
pip install -r requirements.txt
python manage.py migrate
```

---

## Solución de Problemas Frecuentes

* **`(2003, "Can't connect to MySQL server on '127.0.0.1'")`:** Verifica que el servicio MySQL en XAMPP (Windows) o `mariadb` (Linux: `sudo systemctl status mariadb`) esté encendido en el puerto `3306`.
* **`Access denied for user 'root'@'127.0.0.1'` en Linux:** Ejecuta el comando `ALTER USER / GRANT ALL` indicado en el Paso 2 de la guía Linux para habilitar `mysql_native_password`.
* **Las imágenes del catálogo no cargan:** Verifica que exista la carpeta `media/productos/` y `media/servicios/` dentro del proyecto y que `DEBUG = True` esté activo en `novatech/settings.py`.
* **Pantalla en blanco o estilos sin cargar por problemas de red:** **Tailwind CSS se sirve localmente** desde `static/js/tailwindcss.js` (junto con la guardia `typeof tailwind !== 'undefined'`, respaldo `<noscript>` y remoción de `nt-preload` en `ui_novatech.js`) para que la aplicación no quede en blanco si falla internet. Si hiciste `git pull`, presiona `Ctrl + Shift + R` para refrescar la caché del navegador.
