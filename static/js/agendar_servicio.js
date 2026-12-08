// Agendamiento Interactivo de Servicios Técnicos + Calendario Mensual (Paso 12, PJAX-safe)
(function initAgendarServicioGlobal() {
    if (window.__ntCitasBound) return;
    window.__ntCitasBound = true;

    const tr = (clave, fallback) => (window.ntT ? window.ntT(clave, fallback) : fallback);
    const EMAIL_REGEX = /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/;
    const TEL_REGEX = /^[0-9]{7,12}$/;

    let estado = {
        servicioId: null,
        servicioNombre: '',
        servicioPrecio: '0',
        servicioPrecioFmt: '$0',
        servicioDuracion: '',
        modalidad: 'domicilio',
        mesActual: '',
        hoyIso: '',
        diasBloqueados: new Set(),
        fechaSeleccionada: '',
        direccionTienda: 'Punto físico NovaTech — Calle 50 # 45-20, Medellín',
    };

    function getEls() {
        const modal = document.getElementById('modalAgendarServicio');
        if (!modal) return null;
        return {
            modal,
            form: document.getElementById('form-agendar-servicio'),
            servicioNombre: document.getElementById('cita-servicio-nombre'),
            servicioDuracion: document.getElementById('cita-servicio-duracion'),
            servicioPrecio: document.getElementById('cita-servicio-precio'),
            inputNombre: document.getElementById('cita-nombre'),
            inputCorreo: document.getElementById('cita-correo'),
            inputTelefono: document.getElementById('cita-telefono'),
            domicilioBox: document.getElementById('cita-domicilio-box'),
            tiendaBox: document.getElementById('cita-tienda-box'),
            tiendaDireccion: document.getElementById('cita-tienda-direccion'),
            inputDireccion: document.getElementById('cita-direccion'),
            inputObs: document.getElementById('cita-observaciones'),
            calMesTitulo: document.getElementById('cita-cal-mes-titulo'),
            calGrid: document.getElementById('cita-cal-grid'),
            fechaResumen: document.getElementById('cita-fecha-resumen-texto'),
            errorBox: document.getElementById('cita-error'),
            errorTexto: document.getElementById('cita-error-texto'),
            btnContinuar: document.getElementById('btn-cita-continuar-pago'),
        };
    }

    function getMesLocalActual() {
        const ahora = new Date();
        const y = ahora.getFullYear();
        const m = String(ahora.getMonth() + 1).padStart(2, '0');
        return `${y}-${m}`;
    }

    function getHoyLocalIso() {
        const ahora = new Date();
        const y = ahora.getFullYear();
        const m = String(ahora.getMonth() + 1).padStart(2, '0');
        const d = String(ahora.getDate()).padStart(2, '0');
        return `${y}-${m}-${d}`;
    }

    function moverMes(mesStr, delta) {
        const [yStr, mStr] = (mesStr || getMesLocalActual()).split('-');
        const dt = new Date(Number(yStr), Number(mStr) - 1 + delta, 1);
        return `${dt.getFullYear()}-${String(dt.getMonth() + 1).padStart(2, '0')}`;
    }

    function formatearMesTitulo(mesStr) {
        const [yStr, mStr] = mesStr.split('-');
        const dt = new Date(Number(yStr), Number(mStr) - 1, 1);
        const lang = document.documentElement.lang === 'en' ? 'en-US' : 'es-CO';
        return new Intl.DateTimeFormat(lang, { month: 'long', year: 'numeric' }).format(dt);
    }

    function formatearFechaLegible(iso) {
        if (!iso) return tr('cita_sin_fecha', 'Selecciona un día disponible en el calendario.');
        const [y, m, d] = iso.split('-');
        return `${d}/${m}/${y}`;
    }

    function ocultarError(els) {
        if (!els || !els.errorBox) return;
        els.errorBox.classList.add('hidden');
        els.errorBox.classList.remove('anim-shake');
        if (els.errorTexto) els.errorTexto.textContent = '';
    }

    function mostrarError(els, mensaje) {
        if (!els || !els.errorBox || !els.errorTexto) return;
        els.errorTexto.textContent = mensaje;
        els.errorBox.classList.remove('hidden', 'anim-shake');
        void els.errorBox.offsetWidth;
        els.errorBox.classList.add('anim-shake');
    }

    function actualizarModalidadUI(els) {
        if (!els) return;
        const activo = 'p-3 rounded-2xl border border-blue-600 dark:border-cyan-400 bg-blue-50 dark:bg-blue-950/60 text-blue-700 dark:text-cyan-300 text-left transition-all shadow-xs';
        const inactivo = 'p-3 rounded-2xl border border-slate-200 dark:border-slate-700 bg-white dark:bg-slate-800 text-slate-600 dark:text-slate-300 hover:border-slate-300 dark:hover:border-slate-600 text-left transition-all';

        els.modal.querySelectorAll('[data-cita-modalidad]').forEach((btn) => {
            const mod = btn.getAttribute('data-cita-modalidad');
            btn.className = mod === estado.modalidad ? activo : inactivo;
        });

        if (els.domicilioBox) els.domicilioBox.classList.toggle('hidden', estado.modalidad !== 'domicilio');
        if (els.tiendaBox) els.tiendaBox.classList.toggle('hidden', estado.modalidad !== 'tienda');
        ocultarError(els);
    }

    function renderizarCalendario(els) {
        if (!els || !els.calGrid) return;
        if (els.calMesTitulo) els.calMesTitulo.textContent = formatearMesTitulo(estado.mesActual);
        if (els.fechaResumen) {
            els.fechaResumen.textContent = estado.fechaSeleccionada
                ? `${formatearFechaLegible(estado.fechaSeleccionada)} (${estado.modalidad === 'tienda' ? tr('cita_mod_tienda', 'Punto físico (tienda)') : tr('cita_mod_domicilio', 'A domicilio')})`
                : tr('cita_sin_fecha', 'Selecciona un día disponible en el calendario.');
        }

        const [yStr, mStr] = estado.mesActual.split('-');
        const anio = Number(yStr);
        const mesIdx = Number(mStr) - 1;
        const primerDia = new Date(anio, mesIdx, 1);
        const totalDias = new Date(anio, mesIdx + 1, 0).getDate();
        const offsetLunes = (primerDia.getDay() + 6) % 7;
        const hoy = estado.hoyIso || getHoyLocalIso();

        els.calGrid.innerHTML = '';

        for (let i = 0; i < offsetLunes; i++) {
            const empty = document.createElement('div');
            empty.className = 'h-9';
            els.calGrid.appendChild(empty);
        }

        for (let dia = 1; dia <= totalDias; dia++) {
            const iso = `${anio}-${String(mesIdx + 1).padStart(2, '0')}-${String(dia).padStart(2, '0')}`;
            const esPasado = iso < hoy;
            const esBloqueado = estado.diasBloqueados.has(iso);
            const esSeleccionado = estado.fechaSeleccionada === iso;

            const btn = document.createElement('button');
            btn.type = 'button';
            btn.textContent = String(dia);
            btn.setAttribute('data-cita-dia', iso);

            if (esBloqueado) {
                btn.disabled = true;
                btn.title = tr('cita_leg_bloqueado', 'Ocupado / Bloqueado');
                btn.className = 'h-9 rounded-xl text-xs font-mono-kpi font-bold bg-rose-50 dark:bg-rose-950/60 text-rose-500 dark:text-rose-400 border border-rose-200 dark:border-rose-800 line-through cursor-not-allowed';
            } else if (esPasado) {
                btn.disabled = true;
                btn.className = 'h-9 rounded-xl text-xs font-mono-kpi text-slate-400 dark:text-slate-600 bg-slate-100/70 dark:bg-slate-800/40 opacity-50 cursor-not-allowed';
            } else if (esSeleccionado) {
                btn.className = 'h-9 rounded-xl text-xs font-mono-kpi font-extrabold bg-blue-600 text-white shadow-sm shadow-blue-600/30 ring-2 ring-blue-300 dark:ring-cyan-400 transition-all';
            } else {
                btn.className = 'h-9 rounded-xl text-xs font-mono-kpi font-bold bg-white dark:bg-slate-900 text-emerald-700 dark:text-emerald-300 border border-emerald-200 dark:border-emerald-800/70 hover:bg-emerald-50 dark:hover:bg-emerald-950/60 hover:border-emerald-400 transition-all';
            }

            els.calGrid.appendChild(btn);
        }
    }

    async function cargarDisponibilidadMes(els, mesStr) {
        if (!els) return;
        estado.mesActual = mesStr || getMesLocalActual();
        const urlBase = els.modal.getAttribute('data-api-disponibilidad') || '/ventas/api/citas/disponibilidad/';
        try {
            const resp = await fetch(`${urlBase}?mes=${encodeURIComponent(estado.mesActual)}`, {
                headers: { 'Accept': 'application/json' },
            });
            const data = await resp.json();
            if (resp.ok && data.ok) {
                estado.hoyIso = data.hoy || getHoyLocalIso();
                estado.diasBloqueados = new Set(data.dias_bloqueados || []);
                if (data.direccion_tienda) {
                    estado.direccionTienda = data.direccion_tienda;
                    if (els.tiendaDireccion) els.tiendaDireccion.textContent = data.direccion_tienda;
                }
                if (estado.fechaSeleccionada && estado.diasBloqueados.has(estado.fechaSeleccionada)) {
                    estado.fechaSeleccionada = '';
                }
            }
        } catch (_err) {
            estado.hoyIso = getHoyLocalIso();
        }
        renderizarCalendario(els);
    }

    function abrir(cfg) {
        const els = getEls();
        if (!els || !cfg) return;

        estado.servicioId = Number(cfg.id);
        estado.servicioNombre = cfg.nombre || '';
        estado.servicioPrecio = String(cfg.precio || '0');
        estado.servicioPrecioFmt = cfg.precioFmt || '$0';
        estado.servicioDuracion = cfg.duracion || '';
        estado.modalidad = 'domicilio';
        estado.fechaSeleccionada = '';
        estado.mesActual = getMesLocalActual();

        if (els.servicioNombre) els.servicioNombre.textContent = estado.servicioNombre;
        if (els.servicioDuracion) {
            els.servicioDuracion.innerHTML = estado.servicioDuracion
                ? `<i data-lucide="clock" class="w-3 h-3"></i> ${estado.servicioDuracion}`
                : '';
        }
        if (els.servicioPrecio) els.servicioPrecio.textContent = estado.servicioPrecioFmt;

        if (els.inputNombre && !els.inputNombre.value.trim()) {
            els.inputNombre.value = els.modal.getAttribute('data-usuario-nombre') || '';
        }
        if (els.inputCorreo && !els.inputCorreo.value.trim()) {
            els.inputCorreo.value = els.modal.getAttribute('data-usuario-correo') || '';
        }
        if (els.inputTelefono && !els.inputTelefono.value.trim()) {
            els.inputTelefono.value = els.modal.getAttribute('data-usuario-telefono') || '';
        }
        if (els.inputDireccion && !els.inputDireccion.value.trim()) {
            els.inputDireccion.value = els.modal.getAttribute('data-usuario-direccion') || '';
        }
        if (els.inputObs) els.inputObs.value = '';

        ocultarError(els);
        actualizarModalidadUI(els);
        cargarDisponibilidadMes(els, estado.mesActual);

        if (els.modal.parentElement !== document.body) {
            document.body.appendChild(els.modal);
        }
        const panel = els.modal.querySelector('.nt-modal-panel-enter');
        if (panel) panel.scrollTop = 0;

        els.modal.classList.remove('hidden');
        els.modal.classList.add('flex');
        els.modal.style.display = 'flex';
        document.body.classList.add('overflow-hidden');
        if (window.ntRefreshIcons) window.ntRefreshIcons();
    }

    function cerrar() {
        const els = getEls();
        if (!els) return;
        els.modal.classList.add('hidden');
        els.modal.classList.remove('flex');
        els.modal.style.display = 'none';
        document.body.classList.remove('overflow-hidden');
    }

    document.addEventListener('click', (event) => {
        const trigger = event.target.closest('[data-agendar-servicio]');
        if (trigger) {
            event.preventDefault();
            const id = trigger.getAttribute('data-id');
            if (!id) return;
            const cfg = {
                id,
                nombre: trigger.getAttribute('data-nombre') || '',
                precio: trigger.getAttribute('data-precio') || '0',
                precioFmt: trigger.getAttribute('data-precio-fmt') || '$0',
                duracion: trigger.getAttribute('data-duracion') || '',
            };
            if (typeof window.ntCerrarDetalleCatalogo === 'function') {
                window.ntCerrarDetalleCatalogo();
            }
            abrir(cfg);
            return;
        }

        if (event.target.closest('[data-cita-close]')) {
            event.preventDefault();
            cerrar();
            return;
        }

        const modalEl = document.getElementById('modalAgendarServicio');
        if (modalEl && event.target === modalEl) {
            cerrar();
            return;
        }

        const modBtn = event.target.closest('[data-cita-modalidad]');
        if (modBtn) {
            const els = getEls();
            estado.modalidad = modBtn.getAttribute('data-cita-modalidad') || 'domicilio';
            actualizarModalidadUI(els);
            renderizarCalendario(els);
            return;
        }

        const diaBtn = event.target.closest('[data-cita-dia]');
        if (diaBtn && !diaBtn.disabled) {
            const els = getEls();
            estado.fechaSeleccionada = diaBtn.getAttribute('data-cita-dia') || '';
            ocultarError(els);
            renderizarCalendario(els);
            return;
        }

        if (event.target.closest('#btn-cita-mes-prev')) {
            const els = getEls();
            cargarDisponibilidadMes(els, moverMes(estado.mesActual, -1));
            return;
        }

        if (event.target.closest('#btn-cita-mes-next')) {
            const els = getEls();
            cargarDisponibilidadMes(els, moverMes(estado.mesActual, 1));
        }
    });

    document.addEventListener('submit', (event) => {
        if (!event.target || event.target.id !== 'form-agendar-servicio') return;
        event.preventDefault();
        const els = getEls();
        if (!els) return;
        ocultarError(els);

        const estaAutenticado = els.modal.getAttribute('data-autenticado') === 'true';
        const loginUrl = els.modal.getAttribute('data-login-url') || '/usuarios/login/';
        if (!estaAutenticado) {
            const siguiente = encodeURIComponent(window.location.pathname || '/servicios/');
            window.location.href = `${loginUrl}?next=${siguiente}`;
            return;
        }

        const nombre = els.inputNombre ? els.inputNombre.value.trim() : '';
        const correo = els.inputCorreo ? els.inputCorreo.value.trim() : '';
        const telefono = els.inputTelefono ? els.inputTelefono.value.trim() : '';
        const direccion = estado.modalidad === 'domicilio'
            ? (els.inputDireccion ? els.inputDireccion.value.trim() : '')
            : estado.direccionTienda;
        const observaciones = els.inputObs ? els.inputObs.value.trim() : '';

        if (
            nombre.length < 2 || nombre.length > 80 ||
            correo.length < 6 || correo.length > 80 || !EMAIL_REGEX.test(correo) ||
            !TEL_REGEX.test(telefono) ||
            (estado.modalidad === 'domicilio' && (direccion.length < 5 || direccion.length > 160))
        ) {
            mostrarError(
                els,
                tr('cita_err_campos', 'Completa nombre (2-80), correo válido, teléfono (7-12 dígitos) y dirección si es a domicilio.'),
            );
            return;
        }

        if (!estado.fechaSeleccionada || estado.diasBloqueados.has(estado.fechaSeleccionada)) {
            mostrarError(els, tr('cita_err_fecha', 'Selecciona un día disponible en el calendario.'));
            return;
        }

        const csrfInput = els.form ? els.form.querySelector('input[name="csrfmiddlewaretoken"]') : null;
        const csrfToken = csrfInput ? csrfInput.value : '';
        const precioNum = parseFloat(String(estado.servicioPrecio).replace(',', '.')) || 0;

        cerrar();

        if (window.NovaPaySandbox && typeof window.NovaPaySandbox.abrir === 'function') {
            window.NovaPaySandbox.abrir({
                tipoFlujo: 'cita',
                apiCitasAgendarUrl: els.modal.getAttribute('data-api-agendar') || '/ventas/api/citas/agendar/',
                loginUrl,
                dashboardUrl: els.modal.getAttribute('data-dashboard-url') || '/ventas/dashboard/cliente/',
                csrfToken,
                usuarioNombre: nombre,
                usuarioDocumento: '',
                direccion: `${formatearFechaLegible(estado.fechaSeleccionada)} • ${direccion}`,
                items: [{
                    tipo: 'servicio',
                    id: estado.servicioId,
                    nombre: `${estado.servicioNombre} (${formatearFechaLegible(estado.fechaSeleccionada)})`,
                    precio: precioNum,
                    cantidad: 1,
                }],
                citaPayload: {
                    servicio_id: estado.servicioId,
                    nombre_cliente: nombre,
                    correo_cliente: correo,
                    telefono_cliente: telefono,
                    modalidad: estado.modalidad,
                    direccion,
                    fecha_cita: estado.fechaSeleccionada,
                    observaciones,
                },
            });
        }
    });

    document.addEventListener('keydown', (event) => {
        if (event.key === 'Escape') {
            const modalEl = document.getElementById('modalAgendarServicio');
            if (modalEl && !modalEl.classList.contains('hidden')) {
                cerrar();
            }
        }
    });

    document.addEventListener('nt:page-loaded', () => {
        const modalEl = document.getElementById('modalAgendarServicio');
        if (modalEl && !modalEl.classList.contains('hidden')) {
            cerrar();
        }
    });

    window.NovaTechCitas = {
        abrir,
        cerrar,
    };
})();
