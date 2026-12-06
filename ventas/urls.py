from django.urls import path

from . import views

app_name = 'ventas'

urlpatterns = [
    path('api/crear-pedido/', views.api_crear_pedido, name='api_crear_pedido'),
    path('dashboard/admin/', views.dashboard_admin, name='dashboard_admin'),
    path('dashboard/empleado/', views.dashboard_empleado, name='dashboard_empleado'),
    path('dashboard/cliente/', views.dashboard_cliente, name='dashboard_cliente'),
    path('dashboard/cliente/perfil/', views.actualizar_perfil_cliente, name='actualizar_perfil_cliente'),
    path('gestion/', views.gestion_ventas, name='gestion_ventas'),
    path('gestion/<int:pk>/estado/', views.cambiar_estado_pedido, name='cambiar_estado_pedido'),
    path('gestion/<int:pk>/eliminar/', views.eliminar_pedido, name='eliminar_pedido'),
    path('mensajes/<int:pk>/leido/', views.marcar_mensaje_leido, name='marcar_mensaje_leido'),
]
