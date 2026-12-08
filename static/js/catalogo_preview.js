function initCatalogoUI() {
    // Vista previa instantánea de imagen subida en formularios de Producto y Servicio
    const inputImagen = document.querySelector('[data-imagen-input]');
    const previewImg = document.getElementById('imagen-preview');
    const previewPlaceholder = document.getElementById('imagen-preview-placeholder');
    const errorImagen = document.getElementById('error-imagen-cliente');

    const extensionesValidas = ['jpg', 'jpeg', 'png', 'webp'];
    const maxBytes = 5 * 1024 * 1024;
    let objectUrlActual = null;

    if (inputImagen && previewImg && inputImagen.dataset.ntBound !== '1') {
        inputImagen.dataset.ntBound = '1';
        inputImagen.addEventListener('change', () => {
            const archivo = inputImagen.files && inputImagen.files[0];
            if (errorImagen) {
                errorImagen.textContent = '';
                errorImagen.classList.add('hidden');
            }
            inputImagen.classList.remove('is-invalid');

            if (!archivo) return;

            const ext = (archivo.name.split('.').pop() || '').toLowerCase();
            if (!extensionesValidas.includes(ext)) {
                inputImagen.classList.add('is-invalid');
                if (errorImagen) {
                    errorImagen.textContent = 'Formato no permitido. Usa JPG, JPEG, PNG o WEBP.';
                    errorImagen.classList.remove('hidden');
                }
                inputImagen.value = '';
                return;
            }

            if (archivo.size > maxBytes) {
                inputImagen.classList.add('is-invalid');
                if (errorImagen) {
                    errorImagen.textContent = 'La imagen no puede superar los 5 MB.';
                    errorImagen.classList.remove('hidden');
                }
                inputImagen.value = '';
                return;
            }

            if (objectUrlActual) {
                URL.revokeObjectURL(objectUrlActual);
            }
            objectUrlActual = URL.createObjectURL(archivo);
            previewImg.src = objectUrlActual;
            previewImg.classList.remove('hidden');
            if (previewPlaceholder) {
                previewPlaceholder.classList.add('hidden');
            }
        });
    }

    // Vista previa circular instantánea de Avatar en "Mi Perfil" (máx. 2 MB)
    const inputAvatarPerfil = document.querySelector('[data-avatar-preview-input]');
    const previewAvatarPerfil = document.getElementById('avatar-perfil-preview');
    const placeholderAvatarPerfil = document.getElementById('avatar-perfil-placeholder');
    const btnLimpiarAvatarPerfil = document.getElementById('btn-limpiar-avatar-perfil');
    const errorAvatarPerfil = document.getElementById('error-avatar-perfil');
    const maxAvatarBytes = 2 * 1024 * 1024;

    if (inputAvatarPerfil && previewAvatarPerfil && inputAvatarPerfil.dataset.ntBound !== '1') {
        inputAvatarPerfil.dataset.ntBound = '1';
        const srcOriginal = previewAvatarPerfil.getAttribute('src') || '';

        const mostrarBtnLimpiar = (visible) => {
            if (!btnLimpiarAvatarPerfil) return;
            btnLimpiarAvatarPerfil.classList.toggle('hidden', !visible);
            btnLimpiarAvatarPerfil.style.display = visible ? 'inline-flex' : 'none';
        };

        const restaurarPreviewOriginal = () => {
            if (srcOriginal) {
                previewAvatarPerfil.src = srcOriginal;
                previewAvatarPerfil.classList.remove('hidden');
                previewAvatarPerfil.style.display = 'block';
                if (placeholderAvatarPerfil) {
                    placeholderAvatarPerfil.classList.add('hidden');
                    placeholderAvatarPerfil.style.display = 'none';
                }
            } else {
                previewAvatarPerfil.removeAttribute('src');
                previewAvatarPerfil.classList.add('hidden');
                previewAvatarPerfil.style.display = 'none';
                if (placeholderAvatarPerfil) {
                    placeholderAvatarPerfil.classList.remove('hidden');
                    placeholderAvatarPerfil.style.display = '';
                }
            }
            mostrarBtnLimpiar(false);
        };

        inputAvatarPerfil.addEventListener('change', () => {
            const archivo = inputAvatarPerfil.files && inputAvatarPerfil.files[0];
            if (errorAvatarPerfil) {
                errorAvatarPerfil.textContent = '';
                errorAvatarPerfil.classList.add('hidden');
            }
            inputAvatarPerfil.classList.remove('is-invalid');

            if (!archivo) {
                restaurarPreviewOriginal();
                return;
            }

            const ext = (archivo.name.split('.').pop() || '').toLowerCase();
            if (!extensionesValidas.includes(ext)) {
                inputAvatarPerfil.classList.add('is-invalid');
                if (errorAvatarPerfil) {
                    const msgFmt = window.ntT
                        ? window.ntT('avatar_err_formato', 'Formato no permitido. Usa JPG, JPEG, PNG o WEBP.')
                        : 'Formato no permitido. Usa JPG, JPEG, PNG o WEBP.';
                    errorAvatarPerfil.textContent = msgFmt;
                    errorAvatarPerfil.classList.remove('hidden');
                }
                inputAvatarPerfil.value = '';
                restaurarPreviewOriginal();
                return;
            }

            if (archivo.size > maxAvatarBytes) {
                inputAvatarPerfil.classList.add('is-invalid');
                if (errorAvatarPerfil) {
                    const msgPeso = window.ntT
                        ? window.ntT('avatar_err_peso', 'La imagen de perfil no puede superar los 2 MB.')
                        : 'La imagen de perfil no puede superar los 2 MB.';
                    errorAvatarPerfil.textContent = msgPeso;
                    errorAvatarPerfil.classList.remove('hidden');
                }
                inputAvatarPerfil.value = '';
                restaurarPreviewOriginal();
                return;
            }

            mostrarBtnLimpiar(true);
            const reader = new FileReader();
            reader.onload = (ev) => {
                const resultado = ev && ev.target ? ev.target.result : '';
                if (resultado) {
                    previewAvatarPerfil.src = resultado;
                    previewAvatarPerfil.classList.remove('hidden');
                    previewAvatarPerfil.style.display = 'block';
                    if (placeholderAvatarPerfil) {
                        placeholderAvatarPerfil.classList.add('hidden');
                        placeholderAvatarPerfil.style.display = 'none';
                    }
                }
            };
            reader.onerror = () => {
                if (window.URL && URL.createObjectURL) {
                    previewAvatarPerfil.src = URL.createObjectURL(archivo);
                    previewAvatarPerfil.classList.remove('hidden');
                    previewAvatarPerfil.style.display = 'block';
                    if (placeholderAvatarPerfil) {
                        placeholderAvatarPerfil.classList.add('hidden');
                        placeholderAvatarPerfil.style.display = 'none';
                    }
                }
            };
            reader.readAsDataURL(archivo);
        });

        if (btnLimpiarAvatarPerfil) {
            btnLimpiarAvatarPerfil.addEventListener('click', () => {
                inputAvatarPerfil.value = '';
                inputAvatarPerfil.classList.remove('is-invalid');
                if (errorAvatarPerfil) {
                    errorAvatarPerfil.textContent = '';
                    errorAvatarPerfil.classList.add('hidden');
                }
                restaurarPreviewOriginal();
            });
        }
    }

    // Buscador en vivo para tablas administrativas (Categorías, Productos, Servicios, Usuarios, Ventas)
    document.querySelectorAll('[data-tabla-buscador]').forEach((buscador) => {
        if (buscador.dataset.ntBound === '1') return;
        buscador.dataset.ntBound = '1';

        const selectorObjetivo = buscador.getAttribute('data-tabla-objetivo');
        const tbody = selectorObjetivo ? document.querySelector(selectorObjetivo) : null;
        if (!tbody) return;

        buscador.addEventListener('input', () => {
            const termino = buscador.value.trim().toLowerCase();
            tbody.querySelectorAll('tr[data-fila-buscable]').forEach((fila) => {
                const texto = fila.textContent.toLowerCase();
                fila.classList.toggle('hidden', termino !== '' && !texto.includes(termino));
            });
        });
    });

    // Configuración reutilizable de modales nativos de confirmación de eliminación POST
    document.querySelectorAll('[data-confirmar-eliminar]').forEach((btn) => {
        if (btn.dataset.ntBound === '1') return;
        btn.dataset.ntBound = '1';

        btn.addEventListener('click', () => {
            const rawTarget = btn.getAttribute('data-modal-open') || '';
            const modalId = rawTarget.replace(/^#/, '');
            const urlAccion = btn.getAttribute('data-url');
            const nombreItem = btn.getAttribute('data-nombre');
            const modalEl = modalId ? document.getElementById(modalId) : null;
            if (!modalEl) return;

            const form = modalEl.querySelector('form');
            const spanNombre = modalEl.querySelector('[data-modal-nombre]');
            if (form && urlAccion) form.setAttribute('action', urlAccion);
            if (spanNombre && nombreItem) spanNombre.textContent = nombreItem;
        });
    });
}

document.addEventListener('DOMContentLoaded', initCatalogoUI);
document.addEventListener('nt:page-loaded', initCatalogoUI);

// Módulo global único para Modal Enriquecido de Detalle + Zoom (Paso 8, PJAX-safe)
(function initModalDetalleCatalogoGlobal() {
    if (window.__ntDetalleCatalogoBound) return;
    window.__ntDetalleCatalogoBound = true;

    const tr = (clave, fallback) => (window.ntT ? window.ntT(clave, fallback) : fallback);
    let zoomFijo = false;
    let cantidadActual = 1;
    let stockMaximo = 1;

    function getElementosModal() {
        const modal = document.getElementById('modalDetalleCatalogo');
        if (!modal) return null;
        return {
            modal,
            stage: document.getElementById('detalle-zoom-stage'),
            img: document.getElementById('detalle-imagen'),
            fallback: document.getElementById('detalle-imagen-fallback'),
            btnZoom: document.getElementById('btn-detalle-zoom'),
            btnZoomLabel: document.getElementById('btn-detalle-zoom-label'),
            categoria: document.getElementById('detalle-categoria'),
            ref: document.getElementById('detalle-ref'),
            nombre: document.getElementById('detalle-nombre'),
            precio: document.getElementById('detalle-precio'),
            badgeEstado: document.getElementById('detalle-badge-estado'),
            descripcion: document.getElementById('detalle-descripcion'),
            specs: document.getElementById('detalle-specs'),
            cantidadBox: document.getElementById('detalle-cantidad-box'),
            btnMenos: document.getElementById('btn-detalle-menos'),
            btnMas: document.getElementById('btn-detalle-mas'),
            cantidadValor: document.getElementById('detalle-cantidad-valor'),
            btnAccion: document.getElementById('btn-detalle-accion'),
            btnAccionTexto: document.getElementById('btn-detalle-accion-texto'),
        };
    }

    function resetearZoom(els) {
        zoomFijo = false;
        if (!els) return;
        if (els.stage) els.stage.classList.remove('is-zoomed');
        if (els.img) {
            els.img.style.transformOrigin = 'center center';
            els.img.style.transform = '';
        }
        if (els.btnZoomLabel) els.btnZoomLabel.textContent = 'Zoom';
    }

    function actualizarCantidad(els, nuevaCantidad) {
        if (!els) return;
        cantidadActual = Math.max(1, Math.min(stockMaximo || 1, nuevaCantidad));
        if (els.cantidadValor) els.cantidadValor.textContent = String(cantidadActual);
        if (els.btnAccion) els.btnAccion.setAttribute('data-cantidad', String(cantidadActual));
    }

    function cerrarModalDetalle() {
        const els = getElementosModal();
        if (!els) return;
        resetearZoom(els);
        els.modal.classList.add('hidden');
        els.modal.classList.remove('flex');
        els.modal.style.display = 'none';
        document.body.classList.remove('overflow-hidden');
    }

    window.ntCerrarDetalleCatalogo = cerrarModalDetalle;

    function agregarSpecItem(ul, icono, texto) {
        const li = document.createElement('li');
        li.className = 'flex items-center gap-2';
        li.innerHTML = `<i data-lucide="${icono}" class="w-3.5 h-3.5 text-blue-600 dark:text-cyan-400 shrink-0"></i>`;
        const span = document.createElement('span');
        span.textContent = texto;
        li.appendChild(span);
        ul.appendChild(li);
    }

    function abrirModalDetalle(cardEl) {
        const els = getElementosModal();
        if (!els || !cardEl) return;

        const tipo = cardEl.getAttribute('data-tipo') || 'producto';
        const id = cardEl.getAttribute('data-id') || '';
        const nombre = cardEl.getAttribute('data-nombre') || '';
        const categoria = cardEl.getAttribute('data-categoria') || '';
        const precioRaw = cardEl.getAttribute('data-precio') || '0';
        const precioFmt = cardEl.getAttribute('data-precio-fmt') || '$0';
        const stock = Number(cardEl.getAttribute('data-stock') || 0);
        const duracion = cardEl.getAttribute('data-duracion') || '';
        const descripcion = cardEl.getAttribute('data-descripcion') || '';
        const imagen = cardEl.getAttribute('data-imagen') || '';

        resetearZoom(els);

        if (els.img && els.fallback) {
            if (imagen) {
                els.img.src = imagen;
                els.img.alt = nombre;
                els.img.classList.remove('hidden');
                els.img.style.display = 'block';
                els.fallback.classList.add('hidden');
                els.fallback.style.display = 'none';
                if (els.btnZoom) els.btnZoom.classList.remove('hidden');
            } else {
                els.img.removeAttribute('src');
                els.img.classList.add('hidden');
                els.img.style.display = 'none';
                els.fallback.classList.remove('hidden');
                els.fallback.style.display = 'flex';
                if (els.btnZoom) els.btnZoom.classList.add('hidden');
            }
        }

        if (els.categoria) els.categoria.textContent = categoria;
        if (els.ref) {
            const prefijo = tipo === 'producto' ? 'PROD' : 'SERV';
            els.ref.textContent = `${tr('modal_referencia', 'Referencia')}: #${prefijo}-${id}`;
        }
        if (els.nombre) els.nombre.textContent = nombre;
        if (els.precio) els.precio.textContent = precioFmt;
        if (els.descripcion) els.descripcion.textContent = descripcion;

        if (els.specs) {
            els.specs.innerHTML = '';
            if (tipo === 'producto') {
                agregarSpecItem(els.specs, 'package-check', `${tr('modal_disponibilidad', 'Disponibilidad')}: ${stock} ${tr('modal_unidades', 'unidades disponibles')}`);
                agregarSpecItem(els.specs, 'shield-check', tr('modal_garantia_prod', 'Garantía directa NovaTech y soporte local en Medellín'));
                agregarSpecItem(els.specs, 'truck', tr('modal_despacho', 'Entrega rápida en el Valle de Aburrá'));
            } else {
                agregarSpecItem(els.specs, 'clock', `${tr('modal_duracion', 'Duración estimada')}: ${duracion}`);
                agregarSpecItem(els.specs, 'wrench', `${tr('modal_modalidad', 'Modalidad')}: ${tr('modal_modalidad_val', 'Laboratorio técnico certificado / Presencial')}`);
                agregarSpecItem(els.specs, 'shield-check', tr('modal_garantia_serv', 'Protocolo ESD certificado y diagnóstico transparente'));
            }
        }

        if (els.badgeEstado) {
            if (tipo === 'producto') {
                if (stock > 0) {
                    els.badgeEstado.className = 'inline-flex items-center px-3 py-1 rounded-full text-xs font-semibold bg-emerald-50 dark:bg-emerald-950/60 text-emerald-700 dark:text-emerald-300 border border-emerald-200 dark:border-emerald-800';
                    els.badgeEstado.textContent = `${tr('prod_disponible', 'Disponible')}: ${stock}`;
                } else {
                    els.badgeEstado.className = 'inline-flex items-center px-3 py-1 rounded-full text-xs font-semibold bg-rose-50 dark:bg-rose-950/60 text-rose-700 dark:text-rose-300 border border-rose-200 dark:border-rose-800';
                    els.badgeEstado.textContent = tr('agotado', 'Agotado');
                }
            } else {
                els.badgeEstado.className = 'inline-flex items-center gap-1 px-3 py-1 rounded-full text-xs font-semibold bg-cyan-50 dark:bg-cyan-950/60 text-cyan-700 dark:text-cyan-300 border border-cyan-200 dark:border-cyan-800';
                els.badgeEstado.textContent = duracion || tr('cart_servicio', 'Servicio');
            }
        }

        if (els.btnAccion) {
            els.btnAccion.setAttribute('data-tipo', tipo);
            els.btnAccion.setAttribute('data-id', id);
            els.btnAccion.setAttribute('data-nombre', nombre);
            els.btnAccion.setAttribute('data-precio', precioRaw);
            els.btnAccion.setAttribute('data-precio-fmt', precioFmt);
            els.btnAccion.setAttribute('data-duracion', duracion);
            els.btnAccion.setAttribute('data-stock', tipo === 'producto' ? String(stock) : '1');
            els.btnAccion.setAttribute('data-imagen', imagen);
            els.btnAccion.disabled = tipo === 'producto' && stock <= 0;

            if (tipo === 'servicio') {
                els.btnAccion.classList.remove('btn-agregar-carrito');
                els.btnAccion.setAttribute('data-agendar-servicio', 'true');
            } else {
                els.btnAccion.classList.add('btn-agregar-carrito');
                els.btnAccion.removeAttribute('data-agendar-servicio');
            }
        }

        if (els.btnAccionTexto) {
            els.btnAccionTexto.textContent = tipo === 'producto'
                ? tr('agregar_carrito', 'Agregar al carrito')
                : tr('cita_btn_agendar_modal', 'Agendar y pagar servicio');
        }

        if (els.cantidadBox) {
            if (tipo === 'producto' && stock > 0) {
                stockMaximo = stock;
                actualizarCantidad(els, 1);
                els.cantidadBox.classList.remove('hidden');
                els.cantidadBox.style.display = 'flex';
            } else {
                stockMaximo = 1;
                actualizarCantidad(els, 1);
                els.cantidadBox.classList.add('hidden');
                els.cantidadBox.style.display = 'none';
            }
        }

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

    document.addEventListener('click', (event) => {
        const trigger = event.target.closest('[data-detalle-trigger]');
        if (trigger) {
            event.preventDefault();
            const card = trigger.closest('[data-detalle-card]');
            if (card) abrirModalDetalle(card);
            return;
        }

        const closeBtn = event.target.closest('[data-detalle-close]');
        if (closeBtn) {
            event.preventDefault();
            cerrarModalDetalle();
            return;
        }

        const modalEl = document.getElementById('modalDetalleCatalogo');
        if (modalEl && event.target === modalEl) {
            cerrarModalDetalle();
            return;
        }

        if (event.target.closest('#btn-detalle-menos')) {
            const els = getElementosModal();
            actualizarCantidad(els, cantidadActual - 1);
            return;
        }

        if (event.target.closest('#btn-detalle-mas')) {
            const els = getElementosModal();
            actualizarCantidad(els, cantidadActual + 1);
            return;
        }

        if (event.target.closest('#btn-detalle-zoom') || event.target.closest('#detalle-zoom-stage')) {
            const els = getElementosModal();
            if (!els || !els.img || els.img.classList.contains('hidden')) return;
            zoomFijo = !zoomFijo;
            if (els.stage) els.stage.classList.toggle('is-zoomed', zoomFijo);
            if (!zoomFijo && els.img) {
                els.img.style.transformOrigin = 'center center';
                els.img.style.transform = '';
            }
            if (els.btnZoomLabel) {
                els.btnZoomLabel.textContent = zoomFijo
                    ? tr('modal_zoom_reset', 'Restablecer zoom')
                    : 'Zoom';
            }
            return;
        }

        const card = event.target.closest('[data-detalle-card]');
        if (card) {
            if (event.target.closest('.btn-agregar-carrito') || event.target.closest('[data-agendar-servicio]') || event.target.closest('a')) {
                return;
            }
            abrirModalDetalle(card);
        }
    });

    document.addEventListener('mousemove', (event) => {
        const stage = event.target.closest('#detalle-zoom-stage');
        if (!stage) return;
        const img = document.getElementById('detalle-imagen');
        if (!img || img.classList.contains('hidden')) return;
        const rect = stage.getBoundingClientRect();
        if (!rect.width || !rect.height) return;
        const x = Math.max(0, Math.min(100, ((event.clientX - rect.left) / rect.width) * 100));
        const y = Math.max(0, Math.min(100, ((event.clientY - rect.top) / rect.height) * 100));
        img.style.transformOrigin = `${x.toFixed(1)}% ${y.toFixed(1)}%`;
        img.style.transform = zoomFijo ? 'scale(2.15)' : 'scale(1.65)';
    });

    document.addEventListener('mouseout', (event) => {
        const stage = event.target.closest('#detalle-zoom-stage');
        if (!stage) return;
        if (event.relatedTarget && stage.contains(event.relatedTarget)) return;
        if (zoomFijo) return;
        const img = document.getElementById('detalle-imagen');
        if (img) {
            img.style.transformOrigin = 'center center';
            img.style.transform = '';
        }
    });

    document.addEventListener('keydown', (event) => {
        if (event.key === 'Escape') {
            const modalEl = document.getElementById('modalDetalleCatalogo');
            if (modalEl && !modalEl.classList.contains('hidden')) {
                cerrarModalDetalle();
            }
        }
    });

    document.addEventListener('nt:page-loaded', () => {
        const modalEl = document.getElementById('modalDetalleCatalogo');
        if (modalEl && !modalEl.classList.contains('hidden')) {
            cerrarModalDetalle();
        }
    });
})();
