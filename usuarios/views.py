import json
import re
from pathlib import Path

from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.core.exceptions import ValidationError
from django.core.validators import validate_email
from django.db.models import Q
from django.db.models.deletion import ProtectedError
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_GET, require_POST
from PIL import Image, UnidentifiedImageError

from core.i18n import SESSION_KEY_IDIOMA, obtener_idioma, traducir

from .decorators import aplicar_cabeceras_no_cache, obtener_url_dashboard, rol_requerido
from .models import Usuario

EXTENSIONES_AVATAR_PERMITIDAS = {'.jpg', '.jpeg', '.png', '.webp'}
TAMANO_MAX_AVATAR_BYTES = 2 * 1024 * 1024  # 2 MB

REGEX_SOLO_LETRAS = re.compile(r'^[A-Za-zÁÉÍÓÚáéíóúÑñÜü\s]{2,30}$')
REGEX_USERNAME = re.compile(r'^[A-Za-z0-9_]{5,20}$')
REGEX_EMAIL = re.compile(r'^[^\s@]+@[^\s@]+\.[^\s@]{2,}$')
REGEX_DOCUMENTO = re.compile(r'^[A-Za-z0-9]{5,15}$')
REGEX_TELEFONO = re.compile(r'^[0-9]{7,12}$')
REGEX_ESPECIAL = re.compile(r'[@#$%&*!]')


def _validar_registro_backend(post_data):
    """Ejecuta validación espejo completa del registro en el servidor."""
    errores = {}
    datos = {
        'first_name': (post_data.get('first_name') or '').strip(),
        'last_name': (post_data.get('last_name') or '').strip(),
        'username': (post_data.get('username') or '').strip(),
        'email': (post_data.get('email') or '').strip().lower(),
        'documento': (post_data.get('documento') or '').strip(),
        'telefono': (post_data.get('telefono') or '').strip(),
        'direccion': (post_data.get('direccion') or '').strip(),
        'acepto_datos': post_data.get('acepto_datos') in ('on', 'true', '1', True),
    }
    password = post_data.get('password') or ''
    confirm_password = post_data.get('confirm_password') or ''

    if not (2 <= len(datos['first_name']) <= 30) or not REGEX_SOLO_LETRAS.match(datos['first_name']):
        errores['first_name'] = 'Los nombres deben tener entre 2 y 30 letras y no pueden estar vacíos.'

    if not (2 <= len(datos['last_name']) <= 30) or not REGEX_SOLO_LETRAS.match(datos['last_name']):
        errores['last_name'] = 'Los apellidos deben tener entre 2 y 30 letras y no pueden estar vacíos.'

    if not (5 <= len(datos['username']) <= 20) or not REGEX_USERNAME.match(datos['username']):
        errores['username'] = 'El usuario debe tener entre 5 y 20 caracteres (letras, números o guion bajo).'
    elif Usuario.objects.filter(username__iexact=datos['username']).exists():
        errores['username'] = 'Este nombre de usuario ya está registrado.'

    if not (6 <= len(datos['email']) <= 40) or not REGEX_EMAIL.match(datos['email']):
        errores['email'] = 'Ingresa un correo electrónico válido entre 6 y 40 caracteres.'
    else:
        try:
            validate_email(datos['email'])
        except ValidationError:
            errores['email'] = 'El formato del correo electrónico no es válido.'
        else:
            if Usuario.objects.filter(email__iexact=datos['email']).exists():
                errores['email'] = 'Este correo ya se encuentra registrado.'

    if not (5 <= len(datos['documento']) <= 15) or not REGEX_DOCUMENTO.match(datos['documento']):
        errores['documento'] = 'El documento debe tener entre 5 y 15 caracteres sin espacios.'
    elif Usuario.objects.filter(documento__iexact=datos['documento']).exists():
        errores['documento'] = 'Este número de documento ya está registrado.'

    if not (7 <= len(datos['telefono']) <= 12) or not REGEX_TELEFONO.match(datos['telefono']):
        errores['telefono'] = 'El teléfono debe contener entre 7 y 12 dígitos numéricos.'

    if not (5 <= len(datos['direccion']) <= 50):
        errores['direccion'] = 'La dirección debe tener entre 5 y 50 caracteres.'

    cumple_pwd = (
        10 <= len(password) <= 64
        and password.strip() != ''
        and bool(re.search(r'[a-z]', password))
        and bool(re.search(r'[A-Z]', password))
        and bool(re.search(r'[0-9]', password))
        and bool(REGEX_ESPECIAL.search(password))
    )
    if not cumple_pwd:
        errores['password'] = (
            'La contraseña debe tener entre 10 y 64 caracteres e incluir minúscula, '
            'mayúscula, número y un carácter especial (@#$%&*!).'
        )

    if not (10 <= len(confirm_password) <= 64) or confirm_password != password:
        errores['confirm_password'] = 'Las contraseñas no coinciden.'

    if not datos['acepto_datos']:
        errores['acepto_datos'] = 'Debes aceptar el tratamiento de datos personales y términos.'

    return datos, errores, password


