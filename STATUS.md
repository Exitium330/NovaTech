# Estado del Proyecto — NovaTech

> **Regla:** Mantener este archivo conciso (< 100 líneas). Todo agente debe leerlo junto a `AGENTS.md` y `PRD.md` al iniciar, y actualizarlo al finalizar cada paso o tarea.

## 1. Estado Actual
* **Fase:** **Pasos 5 a 9 completados, verificados y subidos a GitHub (`main`)**
* **Rama activa:** `main` (`https://github.com/Exitium330/NovaTech.git`)
* **Fecha límite de entrega SENA:** `2026-12-07`
* **Última actualización:** `2026-12-06`

## 2. Progreso de Pasos
* [x] **Paso 1–4 + Tailwind local + PJAX + `README.md`:** Base MySQL, 7 modelos, auth 2 vistas, catálogo CRUD + 10 imágenes `media/`, carrito transaccional, 3 dashboards, `tailwindcss.js` local y PJAX (`nt:page-loaded`).
* [x] **Paso 5:** Botón único "Cerrar sesión" en sidebar, Modo Oscuro (`darkMode: 'class'` + `localStorage`) y Multilenguaje `ES/EN` (`/cambiar-idioma/` + `core/i18n.py`).
* [x] **Paso 6:** Imagen de perfil `Usuario.avatar` (`media/perfiles/`), carga opcional con preview circular `FileReader` y botón "Quitar imagen", vista **Mi Perfil** (`/usuarios/perfil/`).
* [x] **Paso 7:** Paneles diferenciados por rol (**Admin** Azul/Índigo, **Empleado** Esmeralda/Teal con alertas stock `<= 5` y mensajes, **Cliente** Cian/Violeta con barra de progreso) + auditoría cruzada `@rol_requerido`.
* [x] **Paso 8:** Modales interactivos de 2 columnas (`#modalDetalleCatalogo`), zoom suave, cantidad en productos, miniaturas de productos/servicios en `carrito.js`.
* [x] **Paso 9:** Pasarela de pago simulada **NovaPay Sandbox** (`#modalNovaPaySandbox` + `novapay_sandbox.js`), métodos Tarjeta/PSE/Nequi con autocompletado, escenarios Aprobado/Pendiente/Rechazado (`402`), código único `NT-PAY-` y comprobante visual.

## 3. Decisiones Clave Cerradas (`PRD.md`)
* **Navegación Sin Parpadeo:** PJAX en `ui_novatech.js` reemplaza solo `#nt-main-content` y `#nt-primary-nav` dentro del mismo `data-layout`, ejecutando inicializadores en `nt:page-loaded`.
* **Modales Fuera de `<main>`:** Modales globales (`#modalDetalleCatalogo`, `#modalNovaPaySandbox`) viven bajo `<body>` y `.nt-fade-in` finaliza en `transform: none` para garantizar centrado estricto en viewport.
* **Pasarela Sandbox Atómica:** `Pedido` persiste `metodo_pago`, `estado_pago` y `referencia_pago` (`NT-PAY-YYYYXXXX`); el escenario `rechazado` retorna HTTP `402` sin crear orden ni tocar inventario.

## 4. Mapa de Rutas y Endpoints Activos
* **`core`:** `/`, `/nosotros/`, `/productos/`, `/servicios/`, `/contacto/`, `/cambiar-idioma/`.
* **`usuarios`:** `/usuarios/registro/`, `/usuarios/login/`, `/usuarios/logout/`, `/usuarios/perfil/`, `/usuarios/gestion/`, APIs `verificar-correo/`, `verificar-username/`, `verificar-usuario/`.
* **`catalogo`:** `/catalogo/categorias/`, `/catalogo/productos/`, `/catalogo/servicios/`.
* **`ventas`:** `POST /ventas/api/crear-pedido/`, `/ventas/dashboard/admin/`, `/ventas/dashboard/empleado/`, `/ventas/dashboard/cliente/` (y `/perfil/`), `/ventas/gestion/`, `POST /ventas/mensajes/<id>/leido/`.

## 5. Siguiente Acción Exacta
* Proyecto listo en `main` (`22` pruebas automatizadas aprobadas). Realizar pruebas finales de aceptación y demostración del sistema.
