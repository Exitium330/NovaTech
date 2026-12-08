window.ntRefreshIcons = () => {
    if (window.lucide && typeof window.lucide.createIcons === 'function') {
        window.lucide.createIcons();
    }
};

window.ntCargarI18n = () => {
    const el = document.getElementById('nt-i18n-js');
    if (el) {
        try {
            window.NT_I18N = JSON.parse(el.textContent || '{}');
            return;
        } catch (_err) {
            window.NT_I18N = {};
            return;
        }
    }
    window.NT_I18N = window.NT_I18N || {};
};

window.ntT = (clave, fallback = '') => {
    const dict = window.NT_I18N || {};
    return Object.prototype.hasOwnProperty.call(dict, clave) && dict[clave] ? dict[clave] : fallback;
};

window.ntAplicarI18n = () => {
    document.querySelectorAll('[data-i18n]').forEach((el) => {
        const clave = el.getAttribute('data-i18n');
        const txt = window.ntT(clave, '');
        if (txt) el.textContent = txt;
    });
    document.querySelectorAll('[data-i18n-placeholder]').forEach((el) => {
        const clave = el.getAttribute('data-i18n-placeholder');
        const txt = window.ntT(clave, '');
        if (txt) el.setAttribute('placeholder', txt);
    });
    document.querySelectorAll('[data-i18n-title]').forEach((el) => {
        const clave = el.getAttribute('data-i18n-title');
        const txt = window.ntT(clave, '');
        if (txt) el.setAttribute('title', txt);
    });
    document.querySelectorAll('[data-i18n-aria-label]').forEach((el) => {
        const clave = el.getAttribute('data-i18n-aria-label');
        const txt = window.ntT(clave, '');
        if (txt) el.setAttribute('aria-label', txt);
    });
};

window.ntEmitPageLoaded = () => {
    window.ntCargarI18n();
    window.ntAplicarI18n();
    window.ntRefreshIcons();
    document.dispatchEvent(new CustomEvent('nt:page-loaded'));
};

window.addEventListener('pageshow', (event) => {
    if (event.persisted && document.body && document.body.getAttribute('data-private-page') === 'true') {
        window.location.reload();
    }
});

