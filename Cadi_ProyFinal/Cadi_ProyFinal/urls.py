from django.contrib import admin
from django.urls import path, include
from Usuarios.views import login, logout
from Reservaciones.views import crear_reservacion, opciones_disponibles, cancelar_reservacion
from . import views
from .views import logout_view

urlpatterns = [
    path('admin/', views.admin, name="admin"),
    path('login/', login, name="login"),
    path('logout/', logout_view, name="logout"),
    path('inicio/', views.inicio, name="inicio"),
    path('reglas/', views.reglas, name="reglas"),
    path('reserva/', crear_reservacion, name="reserva"),
    path('opciones/', opciones_disponibles, name="opciones"),
    path('perfil/', views.perfil, name="perfil"),
    path('consultas/', views.consultas, name="consultas"),
    path('cancelar_reservacion/', cancelar_reservacion, name="cancelar_reservacion"),
]