def _validar_avatar_subido(archivo, idioma='es'):
    """Valida extensión, peso máximo (2 MB) e integridad real del avatar con Pillow."""
    if not archivo:
        return None

    extension = Path(archivo.name).suffix.lower()
    if extension not in EXTENSIONES_AVATAR_PERMITIDAS:
        return traducir('avatar_err_formato', idioma)

    if archivo.size > TAMANO_MAX_AVATAR_BYTES:
        return traducir('avatar_err_peso', idioma)

    try:
        imagen = Image.open(archivo)
        imagen.verify()
        archivo.seek(0)
    except (UnidentifiedImageError, OSError, ValueError):
        return traducir('avatar_err_invalido', idioma)

    return None


def _eliminar_archivo_avatar(usuario):
    """Elimina de forma segura el archivo físico del avatar actual si existe."""
    if usuario and getattr(usuario, 'avatar', None):
        try:
            usuario.avatar.delete(save=False)
        except OSError:
            pass


def registro_view(request):
    """Registro público de nuevos clientes con validación espejo en backend."""
    if request.user.is_authenticated:
        return redirect(obtener_url_dashboard(request.user))

    if request.method == 'POST':
        idioma = obtener_idioma(request)
        datos, errores, password = _validar_registro_backend(request.POST)
        archivo_avatar = request.FILES.get('avatar')
        if archivo_avatar:
            err_avatar = _validar_avatar_subido(archivo_avatar, idioma)
            if err_avatar:
                errores['avatar'] = err_avatar

        if errores:
            messages.error(request, 'Por favor corrige los campos marcados antes de continuar.')
            return render(
                request,
                'usuarios/registro.html',
                {'datos': datos, 'errores': errores},
                status=400,
            )

        usuario = Usuario(
            username=datos['username'],
            email=datos['email'],
            first_name=datos['first_name'],
            last_name=datos['last_name'],
            documento=datos['documento'],
            telefono=datos['telefono'],
            direccion=datos['direccion'],
            rol=Usuario.ROL_CLIENTE,
            acepto_datos=True,
            is_active=True,
        )
        if archivo_avatar:
            usuario.avatar = archivo_avatar
        usuario.set_password(password)
        usuario.save()

        messages.success(
            request,
            'Tu cuenta fue creada exitosamente. Ahora puedes iniciar sesión en NovaTech.',
        )
        return redirect('usuarios:login')

    return render(request, 'usuarios/registro.html', {'datos': {}, 'errores': {}})


@require_GET
def api_verificar_correo(request):
    """Consulta en vivo si un correo ya se encuentra registrado en MySQL."""
    correo = (request.GET.get('email') or '').strip().lower()
    if not correo:
        return JsonResponse({'existe': False, 'mensaje': ''})

    existe = Usuario.objects.filter(email__iexact=correo).exists()
    if existe:
        return JsonResponse(
            {
                'existe': True,
                'mensaje': 'Este correo ya se encuentra registrado.',
            }
        )
    return JsonResponse({'existe': False, 'mensaje': 'Correo disponible.'})


@require_GET
def api_verificar_username(request):
    """Consulta en vivo si un nombre de usuario ya se encuentra registrado."""
    username = (request.GET.get('username') or '').strip()
    if not username:
        return JsonResponse({'existe': False, 'mensaje': ''})

    existe = Usuario.objects.filter(username__iexact=username).exists()
    if existe:
        return JsonResponse(
            {
                'existe': True,
                'mensaje': 'Este nombre de usuario ya está registrado.',
            }
        )
    return JsonResponse({'existe': False, 'mensaje': 'Nombre de usuario disponible.'})


