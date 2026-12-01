document.addEventListener('DOMContentLoaded', () => {
    const STORAGE_KEY = 'novatech_carrito_v1';
    const drawerEl = document.getElementById('offcanvasCarrito');
    const backdropEl = document.getElementById('carrito-backdrop');
    const btnAbrirCarrito = document.getElementById('btn-abrir-carrito');
    const badgeContador = document.getElementById('carrito-contador');
    const listaEl = document.getElementById('carrito-lista');
    const vacioEl = document.getElementById('carrito-vacio');
    const checkoutBoxEl = document.getElementById('carrito-checkout-box');
    const subtotalEl = document.getElementById('carrito-subtotal');
    const totalEl = document.getElementById('carrito-total');
    const alertaEl = document.getElementById('carrito-alerta');
    const inputDireccion = document.getElementById('carrito-direccion');
    const inputObservaciones = document.getElementById('carrito-observaciones');
    const btnConfirmar = document.getElementById('btn-confirmar-compra');
    const btnVaciar = document.getElementById('btn-vaciar-carrito');
    const formCheckout = document.getElementById('form-carrito-checkout');
    const toastContainerJs = document.getElementById('toast-container-js');

    if (!drawerEl) return;

    const estaAutenticado = drawerEl.getAttribute('data-autenticado') === 'true';
    const loginUrl = drawerEl.getAttribute('data-login-url') || '/usuarios/login/';
    const apiCrearPedidoUrl = drawerEl.getAttribute('data-api-crear-pedido') || '/ventas/api/crear-pedido/';
    const dashboardUrl = drawerEl.getAttribute('data-dashboard-url') || '/ventas/dashboard/cliente/';

    function abrirDrawer() {
        drawerEl.classList.remove('translate-x-full');
        if (backdropEl) backdropEl.classList.remove('hidden');
        document.body.classList.add('overflow-hidden');
        if (window.ntRefreshIcons) window.ntRefreshIcons();
    }

    function cerrarDrawer() {
        drawerEl.classList.add('translate-x-full');
        if (backdropEl) backdropEl.classList.add('hidden');
        document.body.classList.remove('overflow-hidden');
    }

    if (btnAbrirCarrito) btnAbrirCarrito.addEventListener('click', abrirDrawer);
    if (backdropEl) backdropEl.addEventListener('click', cerrarDrawer);
    document.querySelectorAll('[data-drawer-close]').forEach((btn) => {
        btn.addEventListener('click', cerrarDrawer);
    });
    document.addEventListener('keydown', (e) => {
        if (e.key === 'Escape' && !drawerEl.classList.contains('translate-x-full')) {
            cerrarDrawer();
        }
    });

    function leerCarrito() {
        try {
            const raw = localStorage.getItem(STORAGE_KEY);
            const parsed = raw ? JSON.parse(raw) : [];
            return Array.isArray(parsed) ? parsed : [];
        } catch (_err) {
            return [];
        }
    }

    function guardarCarrito(items) {
        localStorage.setItem(STORAGE_KEY, JSON.stringify(items));
    }

    function formatearCOP(valor) {
        const num = Math.round(Number(valor) || 0);
        return '$' + num.toString().replace(/\B(?=(\d{3})+(?!\d))/g, '.');
    }

    function mostrarToast(mensaje, tipo = 'success') {
        if (!toastContainerJs) return;
        const colores = {
            success: 'bg-emerald-600 text-white border-emerald-500',
            danger: 'bg-rose-600 text-white border-rose-500',
            warning: 'bg-amber-500 text-slate-950 border-amber-400',
            info: 'bg-slate-900 text-white border-slate-700',
        };
        const el = document.createElement('div');
        el.className = `pointer-events-auto novatech-toast-enter flex items-center justify-between gap-3 px-4 py-3 rounded-xl shadow-lg border text-sm font-medium ${colores[tipo] || colores.info}`;
        el.setAttribute('role', 'alert');

        const span = document.createElement('span');
        span.textContent = mensaje;

        const closeBtn = document.createElement('button');
        closeBtn.type = 'button';
        closeBtn.className = 'opacity-80 hover:opacity-100 text-xs font-bold px-1';
        closeBtn.setAttribute('aria-label', 'Cerrar');
        closeBtn.textContent = '✕';
        closeBtn.addEventListener('click', () => el.remove());

        el.appendChild(span);
        el.appendChild(closeBtn);
        toastContainerJs.appendChild(el);

        setTimeout(() => {
            el.classList.add('opacity-0', 'transition-opacity', 'duration-300');
            setTimeout(() => el.remove(), 300);
        }, 3200);
    }

    function mostrarAlertaCarrito(tipo, texto, enlaceDashboard = false) {
        if (!alertaEl) return;
        const estilos = {
            success: 'bg-emerald-50 text-emerald-800 border-emerald-200',
            danger: 'bg-rose-50 text-rose-800 border-rose-200',
            warning: 'bg-amber-50 text-amber-800 border-amber-200',
        };
        alertaEl.className = `p-3 rounded-xl border text-xs font-medium mb-4 ${estilos[tipo] || estilos.warning}`;
        alertaEl.textContent = '';

        const span = document.createElement('span');
        span.textContent = texto + ' ';
        alertaEl.appendChild(span);

        if (enlaceDashboard && dashboardUrl) {
            const link = document.createElement('a');
            link.href = dashboardUrl;
            link.className = 'underline font-bold ml-1';
            link.textContent = 'Ver en mi panel';
            alertaEl.appendChild(link);
        }
    }

    function limpiarAlertaCarrito() {
        if (!alertaEl) return;
        alertaEl.className = 'hidden mb-4';
        alertaEl.textContent = '';
    }

    function renderizarCarrito() {
        const items = leerCarrito();
        const totalUnidades = items.reduce((acc, item) => acc + Number(item.cantidad || 0), 0);
        if (badgeContador) {
            badgeContador.textContent = String(totalUnidades);
        }

        if (!listaEl || !vacioEl || !checkoutBoxEl) return;

        if (items.length === 0) {
            listaEl.classList.add('hidden');
            listaEl.innerHTML = '';
            checkoutBoxEl.classList.add('hidden');
            vacioEl.classList.remove('hidden');
            if (subtotalEl) subtotalEl.textContent = '$0';
            if (totalEl) totalEl.textContent = '$0';
            return;
        }

        vacioEl.classList.add('hidden');
        listaEl.classList.remove('hidden');
        checkoutBoxEl.classList.remove('hidden');
        listaEl.innerHTML = '';

        let totalCompra = 0;

        items.forEach((item, idx) => {
            const precio = Number(item.precio) || 0;
            const cantidad = Number(item.cantidad) || 1;
            const subtotal = precio * cantidad;
            totalCompra += subtotal;

            const li = document.createElement('div');
            li.className = 'py-3.5';

            const filaTop = document.createElement('div');
            filaTop.className = 'flex justify-between items-start gap-3 mb-2.5';

            const infoDiv = document.createElement('div');
            const titulo = document.createElement('div');
            titulo.className = 'font-semibold text-sm text-slate-900 leading-snug';
            titulo.textContent = item.nombre;

            const meta = document.createElement('div');
            meta.className = 'text-xs text-slate-500 mt-0.5';
            const tipoEtiqueta = item.tipo === 'producto' ? 'Producto' : 'Servicio';
            meta.textContent = `${tipoEtiqueta} • ${formatearCOP(precio)} c/u`;

            infoDiv.appendChild(titulo);
            infoDiv.appendChild(meta);

            const btnEliminar = document.createElement('button');
            btnEliminar.type = 'button';
            btnEliminar.className = 'p-1.5 rounded-lg text-slate-400 hover:text-rose-600 hover:bg-rose-50 transition-colors';
            btnEliminar.setAttribute('aria-label', 'Eliminar ítem');
            btnEliminar.innerHTML = '<i data-lucide="trash-2" class="w-4 h-4"></i>';
            btnEliminar.addEventListener('click', () => {
                const actuales = leerCarrito();
                actuales.splice(idx, 1);
                guardarCarrito(actuales);
                renderizarCarrito();
            });

            filaTop.appendChild(infoDiv);
            filaTop.appendChild(btnEliminar);

            const filaBottom = document.createElement('div');
            filaBottom.className = 'flex justify-between items-center';

            const controles = document.createElement('div');
            controles.className = 'inline-flex items-center rounded-lg border border-slate-200 overflow-hidden bg-slate-50';

            const btnMenos = document.createElement('button');
            btnMenos.type = 'button';
            btnMenos.className = 'px-2.5 py-1 text-slate-700 hover:bg-slate-200 text-xs font-bold transition-colors';
            btnMenos.textContent = '−';
            btnMenos.addEventListener('click', () => {
                const actuales = leerCarrito();
                if (actuales[idx].cantidad > 1) {
                    actuales[idx].cantidad -= 1;
                } else {
                    actuales.splice(idx, 1);
                }
                guardarCarrito(actuales);
                renderizarCarrito();
            });

            const spanCant = document.createElement('span');
            spanCant.className = 'px-3 py-1 text-xs font-bold text-slate-900 bg-white font-mono-kpi border-x border-slate-200';
            spanCant.textContent = String(cantidad);

            const btnMas = document.createElement('button');
            btnMas.type = 'button';
            btnMas.className = 'px-2.5 py-1 text-slate-700 hover:bg-slate-200 text-xs font-bold transition-colors';
            btnMas.textContent = '+';
            btnMas.addEventListener('click', () => {
                const actuales = leerCarrito();
                const it = actuales[idx];
                if (it.tipo === 'producto' && Number(it.stock) > 0 && it.cantidad >= Number(it.stock)) {
                    mostrarToast(`Stock máximo alcanzado para ${it.nombre} (${it.stock}).`, 'warning');
                    return;
                }
                it.cantidad += 1;
                guardarCarrito(actuales);
                renderizarCarrito();
            });

            controles.appendChild(btnMenos);
            controles.appendChild(spanCant);
            controles.appendChild(btnMas);

            const spanSubtotal = document.createElement('span');
            spanSubtotal.className = 'font-mono-kpi font-bold text-sm text-blue-600';
            spanSubtotal.textContent = formatearCOP(subtotal);

            filaBottom.appendChild(controles);
            filaBottom.appendChild(spanSubtotal);

            li.appendChild(filaTop);
            li.appendChild(filaBottom);
            listaEl.appendChild(li);
        });

        const totalTexto = formatearCOP(totalCompra);
        if (subtotalEl) subtotalEl.textContent = totalTexto;
        if (totalEl) totalEl.textContent = totalTexto;
        if (window.ntRefreshIcons) window.ntRefreshIcons();
    }

    // Delegación global de botones "Agregar al carrito" / "Solicitar servicio"
    document.addEventListener('click', (event) => {
        const btn = event.target.closest('.btn-agregar-carrito');
        if (!btn) return;

        const tipo = btn.getAttribute('data-tipo');
        const id = Number(btn.getAttribute('data-id'));
        const nombre = btn.getAttribute('data-nombre') || '';
        const precio = parseFloat((btn.getAttribute('data-precio') || '0').replace(',', '.')) || 0;
        const stock = Number(btn.getAttribute('data-stock') || 0);

        if (!tipo || !id) return;
        if (tipo === 'producto' && stock <= 0) {
            mostrarToast(`El producto "${nombre}" no tiene stock disponible.`, 'danger');
            return;
        }

        const items = leerCarrito();
        const existente = items.find((i) => i.tipo === tipo && Number(i.id) === id);

        if (existente) {
            if (tipo === 'producto' && existente.cantidad + 1 > stock) {
                mostrarToast(`Solo hay ${stock} unidades disponibles de "${nombre}".`, 'warning');
                return;
            }
            existente.cantidad += 1;
            if (tipo === 'producto') existente.stock = stock;
        } else {
            items.push({
                tipo,
                id,
                nombre,
                precio,
                stock: tipo === 'producto' ? stock : null,
                cantidad: 1,
            });
        }

        guardarCarrito(items);
        limpiarAlertaCarrito();
        renderizarCarrito();
        mostrarToast(`"${nombre}" agregado al carrito.`, 'success');
    });

    if (btnVaciar) {
        btnVaciar.addEventListener('click', () => {
            guardarCarrito([]);
            limpiarAlertaCarrito();
            renderizarCarrito();
        });
    }

    if (btnConfirmar) {
        btnConfirmar.addEventListener('click', async () => {
            const items = leerCarrito();
            if (items.length === 0) {
                mostrarAlertaCarrito('warning', 'Tu carrito está vacío.');
                return;
            }

            if (!estaAutenticado) {
                const siguiente = encodeURIComponent(window.location.pathname || '/productos/');
                window.location.href = `${loginUrl}?next=${siguiente}`;
                return;
            }

            const direccion = inputDireccion ? inputDireccion.value.trim() : '';
            const observaciones = inputObservaciones ? inputObservaciones.value.trim() : '';

            if (direccion.length < 5 || direccion.length > 150) {
                if (inputDireccion) inputDireccion.classList.add('is-invalid');
                mostrarAlertaCarrito('danger', 'Ingresa una dirección de entrega válida (entre 5 y 150 caracteres).');
                return;
            }
            if (inputDireccion) inputDireccion.classList.remove('is-invalid');

            const csrfInput = formCheckout ? formCheckout.querySelector('input[name="csrfmiddlewaretoken"]') : null;
            const csrfToken = csrfInput ? csrfInput.value : '';

            btnConfirmar.disabled = true;
            limpiarAlertaCarrito();

            try {
                const resp = await fetch(apiCrearPedidoUrl, {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                        'Accept': 'application/json',
                        'X-CSRFToken': csrfToken,
                    },
                    body: JSON.stringify({
                        direccion_entrega: direccion,
                        observaciones,
                        items: items.map((i) => ({
                            tipo: i.tipo,
                            id: i.id,
                            cantidad: i.cantidad,
                        })),
                    }),
                });
                const data = await resp.json();

                if (resp.status === 401) {
                    const siguiente = encodeURIComponent(window.location.pathname || '/productos/');
                    window.location.href = `${loginUrl}?next=${siguiente}`;
                    return;
                }

                if (!resp.ok || !data.ok) {
                    mostrarAlertaCarrito('danger', data.mensaje || 'No se pudo procesar tu pedido.');
                    return;
                }

                guardarCarrito([]);
                if (inputObservaciones) inputObservaciones.value = '';
                renderizarCarrito();
                mostrarAlertaCarrito('success', data.mensaje || 'Pedido registrado exitosamente.', true);
                mostrarToast(data.mensaje || 'Compra confirmada.', 'success');
            } catch (_err) {
                mostrarAlertaCarrito('danger', 'Ocurrió un error de conexión al confirmar la compra.');
            } finally {
                btnConfirmar.disabled = false;
            }
        });
    }

    renderizarCarrito();
});
