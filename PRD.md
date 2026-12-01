# Especificación Técnica y Alcance del Proyecto (PRD): Sistema Web y POS Tienda NovaTech

**Instrucciones para el Agente Orquestador y Sub-agentes en Antigravity:**
Actúa como un Arquitecto de Software Senior y Desarrollador Full-Stack especialista en **Python (Django 4.2)**, **MySQL** y **JavaScript nativo (ES6+)**. Tu objetivo es construir la plataforma web completa (Sitio Público Informativo, Autenticación en 2 Pasos, Validaciones en Tiempo Real, Carrito Interactivo, Paneles Administrativos por Rol y Estadísticas) para la tienda de tecnología y soporte técnico **NovaTech**, cumpliendo estrictamente con los requerimientos académicos del SENA (Ficha 3533840) y las reglas definidas en `AGENTS.md`.

---

## 1. Resumen Ejecutivo, Arquitectura y Prohibiciones

### 1.1 Objetivo del Sistema
Desarrollar un aplicativo web unificado con base de datos relacional **MySQL** administrada en **phpMyAdmin (XAMPP)** que integre:
1. **Sitio Web Público Informativo:** Presentación corporativa de **NovaTech**, carrusel/slider, sección *Quiénes somos*, catálogo dinámico de *Productos* y *Servicios* (sincronizado en tiempo real con el panel administrativo), formulario de *Contáctenos* y acceso a *Registro / Inicio de Sesión*.
2. **Autenticación y Seguridad por Roles:** Registro con validaciones en tiempo real en JavaScript y validación espejo en Django, inicio de sesión animado en **2 vistas estilo Google**, encriptación de contraseñas y control de acceso estricto para los roles **Administrador (`admin`)**, **Empleado (`empleado`)** y **Cliente (`cliente`)**.
3. **E-Commerce y Operación Administrativa:** Carrito de compras interactivo en JavaScript (`fetch`), registro de pedidos y detalles en MySQL, gestión CRUD completa de usuarios, clientes, categorías, productos, servicios y ventas, y dashboards dinámicos con estadísticas por rol.

### 1.2 Stack Tecnológico Oficial
* **Backend:** Python 3 + **Django 4.2 LTS** (arquitectura MVT clásica + endpoints `JsonResponse` para peticiones asíncronas `fetch`).
* **Base de Datos:** **MySQL / MariaDB 10.4 (XAMPP)** conectada mediante **`PyMySQL`** (`novatech_db` en `127.0.0.1:3306`, cotejamiento `utf8mb4`), administrada vía **phpMyAdmin**, con entrega de script relacional completo `database.sql`.
* **Frontend:** **HTML5**, **CSS3 moderno personalizado**, **Tailwind CSS (vía CDN)** para diseño responsive, **Lucide Icons (vía CDN)**, **Google Fonts** (`Plus Jakarta Sans`, `Inter`, `JetBrains Mono`), **JavaScript Nativo (ES6+ Vanilla JS con `fetch API`)** y **Chart.js (vía CDN)** para gráficas estadísticas.
* **Manejo de Imágenes:** `Pillow` configurado con `MEDIA_URL = '/media/'` y `MEDIA_ROOT = BASE_DIR / 'media'` para carga local de fotografías de productos y servicios.

### 1.3 Prohibiciones Estrictas
* **PROHIBIDO usar el panel administrativo nativo de Django (`/admin`):** Todo el sitio administrativo, formularios CRUD y gestión de usuarios debe construirse con vistas y plantillas propias.
* **PROHIBIDO usar Bootstrap, Node.js, Express, React, Vue, TypeScript o jQuery:** Toda la interfaz se construye con Tailwind CSS + CSS3 nativo y toda la interactividad del cliente con JavaScript nativo puro.
* **PROHIBIDO guardar contraseñas en texto plano:** Usar el sistema de hashing de Django (`AbstractUser` / `make_password` / `check_password`).

---

## 2. Identidad Visual, Tipografía y Estructura de Layout