@require_POST
def api_verificar_usuario(request):
    """Valida en Vista 1 del login si existe una cuenta activa por correo o usuario."""
    try:
        payload = json.loads(request.body.decode('utf-8') or '{}')
    except (ValueError, UnicodeDecodeError):
        return JsonResponse(
            {'existe': False, 'mensaje': 'Solicitud inválida.'},
            status=400,
        )

    identificador = (payload.get('identificador') or '').strip()
    if not identificador or len(identificador) > 40:
        return JsonResponse(
            {'existe': False, 'mensaje': 'Ingresa un correo o nombre de usuario válido.'},
            status=400,
        )

    usuario = Usuario.objects.filter(
        Q(email__iexact=identificador) | Q(username__iexact=identificador),
        is_active=True,
    ).first()

    if not usuario:
        return JsonResponse(
            {
                'existe': False,
                'mensaje': 'No encontramos una cuenta asociada a esos datos.',
            },
            status=404,
        )

    nombre_mostrar = usuario.get_full_name().strip() or usuario.username
    return JsonResponse(
        {
            'existe': True,
            'identificador': usuario.email,
            'nombre_mostrar': nombre_mostrar,
        },
        status=200,
    )


def _resolver_destino_post_login(request, user, next_url):
    """Retorna la URL segura de destino acorde al rol del usuario autenticado."""
    dashboard_propio = obtener_url_dashboard(user)
    if next_url and url_has_allowed_host_and_scheme(next_url, allowed_hosts={request.get_host()}):
        if user.rol == Usuario.ROL_ADMIN:
            return next_url
        if user.rol == Usuario.ROL_EMPLEADO and not (
            next_url.startswith('/ventas/dashboard/admin')
            or next_url.startswith('/usuarios/gestion')
            or next_url.startswith('/ventas/gestion')
        ):
            return next_url
        if user.rol == Usuario.ROL_CLIENTE and not (
            next_url.startswith('/ventas/dashboard/admin')
            or next_url.startswith('/ventas/dashboard/empleado')
            or next_url.startswith('/usuarios/gestion')
            or next_url.startswith('/catalogo/')
            or next_url.startswith('/ventas/gestion')
        ):
            return next_url
    return dashboard_propio


def login_view(request):
    """Inicio de sesión animado en 2 vistas estilo Google con redirección por rol."""
    if request.user.is_authenticated:
        return redirect(obtener_url_dashboard(request.user))

    next_url = request.GET.get('next') or request.POST.get('next') or ''

    if request.method == 'POST':
        es_json = (
            'application/json' in (request.content_type or '')
            or 'application/json' in (request.headers.get('Accept') or '')
        )

        if 'application/json' in (request.content_type or ''):
            try:
                payload = json.loads(request.body.decode('utf-8') or '{}')
            except (ValueError, UnicodeDecodeError):
                return JsonResponse(
                    {
                        'ok': False,
                        'mensaje': 'No se pudo iniciar sesión. Verifica tus datos e intenta nuevamente.',
                    },
                    status=400,
                )
            identificador = (payload.get('identificador') or '').strip()
            password = payload.get('password') or ''
            next_url = payload.get('next') or next_url
        else:
            identificador = (request.POST.get('identificador') or '').strip()
            password = request.POST.get('password') or ''

        mensaje_error = 'No se pudo iniciar sesión. Verifica tus datos e intenta nuevamente.'
        user = None

        if identificador and len(identificador) <= 40 and password and len(password) <= 64:
            candidato = Usuario.objects.filter(
                Q(email__iexact=identificador) | Q(username__iexact=identificador),
                is_active=True,
            ).first()
            if candidato:
                user = authenticate(request, username=candidato.username, password=password)

        if user is None or not user.is_active:
            if es_json:
                return JsonResponse({'ok': False, 'mensaje': mensaje_error}, status=401)
            return render(
                request,
                'usuarios/login.html',
                {'error_login': mensaje_error, 'identificador': identificador, 'next_url': next_url},
                status=401,
            )

        login(request, user)
        destino = _resolver_destino_post_login(request, user, next_url)
        if es_json:
            return JsonResponse({'ok': True, 'redirect_url': destino}, status=200)
        return redirect(destino)

    return render(request, 'usuarios/login.html', {'next_url': next_url})


def logout_view(request):
    """Cierra la sesión activa del usuario, invalida caché y muestra notificación segura."""
    idioma = obtener_idioma(request)
    if request.user.is_authenticated:
        logout(request)
        request.session[SESSION_KEY_IDIOMA] = idioma
        messages.success(
            request,
            traducir('msg_logout_ok', idioma),
        )
    else:
        messages.info(request, traducir('msg_logout_ya_cerrada', idioma))
    return aplicar_cabeceras_no_cache(redirect('usuarios:login'))


