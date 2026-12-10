from django.contrib import admin

from .models import Movimiento, PagoDeViaje, Recarga


@admin.register(Recarga)
class RecargaAdmin(admin.ModelAdmin):
    list_display = ("estudiante", "monto", "estado", "pedida_en", "revisada_por")
    list_filter = ("estado",)
    search_fields = ("estudiante__nombre", "estudiante__codigo", "id_cliente")


@admin.register(Movimiento)
class MovimientoAdmin(admin.ModelAdmin):
    list_display = ("cuenta", "tipo", "monto", "motivo", "hecho_por", "creado_en")
    list_filter = ("tipo",)
    search_fields = ("cuenta__nombre", "cuenta__codigo", "motivo", "id_cliente")


@admin.register(PagoDeViaje)
class PagoDeViajeAdmin(admin.ModelAdmin):
    list_display = ("viaje", "estudiante", "monto", "medio", "pagado_en")
    list_filter = ("medio",)
    search_fields = ("estudiante__nombre", "estudiante__codigo", "estudiante__correo", "id_cliente")