### 2.1 Identidad Corporativa NovaTech ("Modern Tech Store & SaaS")
* **Nombre de la Empresa:** **NovaTech** — *Tecnología y Soporte Especializado*
* **Tipografía (Google Fonts):** `'Plus Jakarta Sans'` para títulos y encabezados, `'Inter'` para interfaz general y `'JetBrains Mono'` (`tabular-nums`) para precios, códigos y métricas KPI.
* **Paleta de Colores Oficial:**
  * `brand-obsidian`: `#090D16` (Negro Obsidiana: secciones hero, banners y footer público).
  * `brand-sidebar`: `#0B0F19` (Mate Oscuro: barra lateral fija de los paneles administrativos).
  * `brand-primary`: `#2563EB` (Azul Eléctrico: botones principales, enlaces activos, acentos de marca).
  * `brand-secondary`: `#06B6D4` (Cian: detalles gráficos, badges y gradientes).
  * `brand-bg`: `#F8FAFC` / `#F1F5F9` (Superficies claras y limpias para tienda y dashboards).
  * `brand-surface`: `#FFFFFF` (Blanco puro: tarjetas `rounded-2xl`, modales y formularios con borde `1px solid #E2E8F0`).
  * `brand-success`: `#10B981` (Esmeralda: validaciones correctas, mensajes de guardado exitoso y estados entregados).
  * `brand-danger`: `#EF4444` (Rojo: errores de validación, alertas y estados anulados).
  * `brand-warning`: `#F59E0B` (Ámbar: pedidos pendientes y alertas de stock bajo).
* **Logotipo SVG Oficial (Incrustado en `navbar` y `login`):**
  ```html
  <div style="display: inline-flex; align-items: center; gap: 10px; font-family: system-ui, -apple-system, sans-serif;">
    <svg width="36" height="36" viewBox="0 0 40 40" fill="none" xmlns="[http://www.w3.org/2000/svg](http://www.w3.org/2000/svg)">
      <rect width="40" height="40" rx="10" fill="#1D4ED8"/>
      <path d="M11 28V12L21 24V12" stroke="white" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round"/>
      <path d="M25 14H31M28 14V28" stroke="#38BDF8" stroke-width="3.2" stroke-linecap="round"/>
    </svg>
    <span style="font-size: 1.35rem; font-weight: 800; letter-spacing: -0.5px;">
      Nova<span style="color: #0EA5E9;">Tech</span>
    </span>
  </div>
  ```

### 2.2 Arquitectura de Plantillas (`templates/`)
1. **`templates/base_publica.html`:** Navbar fijo responsive con logotipo SVG NovaTech, enlaces (*Inicio*, *Quiénes somos*, *Productos*, *Servicios*, *Contáctenos*), botón de carrito con contador en vivo, botón **Ingresar** (o acceso al panel si ya inició sesión) y **Footer** con redes sociales, datos de contacto y aviso de derechos de autor.
2. **`templates/base_dashboard.html`:** Layout administrativo con **Sidebar Lateral Fijo** (`#0F172A`) que renderiza dinámicamente solo los módulos autorizados según `request.user.rol`, cabecera superior con nombre y rol del usuario, contenedor global de mensajes Django/Toasts de guardado y error, y botón de cerrar sesión.

---

## 3. Arquitectura Modular (4 Aplicaciones Django) y División Equipo de 3

El proyecto está organizado en 4 aplicaciones independientes dentro de `NovaTech/`:

* **Integrante 1 — Arquitectura Base, Sitio Público y Catálogo (`core` + `catalogo`):**
  * Configuración de Django + MySQL (`novatech/settings.py`), rutas globales, sitio público informativo, slider, contacto y CRUD completo de `Categoria`, `Producto` y `Servicio` con subida de imágenes.
* **Integrante 2 — Usuarios, Roles, Seguridad y Validaciones JS (`usuarios`):**
  * Modelo `Usuario` con roles (`admin`, `empleado`, `cliente`), registro con validaciones en tiempo real en JS + espejo en Django, login animado en 2 vistas estilo Google, protección de rutas por rol y CRUD administrativo de usuarios y clientes.
* **Integrante 3 — Carrito JS, Ventas y Dashboards con Estadísticas (`ventas`):**
  * Carrito lateral interactivo en JS (`carrito.js`), procesamiento transaccional de compras (`Pedido` + `DetallePedido`), descuento automático de stock y los 3 Dashboards diferenciados por rol con KPIs y gráficos.

---

## 4. Requerimientos Funcionales Detallados por Módulo

