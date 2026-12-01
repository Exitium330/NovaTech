# Reglas Obligatorias para Agentes y Sub-agentes de Antigravity — Proyecto NovaTech

Este documento define las normas estrictas de arquitectura, calidad de código, validaciones, control de versiones y reporte que el agente orquestador y todos sus sub-agentes deben cumplir sin excepciones antes, durante y después de cada tarea.

---

## 1. Fuente Única de Verdad y Estructura del Proyecto (`NovaTech`)

1. **Fuente Única de Verdad en la Raíz:**
   * Los archivos maestros **`PRD.md`**, **`AGENTS.md`** y **`STATUS.md`** residen **únicamente** en la carpeta raíz del proyecto (`NovaTech/`).
   * **Prohibido duplicarlos** dentro de subcarpetas (`core/`, `usuarios/`, `catalogo/`, `ventas/`). Toda actualización de alcance o avance se realiza exclusivamente sobre estos tres archivos en la raíz.
2. **Estructura Verificada del Proyecto (Repositorio Único Django 4.2):**
   * `novatech/`: Configuración central (`settings.py`, `urls.py`, `__init__.py`, `wsgi.py`, `asgi.py`).
   * `core/`: App de sitio público informativo (*Inicio*, *Quiénes somos*, *Productos* públicos, *Servicios* públicos, *Contáctenos*).
   * `usuarios/`: App de modelo `Usuario` personalizado, Registro, Login en 2 vistas, protección de rutas por rol y CRUD de usuarios/clientes.
   * `catalogo/`: App de CRUD de `Categoria`, `Producto` y `Servicio` con subida de imágenes.
   * `ventas/`: App de `Pedido`, `DetallePedido`, API JSON del carrito y Dashboards de `admin`, `empleado` y `cliente`.
   * `templates/`: Plantillas HTML organizadas por app (`base_publica.html`, `base_dashboard.html`, `core/`, `usuarios/`, `catalogo/`, `ventas/`).
   * `static/`: Archivos estáticos organizados en `static/css/` y `static/js/`.
   * `media/`: Carpeta de subida de imágenes de productos y servicios.
   * `venv/`: Entorno virtual aislado de Python (nunca commitear).

---

## 2. Protección de Código Funcional (Política Anti-Regresión)

1. **Lectura Obligatoria y Memoria Continua (`STATUS.md`):**
   * Antes de escribir o editar cualquier archivo, lee completamente `PRD.md`, `AGENTS.md` y `STATUS.md` desde la raíz.
   * Al finalizar cada paso o tarea, actualiza obligatoriamente `STATUS.md` (manteniéndolo conciso, **menor a 100 líneas**) con el progreso de los 4 pasos, decisiones cerradas, mapa de URLs/vistas activas y la siguiente acción exacta.
2. **Política "Cero Suposiciones":**
   * Nunca asumas que un archivo, modelo, campo, ruta o plantilla existe: léelo o verifícalo directamente antes de editar.
   * Si surge una duda no resuelta en `PRD.md` o `STATUS.md`, detente y pregunta al usuario en lugar de improvisar.
3. **Ediciones Quirúrgicas y Alcance Acotado:**
   * Nunca reescribas un archivo completo cuando solo debas agregar una vista, corregir una validación o ajustar un estilo. Realiza modificaciones quirúrgicas sin romper módulos ya probados.
   * Si delegas tareas a sub-agentes, asigna responsabilidades aisladas por aplicación (`core`, `usuarios`, `catalogo`, `ventas`) para evitar colisiones sobre el mismo archivo.
4. **Prohibiciones Tecnológicas Absolutas:**
   * **Prohibido usar `django.contrib.admin` (`/admin`):** Ningún enlace ni flujo del proyecto puede depender del admin nativo de Django.
   * **Prohibido introducir Bootstrap, Node.js, Express, React, Vue, TypeScript o jQuery.**
   * **Prohibido almacenar contraseñas sin hash** o saltarse la validación espejo en el backend de Django.

---

## 3. Reglas Críticas de Validación, Seguridad e Identidad Visual