def _cumple_politica_password(password):
    """Valida que la contraseña cumpla las 5 reglas de seguridad del PRD."""
    return (
        10 <= len(password) <= 64
        and password.strip() != ''
        and bool(re.search(r'[a-z]', password))
        and bool(re.search(r'[A-Z]', password))
        and bool(re.search(r'[0-9]', password))
        and bool(REGEX_ESPECIAL.search(password))
    )


def _validar_usuario_gestion(post_data, instancia=None, admin_actual=None):
    """Valida campos para creación o edición administrativa de usuarios/clientes."""
    roles_validos = {Usuario.ROL_ADMIN, Usuario.ROL_EMPLEADO, Usuario.ROL_CLIENTE}
    datos = {
        'first_name': (post_data.get('first_name') or '').strip(),
        'last_name': (post_data.get('last_name') or '').strip(),
        'username': (post_data.get('username') or '').strip(),
        'email': (post_data.get('email') or '').strip().lower(),
        'documento': (post_data.get('documento') or '').strip(),
        'telefono': (post_data.get('telefono') or '').strip(),
        'direccion': (post_data.get('direccion') or '').strip(),
        'rol': (post_data.get('rol') or Usuario.ROL_CLIENTE).strip(),
        'is_active': post_data.get('is_active') == 'on',
    }
    password = post_data.get('password') or ''
    errores = {}

    if not (2 <= len(datos['first_name']) <= 30) or not REGEX_SOLO_LETRAS.match(datos['first_name']):
        errores['first_name'] = 'Los nombres deben tener entre 2 y 30 letras.'

    if not (2 <= len(datos['last_name']) <= 30) or not REGEX_SOLO_LETRAS.match(datos['last_name']):
        errores['last_name'] = 'Los apellidos deben tener entre 2 y 30 letras.'

    qs_user = Usuario.objects.all()
    if instancia is not None:
        qs_user = qs_user.exclude(pk=instancia.pk)

    if not (5 <= len(datos['username']) <= 20) or not REGEX_USERNAME.match(datos['username']):
        errores['username'] = 'El usuario debe tener entre 5 y 20 caracteres alfanuméricos o guion bajo.'
    elif qs_user.filter(username__iexact=datos['username']).exists():
        errores['username'] = 'Este nombre de usuario ya está en uso.'

    if not (6 <= len(datos['email']) <= 40) or not REGEX_EMAIL.match(datos['email']):
        errores['email'] = 'Ingresa un correo electrónico válido (6 a 40 caracteres).'
    else:
        try:
            validate_email(datos['email'])
        except ValidationError:
            errores['email'] = 'El formato del correo electrónico no es válido.'
        else:
            if qs_user.filter(email__iexact=datos['email']).exists():
                errores['email'] = 'Este correo ya se encuentra registrado.'

    if not (5 <= len(datos['documento']) <= 15) or not REGEX_DOCUMENTO.match(datos['documento']):
        errores['documento'] = 'El documento debe tener entre 5 y 15 caracteres sin espacios.'
    elif qs_user.filter(documento__iexact=datos['documento']).exists():
        errores['documento'] = 'Este documento ya está registrado.'

    if not (7 <= len(datos['telefono']) <= 12) or not REGEX_TELEFONO.match(datos['telefono']):
        errores['telefono'] = 'El teléfono debe contener entre 7 y 12 dígitos.'

    if not (5 <= len(datos['direccion']) <= 50):
        errores['direccion'] = 'La dirección debe tener entre 5 y 50 caracteres.'

    if datos['rol'] not in roles_validos:
        errores['rol'] = 'Selecciona un rol válido.'

    if instancia is not None and admin_actual is not None and instancia.pk == admin_actual.pk:
        if datos['rol'] != Usuario.ROL_ADMIN:
            errores['rol'] = 'No puedes quitarte a ti mismo el rol de Administrador.'
        if not datos['is_active']:
            errores['is_active'] = 'No puedes desactivar tu propia cuenta en sesión.'

    if instancia is None:
        if not _cumple_politica_password(password):
            errores['password'] = (
                'La contraseña debe tener 10-64 caracteres, minúscula, mayúscula, número y (@#$%&*!).'
            )
    elif password != '' and not _cumple_politica_password(password):
        errores['password'] = (
            'La nueva contraseña debe tener 10-64 caracteres, minúscula, mayúscula, número y (@#$%&*!).'
        )

    return datos, errores, password


