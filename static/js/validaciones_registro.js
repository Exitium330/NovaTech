function initValidacionesRegistro() {
    const form = document.getElementById('form-registro');
    if (!form || form.dataset.ntRegBound === '1') return;
    form.dataset.ntRegBound = '1';

    const btnCrear = document.getElementById('btn-crear-cuenta');
    const campos = {
        first_name: document.getElementById('first_name'),
        last_name: document.getElementById('last_name'),
        username: document.getElementById('username'),
        email: document.getElementById('email'),
        documento: document.getElementById('documento'),
        telefono: document.getElementById('telefono'),
        direccion: document.getElementById('direccion'),
        password: document.getElementById('password'),
        confirm_password: document.getElementById('confirm_password'),
        acepto_datos: document.getElementById('acepto_datos'),
    };

    const reglasPwd = {
        length: document.getElementById('pwd-rule-length'),
        lower: document.getElementById('pwd-rule-lower'),
        upper: document.getElementById('pwd-rule-upper'),
        number: document.getElementById('pwd-rule-number'),
        special: document.getElementById('pwd-rule-special'),
    };

    const regexLetras = /^[A-Za-zÁÉÍÓÚáéíóúÑñÜü\s]+$/;
    const regexUsername = /^[A-Za-z0-9_]+$/;
    const regexEmail = /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/;
    const regexDocumento = /^[A-Za-z0-9]+$/;
    const regexTelefono = /^[0-9]+$/;
    const regexEspecial = /[@#$%&*!]/;

    const estadoValidez = {
        first_name: false,
        last_name: false,
        username: false,
        email: false,
        documento: false,
        telefono: false,
        direccion: false,
        password: false,
        confirm_password: false,
        acepto_datos: false,
    };

    let emailDuplicado = false;
    let emailVerificado = '';
    let emailPendiente = false;
    let emailTimer = null;
    let emailSeq = 0;

    let usernameDuplicado = false;
    let usernameVerificado = '';
    let usernamePendiente = false;
    let usernameTimer = null;
    let usernameSeq = 0;

    let avatarValido = true;
    const inputAvatar = document.getElementById('avatar');
    const avatarPreview = document.getElementById('avatar-registro-preview');
    const avatarPlaceholder = document.getElementById('avatar-registro-placeholder');
    const btnLimpiarAvatar = document.getElementById('btn-limpiar-avatar-registro');
    const avatarNombre = document.getElementById('avatar-registro-nombre');
    const feedbackAvatar = document.getElementById('feedback-avatar');
    const extAvatarValidas = ['jpg', 'jpeg', 'png', 'webp'];
    const maxAvatarBytes = 2 * 1024 * 1024;

    function mostrarEstadoCampo(nombre, esValido, mensajeError = '') {
        const input = campos[nombre];
        const feedback = document.getElementById(`feedback-${nombre}`);
        const validFeedback = document.getElementById(`valid-${nombre}`);
        if (!input) return;

        input.classList.remove('is-valid', 'is-invalid');
        if (esValido) {
            input.classList.add('is-valid');
            if (feedback) {
                feedback.textContent = '';
                feedback.classList.add('hidden');
            }
            if (validFeedback) validFeedback.classList.remove('hidden');
        } else {
            input.classList.add('is-invalid');
            if (feedback) {
                feedback.textContent = mensajeError;
                feedback.classList.toggle('hidden', !mensajeError);
            }
            if (validFeedback) validFeedback.classList.add('hidden');
        }
    }

    function actualizarBotonSubmit() {
        const todosValidos = Object.values(estadoValidez).every(Boolean);
        btnCrear.disabled = !(
            todosValidos &&
            avatarValido &&
            !emailDuplicado &&
            !emailPendiente &&
            !usernameDuplicado &&
            !usernamePendiente
        );
    }

    function mostrarBotonLimpiarAvatar(visible) {
        if (!btnLimpiarAvatar) return;
        btnLimpiarAvatar.classList.toggle('hidden', !visible);
        btnLimpiarAvatar.style.display = visible ? 'inline-flex' : 'none';
    }

    function resetearPreviewAvatar() {
        if (avatarPreview) {
            avatarPreview.removeAttribute('src');
            avatarPreview.classList.add('hidden');
            avatarPreview.style.display = 'none';
        }
        if (avatarPlaceholder) {
            avatarPlaceholder.classList.remove('hidden');
            avatarPlaceholder.style.display = 'inline-flex';
        }
        if (avatarNombre) {
            avatarNombre.textContent = '';
            avatarNombre.classList.add('hidden');
            avatarNombre.style.display = 'none';
        }
        mostrarBotonLimpiarAvatar(false);
    }

    function mostrarPreviewAvatar(dataUrl, nombreArchivo) {
        if (avatarPreview && dataUrl) {
            avatarPreview.src = dataUrl;
            avatarPreview.classList.remove('hidden');
            avatarPreview.style.display = 'block';
        }
        if (avatarPlaceholder) {
            avatarPlaceholder.classList.add('hidden');
            avatarPlaceholder.style.display = 'none';
        }
        if (avatarNombre && nombreArchivo) {
            avatarNombre.textContent = nombreArchivo;
            avatarNombre.classList.remove('hidden');
            avatarNombre.style.display = 'block';
        }
        mostrarBotonLimpiarAvatar(true);
    }

    if (inputAvatar) {
        inputAvatar.addEventListener('change', () => {
            const archivo = inputAvatar.files && inputAvatar.files[0];
            if (feedbackAvatar) {
                feedbackAvatar.textContent = '';
                feedbackAvatar.classList.add('hidden');
            }
            inputAvatar.classList.remove('is-invalid');

            if (!archivo) {
                resetearPreviewAvatar();
                avatarValido = true;
                actualizarBotonSubmit();
                return;
            }

            const ext = (archivo.name.split('.').pop() || '').toLowerCase();
            if (!extAvatarValidas.includes(ext)) {
                resetearPreviewAvatar();
                mostrarBotonLimpiarAvatar(true);
                avatarValido = false;
                inputAvatar.classList.add('is-invalid');
                if (feedbackAvatar) {
                    const msgFmt = window.ntT
                        ? window.ntT('avatar_err_formato', 'Formato no permitido. Usa JPG, JPEG, PNG o WEBP.')
                        : 'Formato no permitido. Usa JPG, JPEG, PNG o WEBP.';
                    feedbackAvatar.textContent = msgFmt;
                    feedbackAvatar.classList.remove('hidden');
                }
                actualizarBotonSubmit();
                return;
            }

            if (archivo.size > maxAvatarBytes) {
                resetearPreviewAvatar();
                mostrarBotonLimpiarAvatar(true);
                avatarValido = false;
                inputAvatar.classList.add('is-invalid');
                if (feedbackAvatar) {
                    const msgPeso = window.ntT
                        ? window.ntT('avatar_err_peso', 'La imagen de perfil no puede superar los 2 MB.')
                        : 'La imagen de perfil no puede superar los 2 MB.';
                    feedbackAvatar.textContent = msgPeso;
                    feedbackAvatar.classList.remove('hidden');
                }
                actualizarBotonSubmit();
                return;
            }

            avatarValido = true;
            mostrarBotonLimpiarAvatar(true);
            const reader = new FileReader();
            reader.onload = (ev) => {
                const resultado = ev && ev.target ? ev.target.result : '';
                if (resultado) {
                    mostrarPreviewAvatar(resultado, archivo.name);
                }
            };
            reader.onerror = () => {
                if (window.URL && URL.createObjectURL) {
                    mostrarPreviewAvatar(URL.createObjectURL(archivo), archivo.name);
                }
            };
            reader.readAsDataURL(archivo);
            actualizarBotonSubmit();
        });
    }

    if (btnLimpiarAvatar && inputAvatar) {
        btnLimpiarAvatar.addEventListener('click', () => {
            inputAvatar.value = '';
            inputAvatar.classList.remove('is-invalid');
            if (feedbackAvatar) {
                feedbackAvatar.textContent = '';
                feedbackAvatar.classList.add('hidden');
            }
            resetearPreviewAvatar();
            avatarValido = true;
            actualizarBotonSubmit();
        });
    }

    function actualizarChecklistPassword(valor) {
        const checks = {
            length: valor.length >= 10 && valor.length <= 64,
            lower: /[a-z]/.test(valor),
            upper: /[A-Z]/.test(valor),
            number: /[0-9]/.test(valor),
            special: regexEspecial.test(valor),
        };

        Object.entries(checks).forEach(([clave, cumple]) => {
            const el = reglasPwd[clave];
            if (!el) return;
            const icon = el.querySelector('.rule-icon');
            el.classList.toggle('is-met', cumple);
            el.classList.toggle('is-unmet', !cumple);
            if (icon) icon.textContent = cumple ? '✓' : '✗';
        });

        const cumplidas = Object.values(checks).filter(Boolean).length;
        const bar = document.getElementById('pwd-strength-bar');
        const label = document.getElementById('pwd-strength-label');
        if (bar && label) {
            const pct = valor.length === 0 ? 0 : (cumplidas / 5) * 100;
            bar.style.width = `${pct}%`;
            bar.classList.remove('bg-slate-300', 'bg-rose-500', 'bg-amber-500', 'bg-blue-500', 'bg-emerald-500');
            if (valor.length === 0) {
                bar.classList.add('bg-slate-300');
                label.textContent = 'Sin ingresar';
            } else if (cumplidas <= 2) {
                bar.classList.add('bg-rose-500');
                label.textContent = 'Débil';
            } else if (cumplidas <= 3) {
                bar.classList.add('bg-amber-500');
                label.textContent = 'Media';
            } else if (cumplidas === 4) {
                bar.classList.add('bg-blue-500');
                label.textContent = 'Buena';
            } else {
                bar.classList.add('bg-emerald-500');
                label.textContent = 'Segura (5/5)';
            }
        }

        return cumplidas === 5;
    }

    function validarFirstName(pintar = true) {
        const raw = campos.first_name.value;
        const val = raw.trim();
        let error = '';
        if (val.length === 0) {
            error = 'El nombre es obligatorio y no puede contener solo espacios.';
        } else if (val.length < 2 || val.length > 30) {
            error = 'Los nombres deben tener entre 2 y 30 caracteres.';
        } else if (!regexLetras.test(val)) {
            error = 'Los nombres solo pueden contener letras y espacios.';
        }
        estadoValidez.first_name = error === '';
        if (pintar) mostrarEstadoCampo('first_name', estadoValidez.first_name, error);
    }

    function validarLastName(pintar = true) {
        const raw = campos.last_name.value;
        const val = raw.trim();
        let error = '';
        if (val.length === 0) {
            error = 'Los apellidos son obligatorios y no pueden contener solo espacios.';
        } else if (val.length < 2 || val.length > 30) {
            error = 'Los apellidos deben tener entre 2 y 30 caracteres.';
        } else if (!regexLetras.test(val)) {
            error = 'Los apellidos solo pueden contener letras y espacios.';
        }
        estadoValidez.last_name = error === '';
        if (pintar) mostrarEstadoCampo('last_name', estadoValidez.last_name, error);
    }

    function validarDocumento(pintar = true) {
        const val = campos.documento.value.trim();
        let error = '';
        if (val.length === 0) {
            error = 'El número de documento es obligatorio.';
        } else if (/\s/.test(campos.documento.value.trim())) {
            error = 'El documento no debe contener espacios.';
        } else if (val.length < 5 || val.length > 15 || !regexDocumento.test(val)) {
            error = 'Debe tener entre 5 y 15 caracteres alfanuméricos sin espacios.';
        }
        estadoValidez.documento = error === '';
        if (pintar) mostrarEstadoCampo('documento', estadoValidez.documento, error);
    }

    function validarTelefono(pintar = true) {
        const val = campos.telefono.value.trim();
        let error = '';
        if (val.length === 0) {
            error = 'El teléfono es obligatorio.';
        } else if (!regexTelefono.test(val)) {
            error = 'El teléfono solo debe contener números.';
        } else if (val.length < 7 || val.length > 12) {
            error = 'El teléfono debe tener entre 7 y 12 dígitos.';
        }
        estadoValidez.telefono = error === '';
        if (pintar) mostrarEstadoCampo('telefono', estadoValidez.telefono, error);
    }

    function validarDireccion(pintar = true) {
        const val = campos.direccion.value.trim();
        let error = '';
        if (val.length === 0) {
            error = 'La dirección es obligatoria y no puede estar vacía.';
        } else if (val.length < 5 || val.length > 50) {
            error = 'La dirección debe tener entre 5 y 50 caracteres.';
        }
        estadoValidez.direccion = error === '';
        if (pintar) mostrarEstadoCampo('direccion', estadoValidez.direccion, error);
    }

    function validarPassword(pintar = true) {
        const val = campos.password.value;
        const cumpleReglas = actualizarChecklistPassword(val);
        let error = '';
        if (val.trim().length === 0) {
            error = 'La contraseña no puede estar vacía ni contener solo espacios.';
        } else if (!cumpleReglas) {
            error = 'Cumple las 5 reglas de seguridad (10-64 caracteres, mayúscula, minúscula, número y @#$%&*!).';
        }
        estadoValidez.password = error === '';
        if (pintar) mostrarEstadoCampo('password', estadoValidez.password, error);

        if (campos.confirm_password.value.length > 0) {
            validarConfirmPassword(true);
        }
    }

    function validarConfirmPassword(pintar = true) {
        const val = campos.confirm_password.value;
        const pwd = campos.password.value;
        let error = '';
        if (val.trim().length === 0) {
            error = 'Debes confirmar tu contraseña.';
        } else if (val.length < 10 || val.length > 64) {
            error = 'La confirmación debe tener entre 10 y 64 caracteres.';
        } else if (val !== pwd) {
            error = 'Las contraseñas no coinciden.';
        }
        estadoValidez.confirm_password = error === '';
        if (pintar) mostrarEstadoCampo('confirm_password', estadoValidez.confirm_password, error);
    }

    function validarAceptoDatos(pintar = true) {
        const marcado = campos.acepto_datos.checked;
        estadoValidez.acepto_datos = marcado;
        if (pintar) {
            mostrarEstadoCampo(
                'acepto_datos',
                marcado,
                marcado ? '' : 'Debes aceptar el tratamiento de datos personales.'
            );
        }
    }

    function verificarCorreoServidor(correo) {
        clearTimeout(emailTimer);
        const seqActual = ++emailSeq;
        emailPendiente = true;
        actualizarBotonSubmit();

        emailTimer = setTimeout(async () => {
            try {
                const resp = await fetch(`/usuarios/api/verificar-correo/?email=${encodeURIComponent(correo)}`);
                const data = await resp.json();
                if (seqActual !== emailSeq) return;

                emailPendiente = false;
                emailVerificado = correo;
                emailDuplicado = Boolean(data.existe);
                if (emailDuplicado) {
                    estadoValidez.email = false;
                    mostrarEstadoCampo('email', false, data.mensaje || 'Este correo ya se encuentra registrado.');
                } else {
                    estadoValidez.email = true;
                    mostrarEstadoCampo('email', true);
                }
            } catch (_err) {
                if (seqActual !== emailSeq) return;
                emailPendiente = false;
                emailDuplicado = false;
                estadoValidez.email = true;
                mostrarEstadoCampo('email', true);
            }
            actualizarBotonSubmit();
        }, 350);
    }

    function validarEmail(pintar = true, dispararFetch = true) {
        const val = campos.email.value.trim().toLowerCase();
        let error = '';
        if (val.length === 0) {
            error = 'El correo electrónico es obligatorio.';
        } else if (val.length < 6 || val.length > 40) {
            error = 'El correo debe tener entre 6 y 40 caracteres.';
        } else if (!regexEmail.test(val)) {
            error = 'Ingresa un correo electrónico con formato válido (ej. usuario@dominio.com).';
        }

        if (error !== '') {
            clearTimeout(emailTimer);
            emailPendiente = false;
            emailDuplicado = false;
            emailVerificado = '';
            estadoValidez.email = false;
            if (pintar) mostrarEstadoCampo('email', false, error);
            return;
        }

        if (emailVerificado === val && !emailPendiente) {
            estadoValidez.email = !emailDuplicado;
            if (pintar) {
                mostrarEstadoCampo(
                    'email',
                    !emailDuplicado,
                    emailDuplicado ? 'Este correo ya se encuentra registrado.' : ''
                );
            }
            return;
        }

        if (dispararFetch) {
            verificarCorreoServidor(val);
        } else {
            estadoValidez.email = true;
        }
    }

    function verificarUsernameServidor(username) {
        clearTimeout(usernameTimer);
        const seqActual = ++usernameSeq;
        usernamePendiente = true;
        actualizarBotonSubmit();

        usernameTimer = setTimeout(async () => {
            try {
                const resp = await fetch(`/usuarios/api/verificar-username/?username=${encodeURIComponent(username)}`);
                const data = await resp.json();
                if (seqActual !== usernameSeq) return;

                usernamePendiente = false;
                usernameVerificado = username.toLowerCase();
                usernameDuplicado = Boolean(data.existe);
                if (usernameDuplicado) {
                    estadoValidez.username = false;
                    mostrarEstadoCampo('username', false, data.mensaje || 'Este nombre de usuario ya está registrado.');
                } else {
                    estadoValidez.username = true;
                    mostrarEstadoCampo('username', true);
                }
            } catch (_err) {
                if (seqActual !== usernameSeq) return;
                usernamePendiente = false;
                usernameDuplicado = false;
                estadoValidez.username = true;
                mostrarEstadoCampo('username', true);
            }
            actualizarBotonSubmit();
        }, 350);
    }

    function validarUsername(pintar = true, dispararFetch = true) {
        const val = campos.username.value.trim();
        let error = '';
        if (val.length === 0) {
            error = 'El nombre de usuario es obligatorio.';
        } else if (val.length < 5 || val.length > 20 || !regexUsername.test(val)) {
            error = 'Debe tener entre 5 y 20 caracteres (solo letras, números o guion bajo).';
        }

        if (error !== '') {
            clearTimeout(usernameTimer);
            usernamePendiente = false;
            usernameDuplicado = false;
            usernameVerificado = '';
            estadoValidez.username = false;
            if (pintar) mostrarEstadoCampo('username', false, error);
            return;
        }

        if (usernameVerificado === val.toLowerCase() && !usernamePendiente) {
            estadoValidez.username = !usernameDuplicado;
            if (pintar) {
                mostrarEstadoCampo(
                    'username',
                    !usernameDuplicado,
                    usernameDuplicado ? 'Este nombre de usuario ya está registrado.' : ''
                );
            }
            return;
        }

        if (dispararFetch) {
            verificarUsernameServidor(val);
        } else {
            estadoValidez.username = true;
        }
    }

    const validadores = {
        first_name: validarFirstName,
        last_name: validarLastName,
        username: validarUsername,
        email: validarEmail,
        documento: validarDocumento,
        telefono: validarTelefono,
        direccion: validarDireccion,
        password: validarPassword,
        confirm_password: validarConfirmPassword,
        acepto_datos: validarAceptoDatos,
    };

    Object.entries(campos).forEach(([nombre, input]) => {
        if (!input) return;
        const eventoPrincipal = input.type === 'checkbox' ? 'change' : 'input';
        input.addEventListener(eventoPrincipal, () => {
            validadores[nombre](true, true);
            actualizarBotonSubmit();
        });
        input.addEventListener('blur', () => {
            validadores[nombre](true, true);
            actualizarBotonSubmit();
        });
    });

    // Toggles de ver/ocultar contraseña (Lucide)
    document.querySelectorAll('.toggle-password').forEach((btn) => {
        btn.addEventListener('click', () => {
            const targetId = btn.getAttribute('data-target');
            const input = document.getElementById(targetId);
            if (!input) return;
            const mostrar = input.type === 'password';
            input.type = mostrar ? 'text' : 'password';
            const eye = btn.querySelector('.icon-eye');
            const eyeOff = btn.querySelector('.icon-eye-off');
            if (eye) eye.classList.toggle('hidden', mostrar);
            if (eyeOff) eyeOff.classList.toggle('hidden', !mostrar);
        });
    });

    // Validación inicial silenciosa por si el servidor re-renderizó datos tras un POST con error
    Object.entries(campos).forEach(([nombre, input]) => {
        if (!input) return;
        const tieneValor = input.type === 'checkbox' ? input.checked : input.value.trim().length > 0;
        if (tieneValor && !input.classList.contains('is-invalid')) {
            validadores[nombre](true, false);
        }
    });
    actualizarBotonSubmit();
}

if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', initValidacionesRegistro);
} else {
    initValidacionesRegistro();
}
document.addEventListener('nt:page-loaded', initValidacionesRegistro);