### MÓDULO 1 (`core`): Sitio Web Público Informativo
1. **Inicio (`/`):** Hero con **Slider / Carrusel** de 3 diapositivas corporativas, propuesta de valor de NovaTech, productos y servicios destacados desde MySQL y accesos directos.
2. **Quiénes Somos (`/nosotros/`):** Historia, misión, visión, valores corporativos y diferenciadores técnicos de NovaTech.
3. **Productos (`/productos/`):** Catálogo dinámico alimentado directamente desde `catalogo.models.Producto` (`is_active=True`). Muestra imagen, nombre, categoría, descripción, precio formateado, stock disponible y botón **`[Agregar al carrito]`**. Todo producto creado o editado en el panel administrativo se refleja aquí automáticamente.
4. **Servicios (`/servicios/`):** Catálogo dinámico alimentado desde `catalogo.models.Servicio` (`is_active=True`). Muestra imagen, nombre, descripción, tarifa y botón **`[Solicitar servicio]`** (integrado al carrito).
5. **Contáctenos (`/contacto/`):** Información de contacto (ubicación Medellín, teléfono, correo, horarios) y formulario de contacto validado que guarda registros en `core.models.MensajeContacto` mostrando confirmación visual.

### MÓDULO 2 (`usuarios`): Registro, Login en 2 Vistas, Roles y Gestión de Usuarios

#### 4.1 Formulario de Registro (`/usuarios/registro/` + `static/js/validaciones_registro.js`)
Debe ejecutar validaciones **en tiempo real** (`eventos input y blur`) mientras el usuario escribe, mostrando mensajes claros junto a cada campo y estilos visuales de éxito/error (`is-valid` / `is-invalid` personalizados en CSS3/Tailwind):
* **Reglas de Longitud Mínima y Máxima Obligatorias:**
  * `first_name` (Nombres): **2 a 30 caracteres** (solo letras y espacios, sin solo espacios en blanco).
  * `last_name` (Apellidos): **2 a 30 caracteres** (solo letras y espacios, sin solo espacios en blanco).
  * `username` (Nombre de usuario): **5 a 20 caracteres** (alfanumérico/guion bajo, verificación opcional de disponibilidad).
  * `email` (Correo electrónico): **6 a 40 caracteres**, formato de correo válido (`usuario@dominio.ext`) y **consulta en tiempo real al servidor** (`GET /usuarios/api/verificar-correo/?email=...` con `debounce` de `350ms`) para alertar inmediatamente si el correo ya está registrado en MySQL.
  * `documento` (Número de documento): **5 a 15 caracteres** (numérico/alfanumérico sin espacios).
  * `telefono` (Teléfono): **7 a 12 caracteres** (numérico).
  * `direccion` (Dirección de residencia): **5 a 50 caracteres** (no vacía ni solo espacios).
  * `password` (Contraseña): **10 a 64 caracteres**.
  * `confirm_password` (Confirmar contraseña): **10 a 64 caracteres**.
* **Requisitos Obligatorios de Seguridad de Contraseña + Indicador Visual en Vivo:**
  * Mientras el usuario escribe la contraseña, se actualiza en tiempo real una lista visual de 5 condiciones (cambiando cada ítem de rojo/gris con `✗` a verde con `✓`):
    1. Mínimo **10 caracteres** (y máximo 64).
    2. Al menos **una letra minúscula** (`[a-z]`).
    3. Al menos **una letra mayúscula** (`[A-Z]`).
    4. Al menos **un número** (`[0-9]`).
    5. Al menos **un carácter especial** (`[@#$%&*!]`).
* **Confirmación de Contraseña:** Comparación en tiempo real contra `password`; muestra advertencia inmediata si no coinciden.
* **Campos Obligatorios y Espacios en Blanco:** Ningún campo obligatorio puede enviarse vacío ni contener únicamente espacios en blanco (`.trim().length === 0`).
* **Checkbox de Tratamiento de Datos:** Casilla obligatoria (`acepto_datos`) de aceptación de política de tratamiento de datos personales y términos y condiciones.
* **Comportamiento del Botón de Registro:** El botón **"Crear Cuenta"** debe permanecer **`disabled` (deshabilitado)** mientras exista cualquier error de validación, correo duplicado o el checkbox sin marcar. Se habilita automáticamente solo cuando el 100% de las reglas se cumplen.
* **Validación Espejo en Backend (Django):** Al recibir el `POST`, la vista de Django vuelve a validar longitudes, formato de correo, duplicados en MySQL, complejidad de contraseña, coincidencia de confirmación y `acepto_datos=True` antes de guardar el usuario con contraseña hasheada. Por defecto todo registro público crea un usuario con `rol = 'cliente'`.

