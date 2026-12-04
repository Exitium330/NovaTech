# Estado del Proyecto — NovaTech

> **Regla:** Mantener este archivo conciso (< 100 líneas). Todo agente debe leerlo junto a `AGENTS.md` y `PRD.md` al iniciar, y actualizarlo al finalizar cada paso o tarea.

## 1. Estado Actual
* **Fase:** **Proyecto completo, con Tailwind local, `README.md` multiplataforma y sincronizado en GitHub (`main`)**
* **Rama activa:** `main` (`https://github.com/Exitium330/NovaTech.git`)
* **Fecha límite de entrega SENA:** `2026-12-07`
* **Última actualización:** `2026-12-04`

## 2. Progreso de los 4 Pasos + Mejoras
* [x] **Paso 1:** `.gitignore`, configuración MySQL (`novatech_db`), 7 modelos ORM, migraciones y comando `seed_novatech`
* [x] **Paso 2:** Plantillas base, `animaciones.css`, Registro con validaciones en vivo, Login animado 2 vistas y `@rol_requerido`
* [x] **Paso 3:** Sitio público (`core`), CRUD de Categorías/Productos/Servicios (`catalogo`), CRUD Usuarios (`usuarios`), seguridad anti-caché post-logout y Toasts
* [x] **Paso 4:** Carrito JS (`carrito.js`), `POST /ventas/api/crear-pedido/`, 3 Dashboards (`admin` + Chart.js, `empleado`, `cliente`), Gestión de Ventas y `database.sql`
* [x] **Rediseño Modern Tech Store & SaaS + Navegación Fluida:** Tailwind CSS + Lucide (`jsdelivr defer`) + guardia `nt-preload` anti-FOUC + PJAX Vanilla JS (`ui_novatech.js`) + 10 imágenes reales en `media/`.
* [x] **Fix pantalla en blanco y Tailwind local:** Tailwind CSS v3.4 servido localmente en `static/js/tailwindcss.js` desde `base_publica.html` y `base_dashboard.html`, con guardia `typeof tailwind !== 'undefined'`, `<noscript>` y respaldo de remoción `nt-preload` en `ui_novatech.js`.
* [x] **Documentación:** `README.md` con guía de clonación e instalación en Windows y Linux.

## 3. Decisiones Clave Cerradas (`PRD.md`)
* **Navegación Sin Parpadeo:** PJAX nativo en `ui_novatech.js` reemplaza solo `#nt-main-content` y `#nt-primary-nav` dentro del mismo `data-layout`, manteniendo fijos navbar/sidebar y ejecutando inicializadores en `nt:page-loaded`.
* **Integridad y Seguridad:** Cero `django.contrib.admin`, cero Bootstrap, Tailwind local (`static/js/tailwindcss.js`), cabeceras `no-store` + `pageshow` anti-`bfcache` post-logout, y transacciones atómicas en pedidos.

## 4. Paquete Multiplataforma Verificado
* **Dependencias:** `requirements.txt` (`Django==4.2`, `PyMySQL`, `pillow`, `asgiref`, `sqlparse`, `tzdata`).
* **Base de Datos MySQL:** Esquema **`novatech_db`** (`utf8mb4`), exportado completo en **`database.sql`**.
* **Catálogo Ilustrado:** 6 productos en `media/productos/*.png` y 4 servicios en `media/servicios/*.png`.

## 5. Mapa de Rutas y Endpoints Activos
* **`core`:** `/`, `/nosotros/`, `/productos/`, `/servicios/`, `/contacto/`.
* **`usuarios`:** `/usuarios/registro/`, `/usuarios/login/`, `/usuarios/logout/`, `/usuarios/gestion/`, APIs `verificar-correo/`, `verificar-username/`, `verificar-usuario/`.
* **`catalogo`:** `/catalogo/categorias/`, `/catalogo/productos/`, `/catalogo/servicios/`.
* **`ventas`:** `POST /ventas/api/crear-pedido/`, `/ventas/dashboard/admin/`, `/ventas/dashboard/empleado/`, `/ventas/dashboard/cliente/` (y `/perfil/`), `/ventas/gestion/`.

## 6. Siguiente Acción Exacta
* Clonar desde `https://github.com/Exitium330/NovaTech.git` siguiendo `README.md` (Windows o Linux) o actualizar con `git pull origin main`.
