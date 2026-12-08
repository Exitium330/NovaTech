# Estado del Proyecto — NovaTech

> **Regla:** Mantener este archivo conciso (< 100 líneas). Todo agente debe leerlo junto a `AGENTS.md` y `PRD.md` al iniciar, y actualizarlo al finalizar cada paso o tarea.

## 1. Estado Actual
* **Fase:** **Pasos 1–13 completados (proyecto listo para sustentación)**
* **Rama activa:** `main` (`https://github.com/Exitium330/NovaTech.git`)
* **Última actualización:** `2026-12-08`

## 2. Progreso de Pasos
* [x] **Pasos 1–9 (`2c829c1`):** Base MySQL, auth 2 vistas, catálogo CRUD + imágenes, carrito transaccional + miniaturas, 3 dashboards por rol, Dark Mode, ES/EN, avatar perfil, modales 2 columnas + zoom y pasarela **NovaPay Sandbox**.
* [x] **Paso 10 + mejoras UI:** Logo realista (`logo_novatech.png`), navbar descongestionada, rol único en sidebar, modales en `/productos/` y `/servicios/`, carrusel 10s (`hero_*.jpg`) y traducción `|tr_cat:idioma`.
* [x] **Pasos 11–12:** Servicios fuera del carrito → formulario de cita + modalidad (domicilio/tienda) + calendario mensual con bloqueo diario (`#modalAgendarServicio` + `agendar_servicio.js`) → pago integrado en **NovaPay Sandbox** (`CitaServicio`, migraciones `0003`/`0004`) y gestión en paneles.
* [x] **Paso 13:** Script SQL entregable actualizado (`database.sql` con 16 tablas, 14 FKs y datos de prueba validado en BD temporal) + documento local de estudio y sustentación (`GUIA_SUSTENTACION_NOVATECH.md`, excluido en `.gitignore`).

## 3. Decisiones Clave Cerradas (`PRD.md`)
* **Flujo Diferenciado Productos vs. Servicios:** Productos físicos usan carrito + NovaPay; servicios técnicos primero diligencian datos, modalidad y día disponible en calendario, y luego se pagan en NovaPay (si el pago es rechazado `402`, la cita no se crea ni bloquea el día).
* **Cupo Diario:** 1 cita activa por día (`CUPO_CITAS_POR_DIA = 1`); al cancelar desde Admin/Empleado, el día queda libre nuevamente.
* **Documentación de Sustentación:** `GUIA_SUSTENTACION_NOVATECH.md` reside exclusivamente en local (`.gitignore`); `database.sql` y `README.md` sí forman parte del repositorio remoto en GitHub.

## 4. Mapa de Rutas y Endpoints Activos
* **`core`:** `/`, `/nosotros/`, `/productos/`, `/servicios/`, `/contacto/`, `/cambiar-idioma/`.
* **`usuarios`:** `/usuarios/registro/`, `/usuarios/login/`, `/usuarios/logout/`, `/usuarios/perfil/`, `/usuarios/gestion/`.
* **`catalogo`:** `/catalogo/categorias/`, `/catalogo/productos/`, `/catalogo/servicios/`.
* **`ventas`:** `POST /ventas/api/crear-pedido/`, `GET /ventas/api/citas/disponibilidad/`, `POST /ventas/api/citas/agendar/`, `POST /ventas/citas/<id>/estado/`, dashboards `admin`/`empleado`/`cliente` y `/ventas/gestion/`.

## 5. Siguiente Acción Exacta
* Proyecto verificado y sincronizado en `origin/main` (`database.sql` actualizado en GitHub y `GUIA_SUSTENTACION_NOVATECH.md` disponible localmente para estudio previo a la sustentación).