#### 4.2 Formulario de Inicio de Sesión en 2 Vistas estilo Google (`/usuarios/login/` + `static/js/login_dos_pasos.js` + `static/css/animaciones.css`)
* **Estructura Visual (2 Vistas Deslizantes):** Contenedor con `overflow: hidden` y transición CSS suave (`transform: translateX(...)` + efecto `shake` en error):
  * **Vista 1 (Identificación):** Solicita únicamente el **Correo electrónico o Nombre de usuario** (máximo 40 caracteres). Al hacer clic en **"Siguiente"**, valida en JS que no esté vacío ni exceda el límite y consulta vía `fetch` (`POST /usuarios/api/verificar-usuario/`) si la cuenta existe y está activa. Si existe, desliza suavemente hacia la Vista 2 mostrando un chip con el correo/usuario ingresado y un enlace *"Cambiar cuenta"* para regresar a la Vista 1.
  * **Vista 2 (Contraseña):** Solicita la **Contraseña** (máximo 64 caracteres), valida en tiempo real que no esté vacía ni supere el máximo y envía el formulario de autenticación al hacer clic en **"Ingresar"**.
* **Reglas Críticas del Login:**
  * Tanto el botón **"Siguiente"** como el botón **"Ingresar"** deben permanecer **ACTIVOS (`enabled`) todo el tiempo** para disparar las validaciones al hacer clic.
  * **Mensajes Seguros:** Si las credenciales fallan, mostrar un mensaje claro pero seguro sin revelar información sensible (ej. *"No se pudo iniciar sesión. Verifica tus datos e intenta nuevamente"*).
  * **Redirección por Rol tras Login Exitoso:**
    * `admin` -> `/ventas/dashboard/admin/`
    * `empleado` -> `/ventas/dashboard/empleado/`
    * `cliente` -> `/ventas/dashboard/cliente/`

#### 4.3 Gestión Administrativa de Usuarios y Clientes (`/usuarios/gestion/` — Solo `admin`)
* Listado con filtro por rol (`Todos`, `Administrador`, `Empleado`, `Cliente`) y buscador en vivo en JS.
* Operaciones CRUD completas: crear usuarios internos (`admin` / `empleado`), editar datos, cambiar rol, activar/desactivar cuentas y eliminar registros con confirmación y mensajes de guardado/error.

### MÓDULO 3 (`catalogo`): Gestión de Categorías, Productos y Servicios
* **Acceso:** `admin` (CRUD completo: Crear, Consultar, Actualizar, Eliminar) y `empleado` (Consulta y actualización de disponibilidad/stock).
* **Categorías (`/catalogo/categorias/`):** CRUD de categorías (`Laptops`, `Periféricos`, `Componentes`, `Soporte Técnico`, `Mantenimiento`, etc.).
* **Productos (`/catalogo/productos/`):** CRUD con nombre, descripción, categoría (`FK`), precio (`Decimal`), stock (`Integer`), imagen (`ImageField` con vista previa en JS) y estado (`is_active`).
* **Servicios (`/catalogo/servicios/`):** CRUD con nombre, descripción, tarifa (`Decimal`), duración estimada, imagen (`ImageField` con vista previa en JS) y estado (`is_active`).
* **Retroalimentación Visual:** Todas las acciones disparan alertas claras de **guardado exitoso** o **error** mediante mensajes de Django + toast animado.

### MÓDULO 4 (`ventas`): Carrito JS, Proceso de Compra y Dashboards por Rol

#### 4.1 Carrito Interactivo y Checkout (`static/js/carrito.js` + `POST /ventas/api/crear-pedido/`)
* Disponible en el sitio público (`/productos/` y `/servicios/`) mediante un panel lateral deslizante (*Slide-over Drawer* en Tailwind CSS + Vanilla JS) gestionado en JavaScript puro (`localStorage` + renderizado DOM dinámico).
* Permite agregar productos y servicios, aumentar/disminuir cantidades (validando contra el `stock` disponible del producto), eliminar ítems y calcular el subtotal y total en tiempo real.
* Al pulsar **"Confirmar Compra"**:
  * Si el usuario no ha iniciado sesión, guarda el carrito en `localStorage` y redirige a `/usuarios/login/`.
  * Si está autenticado, envía el payload JSON vía `fetch` (`POST /ventas/api/crear-pedido/` con token CSRF) a Django.
  * El backend ejecuta una transacción atómica (`transaction.atomic()`): crea el `Pedido`, crea los `DetallePedido` con precio unitario congelado, descuenta el `stock` de los productos comprados y devuelve el número de orden generado.