@rol_requerido(Usuario.ROL_ADMIN)
def gestion_usuarios_lista(request):
    """Listado administrativo de usuarios y clientes con filtro por rol."""
    rol_filtro = (request.GET.get('rol') or '').strip()
    roles_validos = {Usuario.ROL_ADMIN, Usuario.ROL_EMPLEADO, Usuario.ROL_CLIENTE}

    usuarios = Usuario.objects.all()
    if rol_filtro in roles_validos:
        usuarios = usuarios.filter(rol=rol_filtro)
    else:
        rol_filtro = ''

    return render(
        request,
        'usuarios/gestion_lista.html',
        {
            'usuarios': usuarios,
            'rol_filtro': rol_filtro,
        },
    )


@rol_requerido(Usuario.ROL_ADMIN)
def gestion_usuario_crear(request):
    """Permite al administrador crear usuarios internos o clientes."""
    if request.method == 'POST':
        datos, errores, password = _validar_usuario_gestion(request.POST)
        if errores:
            messages.error(request, 'No se pudo crear el usuario. Corrige los campos marcados.')
            return render(
                request,
                'usuarios/gestion_form.html',
                {'accion': 'Crear', 'datos': datos, 'errores': errores},
                status=400,
            )

        usuario = Usuario(
            username=datos['username'],
            email=datos['email'],
            first_name=datos['first_name'],
            last_name=datos['last_name'],
            documento=datos['documento'],
            telefono=datos['telefono'],
            direccion=datos['direccion'],
            rol=datos['rol'],
            is_staff=(datos['rol'] == Usuario.ROL_ADMIN),
            is_active=datos['is_active'],
            acepto_datos=True,
        )
        usuario.set_password(password)
        usuario.save()
        messages.success(request, f'Usuario "{usuario.username}" creado correctamente.')
        return redirect('usuarios:gestion_lista')

    return render(
        request,
        'usuarios/gestion_form.html',
        {'accion': 'Crear', 'datos': {'rol': Usuario.ROL_CLIENTE, 'is_active': True}, 'errores': {}},
    )


@rol_requerido(Usuario.ROL_ADMIN)
def gestion_usuario_editar(request, pk):
    """Permite al administrador editar datos, rol, estado y contraseña opcional."""
    usuario = get_object_or_404(Usuario, pk=pk)

    if request.method == 'POST':
        datos, errores, password = _validar_usuario_gestion(
            request.POST,
            instancia=usuario,
            admin_actual=request.user,
        )
        if errores:
            messages.error(request, 'No se pudo actualizar el usuario. Corrige los errores.')
            return render(
                request,
                'usuarios/gestion_form.html',
                {'accion': 'Editar', 'usuario_obj': usuario, 'datos': datos, 'errores': errores},
                status=400,
            )

        usuario.username = datos['username']
        usuario.email = datos['email']
        usuario.first_name = datos['first_name']
        usuario.last_name = datos['last_name']
        usuario.documento = datos['documento']
        usuario.telefono = datos['telefono']
        usuario.direccion = datos['direccion']
        usuario.rol = datos['rol']
        usuario.is_staff = datos['rol'] == Usuario.ROL_ADMIN
        usuario.is_active = datos['is_active']
        if password:
            usuario.set_password(password)
        usuario.save()

        messages.success(request, f'Usuario "{usuario.username}" actualizado correctamente.')
        return redirect('usuarios:gestion_lista')

    datos = {
        'first_name': usuario.first_name,
        'last_name': usuario.last_name,
        'username': usuario.username,
        'email': usuario.email,
        'documento': usuario.documento,
        'telefono': usuario.telefono,
        'direccion': usuario.direccion,
        'rol': usuario.rol,
        'is_active': usuario.is_active,
    }
    return render(
        request,
        'usuarios/gestion_form.html',
        {'accion': 'Editar', 'usuario_obj': usuario, 'datos': datos, 'errores': {}},
    )


@rol_requerido(Usuario.ROL_ADMIN)
@require_POST
def gestion_usuario_toggle_activo(request, pk):
    """Activa o desactiva la cuenta de un usuario (sin autodesactivarse)."""
    usuario = get_object_or_404(Usuario, pk=pk)
    if usuario.pk == request.user.pk:
        messages.error(request, 'No puedes desactivar tu propia cuenta mientras estás en sesión.')
        return redirect('usuarios:gestion_lista')

    usuario.is_active = not usuario.is_active
    usuario.save(update_fields=['is_active'])
    estado_txt = 'activado' if usuario.is_active else 'desactivado'
    messages.success(request, f'Usuario "{usuario.username}" {estado_txt} correctamente.')
    return redirect('usuarios:gestion_lista')


