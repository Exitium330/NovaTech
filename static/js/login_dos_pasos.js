document.addEventListener('DOMContentLoaded', () => {
    const form = document.getElementById('form-login-dos-pasos');
    if (!form) return;

    const loginCard = document.getElementById('login-card');
    const sliderTrack = document.getElementById('login-slider-track');
    const inputIdentificador = document.getElementById('identificador');
    const inputPassword = document.getElementById('password');
    const inputNextUrl = document.getElementById('next-url');
    const btnSiguiente = document.getElementById('btn-siguiente');
    const btnCambiarCuenta = document.getElementById('btn-cambiar-cuenta');
    const btnIngresar = document.getElementById('btn-ingresar');
    const btnTogglePwd = document.getElementById('btn-toggle-login-pwd');

    const errorIdentificador = document.getElementById('error-identificador');
    const errorPassword = document.getElementById('error-password');
    const errorGeneral = document.getElementById('error-login-general');
    const chipNombre = document.getElementById('chip-nombre');
    const chipIdentificador = document.getElementById('chip-identificador');

    const csrfTokenInput = form.querySelector('input[name="csrfmiddlewaretoken"]');
    const csrfToken = csrfTokenInput ? csrfTokenInput.value : '';

    let enPasoDos = false;
    let consultandoUsuario = false;
    let enviandoLogin = false;

    function aplicarShake() {
        if (!loginCard) return;
        loginCard.classList.remove('anim-shake');
        void loginCard.offsetWidth;
        loginCard.classList.add('anim-shake');
    }

    function mostrarErrorIdentificador(mensaje) {
        inputIdentificador.classList.add('is-invalid');
        errorIdentificador.textContent = mensaje;
        errorIdentificador.classList.remove('hidden');
        aplicarShake();
    }

    function limpiarErrorIdentificador() {
        inputIdentificador.classList.remove('is-invalid');
        errorIdentificador.textContent = '';
        errorIdentificador.classList.add('hidden');
    }

    function mostrarErrorPassword(mensaje) {
        inputPassword.classList.add('is-invalid');
        errorPassword.textContent = mensaje;
        errorPassword.classList.remove('hidden');
    }

    function limpiarErrorPassword() {
        inputPassword.classList.remove('is-invalid');
        errorPassword.textContent = '';
        errorPassword.classList.add('hidden');
    }

    function mostrarErrorGeneral(mensaje) {
        errorGeneral.textContent = mensaje;
        errorGeneral.classList.remove('hidden');
        aplicarShake();
    }

    function limpiarErrorGeneral() {
        errorGeneral.textContent = '';
        errorGeneral.classList.add('hidden');
    }

    async function manejarPasoUno() {
        if (consultandoUsuario) return;

        const valor = inputIdentificador.value.trim();
        if (valor.length === 0) {
            mostrarErrorIdentificador('Ingresa tu correo electrónico o nombre de usuario.');
            return;
        }
        if (valor.length > 40) {
            mostrarErrorIdentificador('El correo o usuario no puede superar 40 caracteres.');
            return;
        }

        limpiarErrorIdentificador();
        consultandoUsuario = true;

        try {
            const resp = await fetch('/usuarios/api/verificar-usuario/', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'X-CSRFToken': csrfToken,
                },
                body: JSON.stringify({ identificador: valor }),
            });
            const data = await resp.json();

            if (!resp.ok || !data.existe) {
                mostrarErrorIdentificador(
                    data.mensaje || 'No encontramos una cuenta asociada a esos datos.'
                );
                return;
            }

            chipNombre.textContent = data.nombre_mostrar || '';
            chipIdentificador.textContent = data.identificador ? `(${data.identificador})` : '';
            limpiarErrorPassword();
            limpiarErrorGeneral();
            enPasoDos = true;
            sliderTrack.classList.add('paso-2');
            setTimeout(() => {
                inputPassword.focus();
            }, 350);
        } catch (_err) {
            mostrarErrorIdentificador('No fue posible verificar tu cuenta. Intenta nuevamente.');
        } finally {
            consultandoUsuario = false;
        }
    }

    function volverAPasoUno() {
        enPasoDos = false;
        sliderTrack.classList.remove('paso-2');
        inputPassword.value = '';
        limpiarErrorPassword();
        limpiarErrorGeneral();
        setTimeout(() => {
            inputIdentificador.focus();
        }, 300);
    }

    function validarPasswordEnVivo() {
        const pwd = inputPassword.value;
        if (pwd.trim().length === 0) {
            mostrarErrorPassword('Ingresa tu contraseña para continuar.');
            return false;
        }
        if (pwd.length > 64) {
            mostrarErrorPassword('La contraseña no puede superar los 64 caracteres.');
            return false;
        }
        limpiarErrorPassword();
        return true;
    }

    async function manejarLoginFinal() {
        if (enviandoLogin) return;

        limpiarErrorGeneral();
        if (!validarPasswordEnVivo()) {
            aplicarShake();
            return;
        }

        enviandoLogin = true;
        try {
            const resp = await fetch('/usuarios/login/', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'Accept': 'application/json',
                    'X-CSRFToken': csrfToken,
                },
                body: JSON.stringify({
                    identificador: inputIdentificador.value.trim(),
                    password: inputPassword.value,
                    next: inputNextUrl ? inputNextUrl.value : '',
                }),
            });
            const data = await resp.json();

            if (!resp.ok || !data.ok) {
                mostrarErrorGeneral(
                    data.mensaje || 'No se pudo iniciar sesión. Verifica tus datos e intenta nuevamente.'
                );
                return;
            }

            window.location.href = data.redirect_url;
        } catch (_err) {
            mostrarErrorGeneral('Ocurrió un error de conexión. Intenta nuevamente.');
        } finally {
            enviandoLogin = false;
        }
    }

    // Regla crítica: los botones Siguiente e Ingresar permanecen activos todo el tiempo
    btnSiguiente.disabled = false;
    btnIngresar.disabled = false;

    btnSiguiente.addEventListener('click', manejarPasoUno);
    btnCambiarCuenta.addEventListener('click', volverAPasoUno);

    inputIdentificador.addEventListener('input', () => {
        if (inputIdentificador.classList.contains('is-invalid') && inputIdentificador.value.trim().length > 0) {
            limpiarErrorIdentificador();
        }
    });

    inputIdentificador.addEventListener('keydown', (e) => {
        if (e.key === 'Enter') {
            e.preventDefault();
            manejarPasoUno();
        }
    });

    inputPassword.addEventListener('input', () => {
        limpiarErrorGeneral();
        validarPasswordEnVivo();
    });

    inputPassword.addEventListener('blur', validarPasswordEnVivo);

    if (btnTogglePwd) {
        btnTogglePwd.addEventListener('click', () => {
            const mostrar = inputPassword.type === 'password';
            inputPassword.type = mostrar ? 'text' : 'password';
            const eye = btnTogglePwd.querySelector('.icon-eye');
            const eyeOff = btnTogglePwd.querySelector('.icon-eye-off');
            if (eye) eye.classList.toggle('hidden', mostrar);
            if (eyeOff) eyeOff.classList.toggle('hidden', !mostrar);
        });
    }

    form.addEventListener('submit', (e) => {
        e.preventDefault();
        if (!enPasoDos) {
            manejarPasoUno();
            return;
        }
        manejarLoginFinal();
    });
});
