# Estado del Proyecto — NovaTech

> **Regla:** Mantener este archivo conciso (< 100 líneas). Todo agente debe leerlo junto a `AGENTS.md` y `PRD.md` al iniciar, y actualizarlo al finalizar cada paso o tarea.

## 1. Estado Actual
* **Fase:** **Empaquetado para despliegue multiplataforma (Windows / Linux Mint)**
* **Rama activa:** `main` (`https://github.com/Exitium330/NovaTech.git`)
* **Fecha límite de entrega SENA:** `2026-12-07`
* **Última actualización:** `2026-12-01`

## 2. Progreso de los 4 Pasos + Rediseño UI
* [x] **Paso 1:** `.gitignore`, configuración MySQL (`novatech_db`), 7 modelos ORM (`usuarios`, `catalogo`, `ventas`, `core`), migraciones y comando `seed_novatech`
* [x] **Paso 2:** Plantillas base (`base_publica.html`, `base_dashboard.html`), `animaciones.css`, Registro con validaciones JS en tiempo real + espejo backend, Login animado en 2 vistas estilo Google y `@rol_requerido`
* [x] **Paso 3:** Sitio público informativo (`core`), CRUD de Categorías/Productos/Servicios con imágenes (`catalogo`), CRUD Usuarios (`usuarios`), seguridad anti-caché post-logout y Toasts
* [x] **Paso 4:** Carrito interactivo JS (`carrito.js`), `POST /ventas/api/crear-pedido/` transaccional, 3 Dashboards (`admin` con KPIs + Chart.js, `empleado`, `cliente`), Gestión de Ventas (`/ventas/gestion/`) y exportación de `database.sql`
* [x] **Rediseño Modern Tech Store & SaaS:** Eliminado Bootstrap al 100%, **Tailwind CSS (CDN) + CSS3 + Lucide Icons + Google Fonts**, motor nativo `ui_novatech.js` y **10 imágenes reales** en `media/productos/` y `media/servicios/`.

## 3. Decisiones Clave Cerradas (`PRD.md`)
* **Stack Frontend:** Tailwind CSS CDN + CSS3 personalizado (`animaciones.css`) + Lucide Icons + Vanilla JS (`ui_novatech.js`, `validaciones_registro.js`, `login_dos_pasos.js`, `carrito.js`, `catalogo_preview.js`) + Chart.js 4.
* **Integridad y Seguridad:** Cero `django.contrib.admin`, cero Bootstrap, cabeceras `no-store` + `pageshow` anti-`bfcache` post-logout, y transacciones atómicas en pedidos con devolución automática de stock.

## 4. Paquete Multiplataforma Verificado
* **Dependencias:** `requirements.txt` (`Django==4.2`, `PyMySQL`, `pillow`, `asgiref`, `sqlparse`, `tzdata`).
* **Base de Datos MySQL:** Esquema **`novatech_db`** (`utf8mb4`), exportado completo en **`database.sql`** en la raíz.
* **Catálogo Ilustrado:** 6 productos en `media/productos/*.png` y 4 servicios en `media/servicios/*.png` listos para clonación directa.

## 5. Mapa de Rutas y Endpoints Activos
* **`core`:** `/`, `/nosotros/`, `/productos/`, `/servicios/`, `/contacto/`.
* **`usuarios`:** `/usuarios/registro/`, `/usuarios/login/`, `/usuarios/logout/`, `/usuarios/gestion/` (CRUD), APIs `/usuarios/api/verificar-correo/`, `verificar-username/`, `verificar-usuario/`.
* **`catalogo`:** `/catalogo/categorias/`, `/catalogo/productos/`, `/catalogo/servicios/`.
* **`ventas`:** `POST /ventas/api/crear-pedido/`, `/ventas/dashboard/admin/`, `/ventas/dashboard/empleado/`, `/ventas/dashboard/cliente/` (y `/perfil/`), `/ventas/gestion/`.

## 6. Siguiente Acción Exacta
* Clonar en equipo Linux Mint o computadores del equipo de trabajo, importar `database.sql`, crear `venv` e instalar `requirements.txt`.
