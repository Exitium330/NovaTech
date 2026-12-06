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
    const usuarioNombre = drawerEl.getAttribute('data-usuario-nombre') || '';
    const usuarioDocumento = drawerEl.getAttribute('data-usuario-documento') || '';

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

    const tr = (clave, fallback) => (window.ntT ? window.ntT(clave, fallback) : fallback);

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
        closeBtn.setAttribute('aria-label', tr('msg_cerrar', 'Cerrar'));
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
            success: 'bg-emerald-50 dark:bg-emerald-950/60 text-emerald-800 dark:text-emerald-200 border-emerald-200 dark:border-emerald-800',
            danger: 'bg-rose-50 dark:bg-rose-950/60 text-rose-800 dark:text-rose-200 border-rose-200 dark:border-rose-800',
            warning: 'bg-amber-50 dark:bg-amber-950/60 text-amber-800 dark:text-amber-200 border-amber-200 dark:border-amber-800',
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
            link.textContent = tr('cart_ver_panel', 'Ver en mi panel');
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

            const itemMain = document.createElement('div');
            itemMain.className = 'flex items-start gap-3 min-w-0 flex-1';

            const thumbWrap = document.createElement('div');
            thumbWrap.className = 'w-14 h-14 aspect-square rounded-xl overflow-hidden shrink-0 border border-slate-200 dark:border-slate-700 bg-slate-100 dark:bg-slate-800 flex items-center justify-center';
            const iconoFallback = item.tipo === 'producto' ? 'laptop' : 'wrench';

            const renderFallbackThumb = () => {
                thumbWrap.innerHTML = `<i data-lucide="${iconoFallback}" class="w-6 h-6 text-slate-400 dark:text-slate-500"></i>`;
                if (window.ntRefreshIcons) window.ntRefreshIcons();
            };

            if (item.imagen) {
                const img = document.createElement('img');
                img.src = item.imagen;
                img.alt = item.nombre || '';
                img.className = 'w-full h-full object-cover object-center';
                img.addEventListener('error', renderFallbackThumb, { once: true });
                thumbWrap.appendChild(img);
            } else {
                thumbWrap.innerHTML = `<i data-lucide="${iconoFallback}" class="w-6 h-6 text-slate-400 dark:text-slate-500"></i>`;
            }

            const infoDiv = document.createElement('div');
            infoDiv.className = 'min-w-0';
            const titulo = document.createElement('div');
            titulo.className = 'font-semibold text-sm text-slate-900 dark:text-slate-100 leading-snug';
            titulo.textContent = item.nombre;

            const meta = document.createElement('div');
            meta.className = 'text-xs text-slate-500 dark:text-slate-400 mt-0.5';
            const tipoEtiqueta = item.tipo === 'producto'
                ? tr('cart_producto', 'Producto')
                : tr('cart_servicio', 'Servicio');
            meta.textContent = `${tipoEtiqueta} • ${formatearCOP(precio)} ${tr('cart_cada_uno', 'c/u')}`;

            infoDiv.appendChild(titulo);
            infoDiv.appendChild(meta);
            itemMain.appendChild(thumbWrap);
            itemMain.appendChild(infoDiv);

            const btnEliminar = document.createElement('button');
            btnEliminar.type = 'button';
            btnEliminar.className = 'shrink-0 p-1.5 rounded-lg text-slate-400 hover:text-rose-600 hover:bg-rose-50 dark:hover:bg-rose-950/60 dark:hover:text-rose-400 transition-colors';
            btnEliminar.setAttribute('aria-label', tr('cart_eliminar_item', 'Eliminar ítem'));
            btnEliminar.innerHTML = '<i data-lucide="trash-2" class="w-4 h-4"></i>';
            btnEliminar.addEventListener('click', () => {
                const actuales = leerCarrito();
                actuales.splice(idx, 1);
                guardarCarrito(actuales);
                renderizarCarrito();
            });

            filaTop.appendChild(itemMain);
            filaTop.appendChild(btnEliminar);

            const filaBottom = document.createElement('div');
            filaBottom.className = 'flex justify-between items-center';

            const controles = document.createElement('div');
            controles.className = 'inline-flex items-center rounded-lg border border-slate-200 dark:border-slate-700 overflow-hidden bg-slate-50 dark:bg-slate-800';

            const btnMenos = document.createElement('button');
            btnMenos.type = 'button';
            btnMenos.className = 'px-2.5 py-1 text-slate-700 dark:text-slate-200 hover:bg-slate-200 dark:hover:bg-slate-700 text-xs font-bold transition-colors';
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
            spanCant.className = 'px-3 py-1 text-xs font-bold text-slate-900 dark:text-slate-100 bg-white dark:bg-slate-900 font-mono-kpi border-x border-slate-200 dark:border-slate-700';
            spanCant.textContent = String(cantidad);

            const btnMas = document.createElement('button');
            btnMas.type = 'button';
            btnMas.className = 'px-2.5 py-1 text-slate-700 dark:text-slate-200 hover:bg-slate-200 dark:hover:bg-slate-700 text-xs font-bold transition-colors';
            btnMas.textContent = '+';
            btnMas.addEventListener('click', () => {
                const actuales = leerCarrito();
                const it = actuales[idx];
                if (it.tipo === 'producto' && Number(it.stock) > 0 && it.cantidad >= Number(it.stock)) {
                    mostrarToast(`${tr('cart_stock_max_prefix', 'Stock máximo alcanzado para')} ${it.nombre} (${it.stock}).`, 'warning');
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
            spanSubtotal.className = 'font-mono-kpi font-bold text-sm text-blue-600 dark:text-cyan-400';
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
        const cantidadSolicitada = Math.max(1, parseInt(btn.getAttribute('data-cantidad') || '1', 10) || 1);
        let imagen = btn.getAttribute('data-imagen') || '';
        if (!imagen) {
            const cardPadre = btn.closest('[data-detalle-card], article');
            if (cardPadre) {
                imagen = cardPadre.getAttribute('data-imagen') || '';
                if (!imagen) {
                    const imgCard = cardPadre.querySelector('img[src]');
                    if (imgCard) imagen = imgCard.getAttribute('src') || '';
                }
            }
        }

        if (!tipo || !id) return;
        if (tipo === 'producto' && stock <= 0) {
            mostrarToast(`${tr('cart_sin_stock_prefix', 'El producto')} "${nombre}" ${tr('cart_sin_stock_suffix', 'no tiene stock disponible.')}`, 'danger');
            return;
        }

        const items = leerCarrito();
        const existente = items.find((i) => i.tipo === tipo && Number(i.id) === id);

        if (existente) {
            if (tipo === 'producto' && existente.cantidad + cantidadSolicitada > stock) {
                mostrarToast(`${tr('cart_stock_disp_prefix', 'Solo hay')} ${stock} ${tr('cart_stock_disp_mid', 'unidades disponibles de')} "${nombre}".`, 'warning');
                return;
            }
            existente.cantidad += cantidadSolicitada;
            if (tipo === 'producto') existente.stock = stock;
            if (imagen) existente.imagen = imagen;
        } else {
            if (tipo === 'producto' && cantidadSolicitada > stock) {
                mostrarToast(`${tr('cart_stock_disp_prefix', 'Solo hay')} ${stock} ${tr('cart_stock_disp_mid', 'unidades disponibles de')} "${nombre}".`, 'warning');
                return;
            }
            items.push({
                tipo,
                id,
                nombre,
                precio,
                stock: tipo === 'producto' ? stock : null,
                cantidad: tipo === 'producto' ? cantidadSolicitada : 1,
                imagen,
            });
        }

        guardarCarrito(items);
        limpiarAlertaCarrito();
        renderizarCarrito();
        mostrarToast(`"${nombre}" ${tr('cart_agregado_toast', 'agregado al carrito.')}`, 'success');

        if (btn.getAttribute('data-close-detail-modal') === 'true' && typeof window.ntCerrarDetalleCatalogo === 'function') {
            window.ntCerrarDetalleCatalogo();
        }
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
                mostrarAlertaCarrito('warning', tr('cart_err_vacio', 'Tu carrito está vacío.'));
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
                mostrarAlertaCarrito('danger', tr('cart_err_direccion', 'Ingresa una dirección de entrega válida (entre 5 y 150 caracteres).'));
                return;
            }
            if (inputDireccion) inputDireccion.classList.remove('is-invalid');

            const csrfInput = formCheckout ? formCheckout.querySelector('input[name="csrfmiddlewaretoken"]') : null;
            const csrfToken = csrfInput ? csrfInput.value : '';

            if (window.NovaPaySandbox && typeof window.NovaPaySandbox.abrir === 'function') {
                limpiarAlertaCarrito();
                cerrarDrawer();
                window.NovaPaySandbox.abrir({
                    items,
                    direccion,
                    observaciones,
                    csrfToken,
                    apiCrearPedidoUrl,
                    loginUrl,
                    dashboardUrl,
                    usuarioNombre,
                    usuarioDocumento,
                    onSuccess: (data) => {
                        guardarCarrito([]);
                        if (inputObservaciones) inputObservaciones.value = '';
                        renderizarCarrito();
                        const refTxt = data.referencia_pago ? ` (${data.referencia_pago})` : '';
                        mostrarToast(`${data.mensaje || tr('cart_ok_toast', 'Compra confirmada.')}${refTxt}`, 'success');
                    },
                });
                return;
            }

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
                    mostrarAlertaCarrito('danger', data.mensaje || tr('cart_err_procesar', 'No se pudo procesar tu pedido.'));
                    return;
                }

                guardarCarrito([]);
                if (inputObservaciones) inputObservaciones.value = '';
                renderizarCarrito();
                mostrarAlertaCarrito('success', data.mensaje || tr('cart_ok_pedido', 'Pedido registrado exitosamente.'), true);
                mostrarToast(data.mensaje || tr('cart_ok_toast', 'Compra confirmada.'), 'success');
            } catch (_err) {
                mostrarAlertaCarrito('danger', tr('cart_err_conexion', 'Ocurrió un error de conexión al confirmar la compra.'));
            } finally {
                btnConfirmar.disabled = false;
            }
        });
    }

    renderizarCarrito();
});
