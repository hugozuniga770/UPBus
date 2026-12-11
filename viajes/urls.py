"""Rutas HTTP de los viajes."""
from django.urls import path

from . import views

urlpatterns = [
    path("viajes", views.ViajesVista.as_view(), name="viajes"),
    path("viajes/<int:viaje_id>", views.ViajeVista.as_view(), name="viaje"),
    path("viajes/<int:viaje_id>/iniciar", views.IniciarViajeVista.as_view(), name="iniciar-viaje"),
    path("viajes/<int:viaje_id>/terminar", views.TerminarViajeVista.as_view(), name="terminar-viaje"),
    path("viajes/<int:viaje_id>/cancelar", views.CancelarViajeVista.as_view(), name="cancelar-viaje"),
    path("viajes/<int:viaje_id>/posiciones", views.PosicionesVista.as_view(), name="posiciones-viaje"),
    path("viajes/<int:viaje_id>/avisos", views.AvisosVista.as_view(), name="avisos-viaje"),
    path("viajes/<int:viaje_id>/mi-aviso", views.MiAvisoVista.as_view(), name="mi-aviso"),
    path("avisos/<int:aviso_id>/cancelar", views.CancelarAvisoVista.as_view(), name="cancelar-aviso"),
    path("avisos/<int:aviso_id>/ubicacion", views.UbicacionDelAvisoVista.as_view(), name="ubicacion-aviso"),
    path("simulaciones", views.SimulacionesVista.as_view(), name="simulaciones"),
    path("simulaciones/<int:simulacion_id>/detener", views.DetenerSimulacionVista.as_view(), name="detener-simulacion"),
    path("avisos/<int:aviso_id>/subio", views.SubioVista.as_view(), name="subio-aviso"),
    path("avisos/<int:aviso_id>/no-se-presento", views.NoSePresentoVista.as_view(), name="no-se-presento-aviso"),
    path("viajes/<int:viaje_id>/confirmados", views.ConfirmadosViajeVista.as_view(), name="confirmados-viaje"),
]