document.addEventListener('DOMContentLoaded', () => {
    document.documentElement.classList.remove('nt-preload');
    let sliderIntervaloActivo = null;
    let navegacionAbortController = null;

    function esModoOscuro() {
        return document.documentElement.classList.contains('dark');
    }

    function actualizarBotonesTema() {
        const oscuro = esModoOscuro();
        const etiqueta = oscuro
            ? window.ntT('theme_toggle_light', 'Cambiar a modo claro')
            : window.ntT('theme_toggle_dark', 'Cambiar a modo oscuro');
        document.querySelectorAll('[data-theme-toggle]').forEach((btn) => {
            btn.setAttribute('aria-pressed', oscuro ? 'true' : 'false');
            btn.setAttribute('aria-label', etiqueta);
            btn.setAttribute('title', etiqueta);
        });
    }

    function alternarTema() {
        const seraOscuro = !esModoOscuro();
        document.documentElement.classList.toggle('dark', seraOscuro);
        try {
            localStorage.setItem('novatech_theme', seraOscuro ? 'dark' : 'light');
        } catch (_err) {
            // Ignorar si almacenamiento está restringido
        }
        actualizarBotonesTema();
        window.ntRefreshIcons();
        document.dispatchEvent(new CustomEvent('nt:theme-changed', { detail: { dark: seraOscuro } }));
    }

    function inicializarToasts() {
        document.querySelectorAll('.novatech-toast').forEach((toastEl) => {
            if (toastEl.dataset.ntToastInit === '1') return;
            toastEl.dataset.ntToastInit = '1';
            setTimeout(() => {
                toastEl.classList.add('opacity-0', 'transition-opacity', 'duration-300');
                setTimeout(() => toastEl.remove(), 300);
            }, 5500);
        });
    }

    function inicializarHeroSlider() {
        if (sliderIntervaloActivo) {
            clearInterval(sliderIntervaloActivo);
            sliderIntervaloActivo = null;
        }

        document.querySelectorAll('[data-hero-slider]').forEach((slider) => {
            if (slider.dataset.ntSliderInit === '1') return;
            slider.dataset.ntSliderInit = '1';

            const track = slider.querySelector('[data-slider-track]');
            const slides = slider.querySelectorAll('[data-slider-item]');
            const dots = slider.querySelectorAll('[data-slider-dot]');
            const btnPrev = slider.querySelector('[data-slider-prev]');
            const btnNext = slider.querySelector('[data-slider-next]');
            const progressEl = slider.querySelector('[data-slider-progress]');
            if (!track || slides.length === 0) return;

            const intervaloMs = Math.max(1000, parseInt(slider.getAttribute('data-interval') || '10000', 10) || 10000);
            let indiceActual = 0;

            function reiniciarProgreso() {
                if (!progressEl) return;
                progressEl.style.transition = 'none';
                progressEl.style.width = '0%';
                void progressEl.offsetWidth;
                progressEl.style.transition = `width ${intervaloMs}ms linear`;
                progressEl.style.width = '100%';
            }

            function irASlide(idx) {
                indiceActual = (idx + slides.length) % slides.length;
                track.style.transform = `translateX(-${indiceActual * 100}%)`;
                dots.forEach((dot, i) => {
                    const activo = i === indiceActual;
                    dot.classList.toggle('bg-cyan-400', activo);
                    dot.classList.toggle('w-8', activo);
                    dot.classList.toggle('bg-white/30', !activo);
                    dot.classList.toggle('w-2.5', !activo);
                });
            }

            function iniciarAuto() {
                detenerAuto();
                reiniciarProgreso();
                sliderIntervaloActivo = setInterval(() => {
                    irASlide(indiceActual + 1);
                    reiniciarProgreso();
                }, intervaloMs);
            }

            function detenerAuto() {
                if (sliderIntervaloActivo) {
                    clearInterval(sliderIntervaloActivo);
                    sliderIntervaloActivo = null;
                }
                if (progressEl) {
                    progressEl.style.transition = 'none';
                }
            }

            if (btnPrev) btnPrev.addEventListener('click', () => { irASlide(indiceActual - 1); iniciarAuto(); });
            if (btnNext) btnNext.addEventListener('click', () => { irASlide(indiceActual + 1); iniciarAuto(); });
            dots.forEach((dot, i) => {
                dot.addEventListener('click', () => { irASlide(i); iniciarAuto(); });
            });

            slider.addEventListener('mouseenter', detenerAuto);
            slider.addEventListener('mouseleave', iniciarAuto);

            irASlide(0);
            iniciarAuto();
        });
    }

    function inicializarFormContacto() {
        const form = document.getElementById('form-contacto');
        if (!form || form.dataset.ntBound === '1') return;
        form.dataset.ntBound = '1';

        const campos = [
            { el: document.getElementById('contacto_nombre'), fb: document.getElementById('feedback-contacto-nombre'), min: 2, max: 80 },
            { el: document.getElementById('contacto_correo'), fb: document.getElementById('feedback-contacto-correo'), min: 6, max: 80, email: true },
            { el: document.getElementById('contacto_asunto'), fb: document.getElementById('feedback-contacto-asunto'), min: 3, max: 120 },
            { el: document.getElementById('contacto_mensaje'), fb: document.getElementById('feedback-contacto-mensaje'), min: 10, max: 1000 },
        ].filter((c) => c.el);

        const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/;

        function validar(cfg) {
            const val = cfg.el.value.trim();
            let ok = val.length >= cfg.min && val.length <= cfg.max;
            if (ok && cfg.email) ok = emailRegex.test(val);
            cfg.el.classList.remove('is-valid', 'is-invalid');
            cfg.el.classList.add(ok ? 'is-valid' : 'is-invalid');
            if (cfg.fb) cfg.fb.classList.toggle('hidden', ok);
            return ok;
        }

        campos.forEach((cfg) => {
            cfg.el.addEventListener('input', () => validar(cfg));
            cfg.el.addEventListener('blur', () => validar(cfg));
        });

        form.addEventListener('submit', (e) => {
            let todoValido = true;
            campos.forEach((cfg) => {
                if (!validar(cfg)) todoValido = false;
            });
            if (!todoValido) e.preventDefault();
        });
    }

    function inicializarChartsDashboard() {
        if (typeof window.Chart === 'undefined') return;
        const dark = esModoOscuro();
        const textoLeyenda = dark ? '#CBD5E1' : '#334155';
        const textoEjes = dark ? '#94A3B8' : '#475569';
        const colorGrilla = dark ? '#1E293B' : '#F1F5F9';
        const bordeDona = dark ? '#0F172A' : '#FFFFFF';

        const estadosRaw = document.getElementById('datos-chart-estados');
        const ctxEstados = document.getElementById('chartEstados');
        if (estadosRaw && ctxEstados) {
            const previo = window.Chart.getChart(ctxEstados);
            if (previo) previo.destroy();
            const datosEstados = JSON.parse(estadosRaw.textContent);
            new window.Chart(ctxEstados, {
                type: 'doughnut',
                data: {
                    labels: datosEstados.labels,
                    datasets: [{
                        data: datosEstados.values,
                        backgroundColor: ['#F59E0B', '#06B6D4', '#10B981', '#EF4444'],
                        borderWidth: 2,
                        borderColor: bordeDona,
                    }],
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    cutout: '65%',
                    plugins: {
                        legend: {
                            position: 'bottom',
                            labels: { usePointStyle: true, padding: 16, color: textoLeyenda },
                        },
                    },
                },
            });
        }

        const topRaw = document.getElementById('datos-chart-top');
        const ctxTop = document.getElementById('chartTopItems');
        if (topRaw && ctxTop) {
            const previo = window.Chart.getChart(ctxTop);
            if (previo) previo.destroy();
            const datosTop = JSON.parse(topRaw.textContent);
            new window.Chart(ctxTop, {
                type: 'bar',
                data: {
                    labels: datosTop.labels,
                    datasets: [{
                        label: window.ntT('chart_unidades_vendidas', 'Unidades vendidas'),
                        data: datosTop.values,
                        backgroundColor: '#2563EB',
                        borderRadius: 8,
                    }],
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    scales: {
                        x: {
                            grid: { display: false },
                            ticks: { color: textoEjes },
                        },
                        y: {
                            beginAtZero: true,
                            ticks: { precision: 0, color: textoEjes },
                            grid: { color: colorGrilla },
                        },
                    },
                    plugins: {
                        legend: { display: false },
                    },
                },
            });
        }
    }

    // Delegación global: Dark Mode y Selector ES / EN compatible con PJAX
    document.addEventListener('click', async (event) => {
        const themeBtn = event.target.closest('[data-theme-toggle]');
        if (themeBtn) {
            event.preventDefault();
            alternarTema();
            return;
        }

        const langBtn = event.target.closest('[data-lang-switch]');
        if (!langBtn) return;
        const nuevoIdioma = (langBtn.getAttribute('data-lang-switch') || '').toLowerCase();
        if (!nuevoIdioma) return;
        event.preventDefault();
        if ((document.documentElement.lang || 'es').toLowerCase() === nuevoIdioma) {
            return;
        }
        try {
            const resp = await fetch(`/cambiar-idioma/?idioma=${encodeURIComponent(nuevoIdioma)}`, {
                method: 'GET',
                credentials: 'same-origin',
                headers: { 'Accept': 'application/json' },
            });
            if (resp.ok) {
                window.location.reload();
                return;
            }
        } catch (_err) {
            // Respaldo con navegación tradicional si falla fetch
        }
        if (langBtn.href) {
            window.location.href = langBtn.href;
        }
    });

    document.addEventListener('nt:theme-changed', () => {
        inicializarChartsDashboard();
    });

    // Delegación global de alertas y toasts
    document.addEventListener('click', (event) => {
        const btn = event.target.closest('[data-dismiss-parent]');
        if (!btn) return;
        const target = btn.closest('.novatech-alert, .novatech-toast');
        if (target) target.remove();
    });

    // Menú móvil del sitio público
    const btnMobileMenu = document.getElementById('btn-mobile-menu');
    const mobileMenu = document.getElementById('mobile-menu');
    if (btnMobileMenu && mobileMenu) {
        btnMobileMenu.addEventListener('click', () => {
            mobileMenu.classList.toggle('hidden');
        });
    }

    // Menús desplegables de la barra superior (PJAX-safe)
    function cerrarDropdowns(excluirEl = null) {
        document.querySelectorAll('[data-nt-dropdown]').forEach((drop) => {
            if (excluirEl && drop === excluirEl) return;
            const menu = drop.querySelector('[data-nt-dropdown-menu]');
            const btn = drop.querySelector('[data-nt-dropdown-toggle]');
            const chevron = drop.querySelector('[data-nt-dropdown-chevron]');
            if (menu) menu.classList.add('hidden');
            if (btn) btn.setAttribute('aria-expanded', 'false');
            if (chevron) chevron.classList.remove('rotate-180');
        });
    }

    document.addEventListener('click', (event) => {
        const toggleBtn = event.target.closest('[data-nt-dropdown-toggle]');
        if (toggleBtn) {
            event.preventDefault();
            const drop = toggleBtn.closest('[data-nt-dropdown]');
            const menu = drop ? drop.querySelector('[data-nt-dropdown-menu]') : null;
            const chevron = drop ? drop.querySelector('[data-nt-dropdown-chevron]') : null;
            if (!drop || !menu) return;
            const seraAbierto = menu.classList.contains('hidden');
            cerrarDropdowns(drop);
            menu.classList.toggle('hidden', !seraAbierto);
            toggleBtn.setAttribute('aria-expanded', seraAbierto ? 'true' : 'false');
            if (chevron) chevron.classList.toggle('rotate-180', seraAbierto);
            return;
        }

        const dentroMenu = event.target.closest('[data-nt-dropdown-menu]');
        if (dentroMenu) {
            if (event.target.closest('a[href]')) {
                cerrarDropdowns();
            }
            return;
        }

        if (!event.target.closest('[data-nt-dropdown]')) {
            cerrarDropdowns();
        }
    });

    document.addEventListener('keydown', (event) => {
        if (event.key === 'Escape') {
            cerrarDropdowns();
        }
    });

    // Drawer móvil del sidebar en dashboards
    const btnToggleSidebar = document.getElementById('btn-toggle-sidebar');
    const sidebar = document.getElementById('dashboardSidebar');
    const sidebarBackdrop = document.getElementById('sidebar-backdrop');

    function abrirSidebarMovil() {
        if (!sidebar) return;
        sidebar.classList.remove('-translate-x-full');
        if (sidebarBackdrop) sidebarBackdrop.classList.remove('hidden');
    }

    function cerrarSidebarMovil() {
        if (!sidebar) return;
        sidebar.classList.add('-translate-x-full');
        if (sidebarBackdrop) sidebarBackdrop.classList.add('hidden');
    }

    if (btnToggleSidebar && sidebar) {
        btnToggleSidebar.addEventListener('click', () => {
            if (sidebar.classList.contains('-translate-x-full')) {
                abrirSidebarMovil();
            } else {
                cerrarSidebarMovil();
            }
        });
    }
    if (sidebarBackdrop) {
        sidebarBackdrop.addEventListener('click', cerrarSidebarMovil);
    }

    // Sistema nativo de Modales (Tailwind + Vanilla JS)
    function abrirModal(modalId) {
        const modal = document.getElementById(modalId);
        if (!modal) return;
        modal.classList.remove('hidden');
        modal.classList.add('flex');
        document.body.classList.add('overflow-hidden');
        window.ntRefreshIcons();
    }

    function cerrarModal(modal) {
        if (!modal) return;
        modal.classList.add('hidden');
        modal.classList.remove('flex');
        if (!document.querySelector('.nt-modal:not(.hidden)')) {
            document.body.classList.remove('overflow-hidden');
        }
    }

    document.addEventListener('click', (event) => {
        const openTrigger = event.target.closest('[data-modal-open]');
        if (openTrigger) {
            const modalId = openTrigger.getAttribute('data-modal-open');
            if (modalId) abrirModal(modalId);
            return;
        }

        const closeTrigger = event.target.closest('[data-modal-close]');
        if (closeTrigger) {
            const modal = closeTrigger.closest('.nt-modal');
            cerrarModal(modal);
            return;
        }

        if (event.target.classList && event.target.classList.contains('nt-modal')) {
            cerrarModal(event.target);
        }
    });

    document.addEventListener('keydown', (event) => {
        if (event.key === 'Escape') {
            document.querySelectorAll('.nt-modal:not(.hidden)').forEach((modal) => {
                cerrarModal(modal);
            });
        }
    });

    // Barra superior de progreso y Navegación Fluida (PJAX)
    const navBar = document.getElementById('nt-nav-bar');

    function mostrarNavBar() {
        if (!navBar) return;
        navBar.classList.remove('opacity-0');
        navBar.style.width = '45%';
        setTimeout(() => {
            if (!navBar.classList.contains('opacity-0')) navBar.style.width = '80%';
        }, 120);
    }

    function ocultarNavBar() {
        if (!navBar) return;
        navBar.style.width = '100%';
        setTimeout(() => {
            navBar.classList.add('opacity-0');
            setTimeout(() => { navBar.style.width = '0%'; }, 180);
        }, 100);
    }

    async function navegarSuave(url, pushState = true) {
        const layoutActual = document.body ? document.body.getAttribute('data-layout') : '';
        const contenedorActual = document.getElementById('nt-main-content');
        if (!layoutActual || !contenedorActual) {
            window.location.href = url;
            return;
        }

        if (navegacionAbortController) {
            navegacionAbortController.abort();
        }
        navegacionAbortController = new AbortController();

        mostrarNavBar();

        try {
            const resp = await fetch(url, {
                method: 'GET',
                credentials: 'same-origin',
                signal: navegacionAbortController.signal,
                headers: {
                    'X-Requested-With': 'NovaTechSoftNav',
                },
            });

            const contentType = resp.headers.get('content-type') || '';
            if (!resp.ok || !contentType.includes('text/html')) {
                window.location.href = resp.url || url;
                return;
            }

            const html = await resp.text();
            const doc = new DOMParser().parseFromString(html, 'text/html');
            const nuevoLayout = doc.body ? doc.body.getAttribute('data-layout') : '';
            const nuevoContenido = doc.getElementById('nt-main-content');

            // Si cambió de layout (ej. redirección a login tras cerrar sesión), hacer carga completa segura
            if (!nuevoContenido || nuevoLayout !== layoutActual) {
                window.location.href = resp.url || url;
                return;
            }

            // Reemplazar contenido principal con transición suave
            contenedorActual.innerHTML = nuevoContenido.innerHTML;
            contenedorActual.classList.remove('nt-fade-in');
            void contenedorActual.offsetWidth;
            contenedorActual.classList.add('nt-fade-in');
            contenedorActual.addEventListener('animationend', () => {
                contenedorActual.classList.remove('nt-fade-in');
            }, { once: true });
            setTimeout(() => contenedorActual.classList.remove('nt-fade-in'), 220);

            // Sincronizar navegación activa y título
            const navActual = document.getElementById('nt-primary-nav');
            const navNuevo = doc.getElementById('nt-primary-nav');
            if (navActual && navNuevo) {
                navActual.innerHTML = navNuevo.innerHTML;
            }

            const headerActual = document.getElementById('nt-header-title');
            const headerNuevo = doc.getElementById('nt-header-title');
            if (headerActual && headerNuevo) {
                headerActual.textContent = headerNuevo.textContent;
            }

            if (doc.title) {
                document.title = doc.title;
            }

            // Cerrar menús móviles y modales abiertos si los hubiera
            if (mobileMenu) mobileMenu.classList.add('hidden');
            cerrarSidebarMovil();
            document.body.classList.remove('overflow-hidden');

            if (pushState) {
                const urlFinal = resp.url || url;
                if (urlFinal !== window.location.href) {
                    window.history.pushState({ ntUrl: urlFinal }, '', urlFinal);
                }
            }

            window.scrollTo({ top: 0, behavior: 'auto' });
            window.ntEmitPageLoaded();
        } catch (err) {
            if (err && err.name === 'AbortError') return;
            window.location.href = url;
        } finally {
            ocultarNavBar();
        }
    }

    document.addEventListener('click', (event) => {
        if (event.defaultPrevented || event.button !== 0) return;
        if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;

        const link = event.target.closest('a[href]');
        if (!link) return;
        if (link.hasAttribute('data-no-pjax') || link.hasAttribute('download')) return;
        if (link.target && link.target !== '_self') return;

        const href = link.getAttribute('href') || '';
        if (
            !href ||
            href.startsWith('#') ||
            href.startsWith('mailto:') ||
            href.startsWith('tel:') ||
            href.startsWith('javascript:')
        ) {
            return;
        }

        let destino;
        try {
            destino = new URL(link.href, window.location.origin);
        } catch (_e) {
            return;
        }
        if (destino.origin !== window.location.origin) return;
        if (destino.pathname.startsWith('/media/') || destino.pathname.startsWith('/static/') || destino.pathname.startsWith('/cambiar-idioma')) return;
        if (
            destino.pathname.startsWith('/usuarios/login') ||
            destino.pathname.startsWith('/usuarios/registro') ||
            destino.pathname.startsWith('/usuarios/logout')
        ) {
            return;
        }

        event.preventDefault();
        navegarSuave(destino.href, true);
    });

    window.addEventListener('popstate', () => {
        navegarSuave(window.location.href, false);
    });

    document.addEventListener('nt:page-loaded', () => {
        cerrarDropdowns();
        actualizarBotonesTema();
        inicializarToasts();
        inicializarHeroSlider();
        inicializarFormContacto();
        inicializarChartsDashboard();
    });

    window.ntEmitPageLoaded();
});