#### 4.2 Dashboards Diferenciados por Rol (Sidebar Fijo)
1. **Dashboard Administrador (`/ventas/dashboard/admin/`):**
   * 4 tarjetas KPI dinámicas: **Ingresos Totales ($)**, **Pedidos Registrados**, **Productos y Servicios Activos**, **Clientes Registrados**.
   * Gráficos dinámicos con **Chart.js**: Ventas por estado/categoría y Top productos/servicios más vendidos.
   * Módulo **Gestión de Ventas (`/ventas/gestion/`)**: Tabla de todos los pedidos con detalle modal de ítems comprados, cambio de estado (`Pendiente`, `En proceso`, `Entregado`, `Cancelado` con devolución de stock) y anulación/eliminación controlada.
2. **Dashboard Empleado (`/ventas/dashboard/empleado/`):**
   * Tarjetas KPI operativas: *Pedidos Pendientes*, *Pedidos En Proceso*, *Servicios por Atender*.
   * Tabla operativa de pedidos/servicios donde el empleado puede actualizar el estado (`Pendiente` -> `En proceso` -> `Entregado`) y consultar el catálogo de productos y servicios.
3. **Dashboard Cliente (`/ventas/dashboard/cliente/`):**
   * Resumen de compras realizadas, acceso directo a seguir comprando, edición de su perfil personal (teléfono, dirección) y tabla con el historial y detalle de todos sus pedidos y estados en vivo.

---

## 5. Modelo de Datos Relacional (MySQL — `novatech_db`)

Implementado mediante modelos de Django ORM en las 4 apps (y exportado finalmente a `database.sql` desde phpMyAdmin):

1. **`usuarios.Usuario` (Extiende `AbstractUser`):**
   * `id` (PK), `username` (unique, max 20), `email` (unique, max 40), `password` (hash), `first_name` (max 30), `last_name` (max 30), `documento` (unique, max 15), `telefono` (max 12), `direccion` (max 50), `rol` (`admin` | `empleado` | `cliente`, default `'cliente'`), `acepto_datos` (Boolean, default `True`), `is_active` (Boolean), `date_joined` (DateTime).
2. **`catalogo.Categoria`:**
   * `id` (PK), `nombre` (unique, max 80), `descripcion` (Text, blank), `is_active` (Boolean, default `True`), `created_at` (DateTime).
3. **`catalogo.Producto`:**
   * `id` (PK), `categoria` (FK -> `Categoria`, `on_delete=PROTECT`), `nombre` (max 120), `descripcion` (Text), `precio` (`DecimalField(12, 2)`), `stock` (`PositiveIntegerField`), `imagen` (`ImageField(upload_to='productos/')`), `is_active` (Boolean, default `True`), `created_at` (DateTime).
4. **`catalogo.Servicio`:**
   * `id` (PK), `nombre` (max 120), `descripcion` (Text), `tarifa` (`DecimalField(12, 2)`), `duracion_estimada` (max 50, ej. `"2 horas"`), `imagen` (`ImageField(upload_to='servicios/')`), `is_active` (Boolean, default `True`), `created_at` (DateTime).
5. **`ventas.Pedido`:**
   * `id` (PK), `cliente` (FK -> `Usuario`, `on_delete=PROTECT`), `fecha_pedido` (`DateTimeField(auto_now_add=True)`), `estado` (`pendiente` | `en_proceso` | `entregado` | `cancelado`, default `'pendiente'`), `direccion_entrega` (max 150), `observaciones` (Text, blank), `total` (`DecimalField(12, 2)`).
6. **`ventas.DetallePedido`:**
   * `id` (PK), `pedido` (FK -> `Pedido`, `related_name='detalles'`, `on_delete=CASCADE`), `tipo_item` (`producto` | `servicio`), `producto` (FK -> `Producto`, nullable, `on_delete=SET_NULL`), `servicio` (FK -> `Servicio`, nullable, `on_delete=SET_NULL`), `nombre_item_snapshot` (max 120), `cantidad` (`PositiveIntegerField`), `precio_unitario` (`DecimalField(12, 2)`), `subtotal` (`DecimalField(12, 2)`).
