// Pasarela de Pago Gratuita de Prueba: NovaPay Sandbox (Paso 9, PJAX-safe)
(function initNovaPaySandboxGlobal() {
    if (window.__ntNovaPayBound) return;
    window.__ntNovaPayBound = true;

    const tr = (clave, fallback) => (window.ntT ? window.ntT(clave, fallback) : fallback);

    function formatearCOP(valor) {
        const num = Math.round(Number(valor) || 0);
        return '$' + num.toString().replace(/\B(?=(\d{3})+(?!\d))/g, '.');
    }

    let estado = {
        metodo: 'tarjeta',
        escenario: 'aprobado',
        procesando: false,
        contexto: null,
        referenciaActual: '',
    };

    function getEls() {
        const modal = document.getElementById('modalNovaPaySandbox');
        if (!modal) return null;
        return {
            modal,
            vistaCheckout: document.getElementById('novapay-vista-checkout'),
            vistaComprobante: document.getElementById('novapay-vista-comprobante'),
            resumenItems: document.getElementById('novapay-resumen-items'),
            resumenDireccion: document.getElementById('novapay-resumen-direccion'),
            resumenTotal: document.getElementById('novapay-resumen-total'),
            panelTarjeta: document.getElementById('novapay-panel-tarjeta'),
            panelPse: document.getElementById('novapay-panel-pse'),
            panelNequi: document.getElementById('novapay-panel-nequi'),
            cardNum: document.getElementById('np-card-num'),
            cardTitular: document.getElementById('np-card-titular'),
            cardExp: document.getElementById('np-card-exp'),
            cardCvv: document.getElementById('np-card-cvv'),
            pseBanco: document.getElementById('np-pse-banco'),
            psePersona: document.getElementById('np-pse-persona'),
            pseDoc: document.getElementById('np-pse-doc'),
            nequiCel: document.getElementById('np-nequi-cel'),
            errorBox: document.getElementById('novapay-error'),
            errorTexto: document.getElementById('novapay-error-texto'),
            btnPagar: document.getElementById('btn-novapay-pagar'),
            btnCancelar: document.getElementById('btn-novapay-cancelar'),
            btnClose: document.getElementById('btn-novapay-close'),
            spinner: document.getElementById('novapay-pagar-spinner'),
            pagarIcon: document.getElementById('novapay-pagar-icon'),
            pagarTexto: document.getElementById('novapay-pagar-texto'),
            compIconWrap: document.getElementById('novapay-comp-icon-wrap'),
            compTitulo: document.getElementById('novapay-comp-titulo'),
            compSubtitulo: document.getElementById('novapay-comp-subtitulo'),
            compReferencia: document.getElementById('novapay-comp-referencia'),
            compOrden: document.getElementById('novapay-comp-orden'),
            compFecha: document.getElementById('novapay-comp-fecha'),
            compMetodo: document.getElementById('novapay-comp-metodo'),
            compEstadoPago: document.getElementById('novapay-comp-estado-pago'),
            compDireccion: document.getElementById('novapay-comp-direccion'),
            compItems: document.getElementById('novapay-comp-items'),
            compTotal: document.getElementById('novapay-comp-total'),
            compCitaBox: document.getElementById('novapay-comp-cita-box'),
            compCitaCodigo: document.getElementById('novapay-comp-cita-codigo'),
            compCitaFecha: document.getElementById('novapay-comp-cita-fecha'),
            compCitaModalidad: document.getElementById('novapay-comp-cita-modalidad'),
            btnMisPedidos: document.getElementById('btn-novapay-mis-pedidos'),
            copiarTexto: document.getElementById('novapay-copiar-texto'),
        };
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

    function actualizarMetodoUI(els) {
        if (!els) return;
        const botones = els.modal.querySelectorAll('[data-novapay-metodo]');
        botones.forEach((btn) => {
            const activo = btn.getAttribute('data-novapay-metodo') === estado.metodo;
            btn.className = activo
                ? 'flex items-center justify-center gap-1.5 px-3 py-2.5 rounded-xl border border-blue-600 dark:border-cyan-400 bg-blue-50 dark:bg-blue-950/60 text-blue-700 dark:text-cyan-300 text-xs font-bold shadow-xs transition-all'
                : 'flex items-center justify-center gap-1.5 px-3 py-2.5 rounded-xl border border-slate-200 dark:border-slate-700 bg-white dark:bg-slate-800 text-slate-600 dark:text-slate-300 hover:border-slate-300 dark:hover:border-slate-600 text-xs font-semibold transition-all';
        });
        if (els.panelTarjeta) els.panelTarjeta.classList.toggle('hidden', estado.metodo !== 'tarjeta');
        if (els.panelPse) els.panelPse.classList.toggle('hidden', estado.metodo !== 'pse');
        if (els.panelNequi) els.panelNequi.classList.toggle('hidden', estado.metodo !== 'nequi');
        ocultarError(els);
    }

    function actualizarEscenarioUI(els) {
        if (!els) return;
        const estilos = {
            aprobado: 'px-3 py-2.5 rounded-xl border border-emerald-500 bg-emerald-50 dark:bg-emerald-950/60 text-emerald-700 dark:text-emerald-300 text-xs font-bold flex items-center justify-center gap-1.5 transition-all',
            pendiente_verificacion: 'px-3 py-2.5 rounded-xl border border-amber-500 bg-amber-50 dark:bg-amber-950/60 text-amber-800 dark:text-amber-300 text-xs font-bold flex items-center justify-center gap-1.5 transition-all',
            rechazado: 'px-3 py-2.5 rounded-xl border border-rose-500 bg-rose-50 dark:bg-rose-950/60 text-rose-700 dark:text-rose-300 text-xs font-bold flex items-center justify-center gap-1.5 transition-all',
        };
        const inactivo = 'px-3 py-2.5 rounded-xl border border-slate-200 dark:border-slate-700 bg-white dark:bg-slate-800 text-slate-600 dark:text-slate-300 hover:border-slate-300 dark:hover:border-slate-600 text-xs font-semibold flex items-center justify-center gap-1.5 transition-all';

        els.modal.querySelectorAll('[data-novapay-escenario]').forEach((btn) => {
            const esc = btn.getAttribute('data-novapay-escenario');
            btn.className = esc === estado.escenario ? (estilos[esc] || inactivo) : inactivo;
        });
        ocultarError(els);
    }

    function autocompletarMetodo(els, metodo) {
        if (!els) return;
        const nombreDefecto = (estado.contexto && estado.contexto.usuarioNombre) || 'Cliente NovaTech';
        const docDefecto = (estado.contexto && estado.contexto.usuarioDocumento) || '1020304050';

        if (metodo === 'tarjeta') {
            if (els.cardNum) els.cardNum.value = '4242 4242 4242 4242';
            if (els.cardTitular) els.cardTitular.value = nombreDefecto;
            if (els.cardExp) els.cardExp.value = '12/28';
            if (els.cardCvv) els.cardCvv.value = '123';
        } else if (metodo === 'pse') {
            if (els.pseBanco) els.pseBanco.value = 'Bancolombia';
            if (els.psePersona) els.psePersona.value = 'Natural';
            if (els.pseDoc) els.pseDoc.value = docDefecto;
        } else if (metodo === 'nequi') {
            if (els.nequiCel) els.nequiCel.value = '3001234567';
        }
        ocultarError(els);
    }

    function validarFormularioMetodo(els) {
        if (!els) return false;
        if (estado.metodo === 'tarjeta') {
            const num = (els.cardNum ? els.cardNum.value : '').replace(/\s+/g, '');
            const exp = (els.cardExp ? els.cardExp.value : '').trim();
            const cvv = (els.cardCvv ? els.cardCvv.value : '').trim();
            const expOk = /^(0[1-9]|1[0-2])\/\d{2}$/.test(exp);
            const cvvOk = /^\d{3,4}$/.test(cvv);
            if (!/^\d{16}$/.test(num) || !expOk || !cvvOk) {
                mostrarError(els, tr('np_err_tarjeta', 'Completa un número de tarjeta de 16 dígitos, vencimiento MM/AA y CVV válido.'));
                return false;
            }
            return true;
        }
        if (estado.metodo === 'pse') {
            const banco = (els.pseBanco ? els.pseBanco.value : '').trim();
            const doc = (els.pseDoc ? els.pseDoc.value : '').trim();
            if (!banco || !/^[0-9]{5,15}$/.test(doc)) {
                mostrarError(els, tr('np_err_pse', 'Selecciona un banco e ingresa un documento válido (mín. 5 dígitos).'));
                return false;
            }
            return true;
        }
        if (estado.metodo === 'nequi') {
            const cel = (els.nequiCel ? els.nequiCel.value : '').trim();
            if (!/^3\d{9}$/.test(cel)) {
                mostrarError(els, tr('np_err_nequi', 'Ingresa un número celular Nequi válido de 10 dígitos.'));
                return false;
            }
            return true;
        }
        return false;
    }

    function setProcesando(els, activo) {
        estado.procesando = activo;
        if (!els) return;
        if (els.btnPagar) els.btnPagar.disabled = activo;
        if (els.btnCancelar) els.btnCancelar.disabled = activo;
        if (els.btnClose) els.btnClose.disabled = activo;
        if (els.spinner) els.spinner.classList.toggle('hidden', !activo);
        if (els.pagarIcon) els.pagarIcon.classList.toggle('hidden', activo);
        if (els.pagarTexto) {
            els.pagarTexto.textContent = activo
                ? tr('np_procesando', 'Procesando pago en NovaPay Sandbox...')
                : tr('np_btn_pagar', 'Pagar ahora (Sandbox)');
        }
    }

    function mostrarComprobante(els, data, items) {
        if (!els || !els.vistaCheckout || !els.vistaComprobante) return;
        const esPendiente = data.estado_pago === 'pendiente_verificacion';
        estado.referenciaActual = data.referencia_pago || '';

        if (els.compIconWrap) {
            els.compIconWrap.className = esPendiente
                ? 'w-14 h-14 mx-auto rounded-2xl flex items-center justify-center bg-amber-100 dark:bg-amber-950/70 text-amber-600 dark:text-amber-400'
                : 'w-14 h-14 mx-auto rounded-2xl flex items-center justify-center bg-emerald-100 dark:bg-emerald-950/70 text-emerald-600 dark:text-emerald-400';
            els.compIconWrap.innerHTML = esPendiente
                ? '<i data-lucide="clock" class="w-7 h-7"></i>'
                : '<i data-lucide="check-circle-2" class="w-7 h-7"></i>';
        }
        if (els.compTitulo) {
            els.compTitulo.textContent = esPendiente
                ? tr('np_comp_pendiente_titulo', 'Pedido Registrado • Pago en Verificación')
                : tr('np_comp_aprobado_titulo', '¡Pago Aprobado en NovaPay Sandbox!');
        }
        if (els.compSubtitulo) {
            els.compSubtitulo.textContent = esPendiente
                ? tr('np_comp_pendiente_sub', 'La orden se creó y quedó pendiente de confirmación bancaria simulada.')
                : tr('np_comp_aprobado_sub', 'Tu pedido fue confirmado y el inventario se actualizó correctamente.');
        }

        if (els.compReferencia) els.compReferencia.textContent = estado.referenciaActual;
        if (els.copiarTexto) els.copiarTexto.textContent = tr('np_comp_copiar', 'Copiar');
        if (els.compOrden) els.compOrden.textContent = data.codigo_cita ? data.codigo_cita : `#${data.pedido_id}`;
        if (els.compFecha) els.compFecha.textContent = data.fecha_hora || '';
        if (els.compMetodo) els.compMetodo.textContent = data.metodo_pago_label || '';

        if (els.compCitaBox) {
            if (data.codigo_cita) {
                if (els.compCitaCodigo) els.compCitaCodigo.textContent = data.codigo_cita;
                if (els.compCitaFecha) els.compCitaFecha.textContent = data.fecha_cita_fmt || data.fecha_cita || '';
                if (els.compCitaModalidad) els.compCitaModalidad.textContent = data.modalidad_label || '';
                els.compCitaBox.classList.remove('hidden');
            } else {
                els.compCitaBox.classList.add('hidden');
            }
        }

        if (els.compEstadoPago) {
            els.compEstadoPago.className = esPendiente
                ? 'inline-flex items-center px-2 py-0.5 rounded-full text-[11px] font-bold bg-amber-100 dark:bg-amber-950/70 text-amber-800 dark:text-amber-300'
                : 'inline-flex items-center px-2 py-0.5 rounded-full text-[11px] font-bold bg-emerald-100 dark:bg-emerald-950/70 text-emerald-700 dark:text-emerald-300';
            els.compEstadoPago.textContent = esPendiente
                ? tr('np_esc_pendiente', 'Pendiente de Verificación')
                : tr('np_esc_aprobado', 'Pago Aprobado');
        }

        if (els.compDireccion) els.compDireccion.textContent = data.direccion_entrega || '';
        if (els.compTotal) els.compTotal.textContent = formatearCOP(data.total);

        if (els.compItems) {
            els.compItems.innerHTML = '';
            (items || []).forEach((it) => {
                const li = document.createElement('li');
                li.className = 'px-4 py-2.5 flex items-center justify-between gap-3';
                const left = document.createElement('span');
                left.className = 'text-slate-700 dark:text-slate-200 font-medium truncate';
                left.textContent = `${it.nombre} × ${it.cantidad}`;
                const right = document.createElement('span');
                right.className = 'font-mono-kpi font-semibold text-slate-900 dark:text-slate-100 shrink-0';
                right.textContent = formatearCOP((Number(it.precio) || 0) * (Number(it.cantidad) || 1));
                li.appendChild(left);
                li.appendChild(right);
                els.compItems.appendChild(li);
            });
        }

        if (els.btnMisPedidos && estado.contexto && estado.contexto.dashboardUrl) {
            els.btnMisPedidos.setAttribute('href', estado.contexto.dashboardUrl);
            const spanLbl = els.btnMisPedidos.querySelector('span');
            if (spanLbl) {
                spanLbl.textContent = data.codigo_cita
                    ? tr('cita_btn_mis_citas', 'Ver en Mi Panel')
                    : tr('np_btn_mis_pedidos', 'Ir a Mis Pedidos');
            }
        }

        els.vistaCheckout.classList.add('hidden');
        els.vistaComprobante.classList.remove('hidden');
        const panel = els.modal.querySelector('.nt-modal-panel-enter');
        if (panel) panel.scrollTop = 0;
        if (window.ntRefreshIcons) window.ntRefreshIcons();
    }

    function abrir(contexto) {
        const els = getEls();
        if (!els) return;

        estado.contexto = contexto || {};
        estado.metodo = 'tarjeta';
        estado.escenario = 'aprobado';
        estado.referenciaActual = '';
        setProcesando(els, false);
        ocultarError(els);

        const items = estado.contexto.items || [];
        const totalUnidades = items.reduce((acc, i) => acc + (Number(i.cantidad) || 1), 0);
        const totalMonto = items.reduce((acc, i) => acc + ((Number(i.precio) || 0) * (Number(i.cantidad) || 1)), 0);

        if (els.resumenItems) els.resumenItems.textContent = String(totalUnidades);
        if (els.resumenDireccion) els.resumenDireccion.textContent = estado.contexto.direccion || '';
        if (els.resumenTotal) els.resumenTotal.textContent = formatearCOP(totalMonto);

        autocompletarMetodo(els, 'tarjeta');
        actualizarMetodoUI(els);
        actualizarEscenarioUI(els);

        if (els.vistaCheckout) els.vistaCheckout.classList.remove('hidden');
        if (els.vistaComprobante) els.vistaComprobante.classList.add('hidden');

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
        if (estado.procesando) return;
        const els = getEls();
        if (!els) return;
        els.modal.classList.add('hidden');
        els.modal.classList.remove('flex');
        els.modal.style.display = 'none';
        document.body.classList.remove('overflow-hidden');
    }

    async function ejecutarPago() {
        if (estado.procesando || !estado.contexto) return;
        const els = getEls();
        if (!els) return;
        ocultarError(els);

        if (!validarFormularioMetodo(els)) return;

        setProcesando(els, true);

        try {
            await new Promise((resolve) => setTimeout(resolve, 650));

            const esCita = estado.contexto.tipoFlujo === 'cita' && estado.contexto.citaPayload;
            const targetUrl = esCita ? estado.contexto.apiCitasAgendarUrl : estado.contexto.apiCrearPedidoUrl;
            const bodyPayload = esCita
                ? {
                    ...estado.contexto.citaPayload,
                    metodo_pago: estado.metodo,
                    escenario_pago: estado.escenario,
                }
                : {
                    direccion_entrega: estado.contexto.direccion,
                    observaciones: estado.contexto.observaciones || '',
                    metodo_pago: estado.metodo,
                    escenario_pago: estado.escenario,
                    items: (estado.contexto.items || []).map((i) => ({
                        tipo: i.tipo,
                        id: i.id,
                        cantidad: i.cantidad,
                    })),
                };

            const resp = await fetch(targetUrl, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'Accept': 'application/json',
                    'X-CSRFToken': estado.contexto.csrfToken || '',
                },
                body: JSON.stringify(bodyPayload),
            });

            if (resp.status === 401 && estado.contexto.loginUrl) {
                const siguiente = encodeURIComponent(window.location.pathname || '/productos/');
                window.location.href = `${estado.contexto.loginUrl}?next=${siguiente}`;
                return;
            }

            const data = await resp.json();
            if (!resp.ok || !data.ok) {
                const msg = resp.status === 402
                    ? tr('np_err_rechazado', data.mensaje || 'Pago rechazado por fondos insuficientes (NovaPay Sandbox).')
                    : (data.mensaje || tr('cart_err_procesar', 'No se pudo procesar tu pedido.'));
                mostrarError(els, msg);
                return;
            }

            const itemsComprados = [...(estado.contexto.items || [])];
            if (typeof estado.contexto.onSuccess === 'function') {
                estado.contexto.onSuccess(data);
            }
            mostrarComprobante(els, data, itemsComprados);
        } catch (_err) {
            mostrarError(els, tr('cart_err_conexion', 'Ocurrió un error de conexión al confirmar la compra.'));
        } finally {
            setProcesando(els, false);
        }
    }

    document.addEventListener('click', (event) => {
        const metodoBtn = event.target.closest('[data-novapay-metodo]');
        if (metodoBtn && !estado.procesando) {
            const els = getEls();
            estado.metodo = metodoBtn.getAttribute('data-novapay-metodo') || 'tarjeta';
            actualizarMetodoUI(els);
            return;
        }

        const escBtn = event.target.closest('[data-novapay-escenario]');
        if (escBtn && !estado.procesando) {
            const els = getEls();
            estado.escenario = escBtn.getAttribute('data-novapay-escenario') || 'aprobado';
            actualizarEscenarioUI(els);
            return;
        }

        if (event.target.closest('#btn-np-auto-tarjeta')) {
            autocompletarMetodo(getEls(), 'tarjeta');
            return;
        }
        if (event.target.closest('#btn-np-auto-pse')) {
            autocompletarMetodo(getEls(), 'pse');
            return;
        }
        if (event.target.closest('#btn-np-auto-nequi')) {
            autocompletarMetodo(getEls(), 'nequi');
            return;
        }

        if (event.target.closest('#btn-novapay-pagar')) {
            ejecutarPago();
            return;
        }

        if (event.target.closest('#btn-novapay-copiar')) {
            const els = getEls();
            if (estado.referenciaActual && navigator.clipboard && navigator.clipboard.writeText) {
                navigator.clipboard.writeText(estado.referenciaActual).then(() => {
                    if (els && els.copiarTexto) {
                        els.copiarTexto.textContent = tr('np_comp_copiado', '¡Copiado!');
                        setTimeout(() => {
                            if (els.copiarTexto) els.copiarTexto.textContent = tr('np_comp_copiar', 'Copiar');
                        }, 1800);
                    }
                }).catch(() => {});
            }
            return;
        }

        if (event.target.closest('[data-novapay-close]')) {
            cerrar();
            return;
        }

        const modalEl = document.getElementById('modalNovaPaySandbox');
        if (modalEl && event.target === modalEl) {
            cerrar();
        }
    });

    document.addEventListener('keydown', (event) => {
        if (event.key === 'Escape') {
            const modalEl = document.getElementById('modalNovaPaySandbox');
            if (modalEl && !modalEl.classList.contains('hidden')) {
                cerrar();
            }
        }
    });

    document.addEventListener('nt:page-loaded', () => {
        estado.procesando = false;
        const modalEl = document.getElementById('modalNovaPaySandbox');
        if (modalEl && !modalEl.classList.contains('hidden')) {
            cerrar();
        }
    });

    window.NovaPaySandbox = {
        abrir,
        cerrar,
    };
})();