@rol_requerido(Usuario.ROL_ADMIN)
@require_POST
def gestion_usuario_eliminar(request, pk):
    """Elimina un usuario evitando autoeliminación y capturando ProtectedError."""
    usuario = get_object_or_404(Usuario, pk=pk)
    if usuario.pk == request.user.pk:
        messages.error(request, 'No puedes eliminar tu propia cuenta en sesión.')
        return redirect('usuarios:gestion_lista')

    nombre_usuario = usuario.username
    try:
        usuario.delete()
    except ProtectedError:
        messages.error(
            request,
            f'No se puede eliminar "{nombre_usuario}" porque tiene pedidos asociados. Te recomendamos desactivar su cuenta.',
        )
    else:
        messages.success(request, f'Usuario "{nombre_usuario}" eliminado correctamente.')
    return redirect('usuarios:gestion_lista')


@rol_requerido(Usuario.ROL_ADMIN, Usuario.ROL_EMPLEADO, Usuario.ROL_CLIENTE)
def mi_perfil_view(request):
    """Vista unificada de perfil para cualquier rol con edición de datos y foto avatar."""
    usuario = request.user
    idioma = obtener_idioma(request)
    dashboard_url = obtener_url_dashboard(usuario)

    if request.method == 'POST':
        if request.POST.get('accion') == 'eliminar_avatar':
            _eliminar_archivo_avatar(usuario)
            usuario.avatar = None
            usuario.save(update_fields=['avatar'])
            messages.success(request, traducir('msg_avatar_eliminado', idioma))
            return redirect('usuarios:mi_perfil')

        datos = {
            'first_name': (request.POST.get('first_name') or '').strip(),
            'last_name': (request.POST.get('last_name') or '').strip(),
            'telefono': (request.POST.get('telefono') or '').strip(),
            'direccion': (request.POST.get('direccion') or '').strip(),
        }
        errores = {}

        if not (2 <= len(datos['first_name']) <= 30) or not REGEX_SOLO_LETRAS.match(datos['first_name']):
            errores['first_name'] = 'Los nombres deben tener entre 2 y 30 letras y no pueden estar vacíos.'

        if not (2 <= len(datos['last_name']) <= 30) or not REGEX_SOLO_LETRAS.match(datos['last_name']):
            errores['last_name'] = 'Los apellidos deben tener entre 2 y 30 letras y no pueden estar vacíos.'

        if not (7 <= len(datos['telefono']) <= 12) or not REGEX_TELEFONO.match(datos['telefono']):
            errores['telefono'] = 'El teléfono debe contener entre 7 y 12 dígitos numéricos.'

        if not (5 <= len(datos['direccion']) <= 50):
            errores['direccion'] = 'La dirección debe tener entre 5 y 50 caracteres.'

        archivo_avatar = request.FILES.get('avatar')
        if archivo_avatar:
            err_avatar = _validar_avatar_subido(archivo_avatar, idioma)
            if err_avatar:
                errores['avatar'] = err_avatar

        if errores:
            messages.error(request, traducir('msg_perfil_errores', idioma))
            return render(
                request,
                'usuarios/mi_perfil.html',
                {
                    'datos': datos,
                    'errores': errores,
                    'dashboard_url': dashboard_url,
                },
                status=400,
            )

        usuario.first_name = datos['first_name']
        usuario.last_name = datos['last_name']
        usuario.telefono = datos['telefono']
        usuario.direccion = datos['direccion']
        if archivo_avatar:
            _eliminar_archivo_avatar(usuario)
            usuario.avatar = archivo_avatar
        usuario.save()

        messages.success(request, traducir('msg_perfil_ok', idioma))
        return redirect('usuarios:mi_perfil')

    datos_iniciales = {
        'first_name': usuario.first_name,
        'last_name': usuario.last_name,
        'telefono': usuario.telefono,
        'direccion': usuario.direccion,
    }
    return render(
        request,
        'usuarios/mi_perfil.html',
        {
            'datos': datos_iniciales,
            'errores': {},
            'dashboard_url': dashboard_url,
        },
    )