1. **Validaciones en Tiempo Real (Registro — `validaciones_registro.js`):**
   * Respetar al pie de la letra las longitudes mínimas y máximas del `PRD.md`: Nombres (`2-30`), Apellidos (`2-30`), Usuario (`5-20`), Correo (`6-40` + `fetch` de duplicados en vivo), Documento (`5-15`), Teléfono (`7-12`), Dirección (`5-50`), Contraseña (`10-64`), Confirmar Contraseña (`10-64`).
   * Contraseña de **mínimo 10 caracteres** con checklist visual en tiempo real de las 5 reglas (longitud >= 10, minúscula, mayúscula, número, carácter especial `@#$%&*!`).
   * Rechazar campos compuestos solo por espacios en blanco (`.trim()`), exigir checkbox `acepto_datos` marcado y mantener el botón **"Crear Cuenta" `disabled`** hasta que todo sea válido.
2. **Login en 2 Vistas estilo Google (`login_dos_pasos.js`):**
   * Vista 1 (correo/usuario + validación `fetch`) -> animación deslizante (`translateX`) -> Vista 2 (contraseña), con efecto `shake` en errores.
   * Ambos botones (**"Siguiente"** e **"Ingresar"**) deben estar **activos todo el tiempo** y los mensajes de error no deben revelar información sensible.
3. **Protección de Rutas por Rol:**
   * Usar decoradores personalizados (`@rol_requerido('admin')`, `@rol_requerido('admin', 'empleado')`, `@login_required`) en todas las vistas privadas. Si un usuario autenticado intenta acceder a un panel de otro rol, redirigir a su propio dashboard o mostrar acceso denegado limpio.
4. **Identidad Visual y Zona Horaria:**
   * Usar Tailwind CSS + CSS3 nativo + Lucide Icons + tipografías Google Fonts (`Plus Jakarta Sans`, `Inter`, `JetBrains Mono`) con la paleta "Modern Tech Store & SaaS" (`#090D16`, `#0B0F19`, `#2563EB`, `#06B6D4`, `#F8FAFC`, `#F1F5F9`) y el logotipo SVG oficial.
   * Configurar `TIME_ZONE = 'America/Bogota'` y `LANGUAGE_CODE = 'es-co'` en `novatech/settings.py`.

---

## 4. Control de Versiones, Pruebas y Conventional Commits

1. **`.gitignore` Obligatorio:**
   * Excluir `venv/`, `__pycache__/`, `*.pyc`, `db.sqlite3`, `.env` y archivos temporales antes de inicializar o subir el repositorio.
2. **Ramas de Trabajo (Prohibido trabajar directo en `main`):**
   * Si el repositorio Git ya está inicializado, verifica `git status` y `git branch --show-current`. Crea y trabaja en ramas por paso (`feat/paso-1-base`, `feat/paso-2-auth`, `feat/paso-3-catalogo`, `feat/paso-4-ventas`).
3. **Verificación Técnica Antes de Proponer Commit:**
   * Ejecutar `python manage.py check` y `python manage.py makemigrations --check --dry-run` sin errores ni migraciones pendientes.
   * Verificar que el servidor arranque limpio (`python manage.py runserver`) y que las tablas en MySQL (`novatech_db`) coincidan con los modelos.
4. **Flujo Estricto Aprobación -> Commit -> Push:**
   * **Detente y pide aprobación al usuario** para que pruebe en su navegador antes de ejecutar `git commit`.
   * Usa Conventional Commits en español (`feat(usuarios): ...`, `db(modelos): ...`, `fix(carrito): ...`).
   * **Nunca ejecutes `git push` ni `merge` a `main` sin autorización explícita del usuario.**

---

## 5. Protocolo de Parada y Formato de Reporte Obligatorio

1. **Condiciones de Parada (STOP — Máximo 3 Intentos):**
   * Si intentas corregir un error de migración, MySQL, JavaScript o plantilla **3 veces seguidas** y persiste, detente inmediatamente, reporta el archivo exacto y el error literal, y pide revisión antes de seguir.
2. **Formato de Reporte Obligatorio al Cerrar cada Paso o Tarea:**
   1. **Tabla de estado:** `Módulo / App | Ítem | ¿Listo? | Commit SHA | Nota breve` *(colocar `Pendiente aprobación` mientras el usuario prueba)*.
   2. **Verificación:** Resultado de `python manage.py check`, estado de tablas en `novatech_db` y consola del navegador sin errores JS.
   3. **Explicación sencilla ("plastilina") — `### Resumen sencillo de lo que hicimos`:** Máximo 5 líneas en lenguaje cotidiano (sin tecnicismos) explicando qué se construyó, cómo se prueba en el navegador y qué sigue.
   4. **Siguiente paso:** Indicación clara para avanzar al siguiente paso del `PRD.md`.