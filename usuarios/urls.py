from django.urls import path

from . import views

app_name = 'usuarios'

urlpatterns = [
    path('registro/', views.registro_view, name='registro'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('perfil/', views.mi_perfil_view, name='mi_perfil'),
    path('api/verificar-correo/', views.api_verificar_correo, name='api_verificar_correo'),
    path('api/verificar-username/', views.api_verificar_username, name='api_verificar_username'),
    path('api/verificar-usuario/', views.api_verificar_usuario, name='api_verificar_usuario'),
    path('gestion/', views.gestion_usuarios_lista, name='gestion_lista'),
    path('gestion/crear/', views.gestion_usuario_crear, name='gestion_crear'),
    path('gestion/<int:pk>/editar/', views.gestion_usuario_editar, name='gestion_editar'),
    path('gestion/<int:pk>/toggle-activo/', views.gestion_usuario_toggle_activo, name='gestion_toggle_activo'),
    path('gestion/<int:pk>/eliminar/', views.gestion_usuario_eliminar, name='gestion_eliminar'),
]
