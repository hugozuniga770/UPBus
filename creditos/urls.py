"""Rutas HTTP de los créditos."""
from django.urls import path

from . import views

urlpatterns = [
    path("creditos", views.CreditosVista.as_view(), name="creditos"),
    path("recargas", views.RecargasVista.as_view(), name="recargas"),
    path("recargas/<int:recarga_id>/aprobar", views.AprobarRecargaVista.as_view(), name="aprobar-recarga"),
    path("recargas/<int:recarga_id>/rechazar", views.RechazarRecargaVista.as_view(), name="rechazar-recarga"),
    path("ajustes", views.AjustesVista.as_view(), name="ajustes"),
    path("retiros", views.RetirosVista.as_view(), name="retiros"),
    path("viajes/<int:viaje_id>/pagos", views.PagosDelViajeVista.as_view(), name="pagos-viaje"),
    path("viajes/<int:viaje_id>/pagos/efectivo", views.PagoEnEfectivoVista.as_view(), name="pago-efectivo"),
    path("viajes/<int:viaje_id>/mi-pago", views.MiPagoVista.as_view(), name="mi-pago"),
]
