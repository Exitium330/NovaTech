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
