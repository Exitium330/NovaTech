window.ntRefreshIcons = () => {
    if (window.lucide && typeof window.lucide.createIcons === 'function') {
        window.lucide.createIcons();
    }
};

window.addEventListener('pageshow', (event) => {
    if (event.persisted && document.body && document.body.getAttribute('data-private-page') === 'true') {
        window.location.reload();
    }
});

document.addEventListener('DOMContentLoaded', () => {
    window.ntRefreshIcons();

    // Auto-cierre de toasts generados por Django
    document.querySelectorAll('.novatech-toast').forEach((toastEl) => {
        setTimeout(() => {
            toastEl.classList.add('opacity-0', 'transition-opacity', 'duration-300');
            setTimeout(() => toastEl.remove(), 300);
        }, 5500);
    });

    // Botones de cierre de alertas / toasts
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

    // Slider Hero nativo en Inicio
    document.querySelectorAll('[data-hero-slider]').forEach((slider) => {
        const track = slider.querySelector('[data-slider-track]');
        const slides = slider.querySelectorAll('[data-slider-item]');
        const dots = slider.querySelectorAll('[data-slider-dot]');
        const btnPrev = slider.querySelector('[data-slider-prev]');
        const btnNext = slider.querySelector('[data-slider-next]');
        if (!track || slides.length === 0) return;

        let indiceActual = 0;
        let intervalo = null;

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
            intervalo = setInterval(() => irASlide(indiceActual + 1), 6000);
        }

        function detenerAuto() {
            if (intervalo) {
                clearInterval(intervalo);
                intervalo = null;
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
});