7. **`core.MensajeContacto`:**
   * `id` (PK), `nombre` (max 80), `correo` (max 80), `asunto` (max 120), `mensaje` (Text), `leido` (Boolean, default `False`), `created_at` (DateTime).

---

## 6. Contratos JSON de Endpoints (`fetch API`)

1. **`GET /usuarios/api/verificar-correo/?email=<correo>`**
   * Respuesta: `{ "existe": true | false, "mensaje": "Este correo ya se encuentra registrado." }`
2. **`POST /usuarios/api/verificar-usuario/`** (Body JSON: `{ "identificador": "correo_o_usuario" }`)
   * Respuesta `200`: `{ "existe": true, "identificador": "usuario@novatech.com", "nombre_mostrar": "Raúl Vélez" }`
   * Respuesta `404`: `{ "existe": false, "mensaje": "No encontramos una cuenta asociada a esos datos." }`
3. **`POST /ventas/api/crear-pedido/`** (Headers: `X-CSRFToken`, Body JSON):
   ```json
   {
     "direccion_entrega": "Calle 50 # 45-20, Medellín",
     "observaciones": "Entregar en portería",
     "items": [
       { "tipo": "producto", "id": 1, "cantidad": 2 },
       { "tipo": "servicio", "id": 3, "cantidad": 1 }
     ]
   }
   ```
   * Respuesta `201`: `{ "ok": true, "pedido_id": 15, "mensaje": "Pedido #15 registrado exitosamente." }`
   * Respuesta `400`: `{ "ok": false, "mensaje": "Stock insuficiente para el producto seleccionado." }`

---

## 7. Plan de Implementación Secuencial para Antigravity

Ejecuta la construcción en estos 4 pasos secuenciales, deteniéndote tras cada paso para verificación:

1. **Paso 1 (Configuración MySQL, Modelos ORM y Datos Semilla):** Configurar `novatech/__init__.py` (`pymysql`), `novatech/settings.py` (`INSTALLED_APPS`, `AUTH_USER_MODEL = 'usuarios.Usuario'`, `DATABASES` MySQL `novatech_db`, `TEMPLATES`, `STATICFILES_DIRS`, `MEDIA_URL`/`MEDIA_ROOT`, `TIME_ZONE = 'America/Bogota'`), crear todos los modelos en `usuarios`, `catalogo`, `ventas` y `core`, ejecutar `makemigrations` + `migrate` y crear un comando personalizado `python manage.py seed_novatech` que pueble 3 usuarios de prueba (`admin`, `empleado`, `cliente`), categorías, productos, servicios y pedidos iniciales.
2. **Paso 2 (Plantillas Base, Autenticación en 2 Vistas y Validaciones JS en Tiempo Real):** Construir `templates/base_publica.html`, `templates/base_dashboard.html` (con logotipo SVG NovaTech y sidebar dinámico), `static/css/animaciones.css`, `static/js/validaciones_registro.js` (todas las longitudes mín./máx., checklist visual de 5 reglas en contraseña de 10+ chars, `fetch` de correo duplicado, checkbox obligatorio y botón bloqueado) y `static/js/login_dos_pasos.js` (2 vistas deslizantes tipo Google con botones siempre activos), más las vistas y decoradores de protección de rol en `usuarios`.
3. **Paso 3 (Sitio Web Público y Módulo Catálogo CRUD con Imágenes):** Construir todas las vistas de `core` (*Inicio* con slider, *Quiénes somos*, *Productos* dinámicos, *Servicios* dinámicos y *Contáctenos*) y el CRUD completo en `catalogo` (*Categorías*, *Productos* y *Servicios* con carga de imágenes y mensajes de guardado/error) + CRUD de *Usuarios/Clientes* en `usuarios`.
4. **Paso 4 (Carrito JS, Módulo de Ventas y los 3 Dashboards con Estadísticas):** Construir `static/js/carrito.js` conectado al catálogo público, el endpoint transaccional `POST /ventas/api/crear-pedido/`, los 3 Dashboards (`admin`, `empleado`, `cliente`) con KPIs, Chart.js y gestión completa de estados de pedidos, y exportar el script final `database.sql` desde phpMyAdmin.