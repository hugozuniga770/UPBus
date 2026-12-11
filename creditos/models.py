"""Créditos: recargas, pagos y movimientos (HU-11 a HU-13).

El saldo de una cuenta es la suma de sus movimientos: nunca se guarda aparte.
Cada recarga aprobada, ajuste o retiro es un movimiento completo o ninguno
(BUS-RC-03). 1 crédito = 1 Bs.
"""
from django.conf import settings
from django.db import models
from django.db.models import Q


class Recarga(models.Model):
    """Lo que un estudiante pide recargar; suma créditos cuando se aprueba (HU-11)."""

    class Estado(models.TextChoices):
        PENDIENTE = "pendiente", "Pendiente"
        APROBADA = "aprobada", "Aprobada"
        RECHAZADA = "rechazada", "Rechazada"

    # Un reenvío del celular trae el mismo id_cliente y no crea otra recarga.
    id_cliente = models.CharField(max_length=64, unique=True)
    estudiante = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        related_name="recargas",
        on_delete=models.PROTECT,
    )
    monto = models.PositiveIntegerField()
    estado = models.CharField(max_length=10, choices=Estado.choices, default=Estado.PENDIENTE)
    pedida_en = models.DateTimeField()
    revisada_por = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        related_name="recargas_revisadas",
        on_delete=models.PROTECT,
    )
    revisada_en = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-pedida_en", "-id"]

    def __str__(self):
        return f"{self.estudiante.nombre} · {self.monto} Bs · {self.get_estado_display()}"


class PagoDeViaje(models.Model):
    """El comprobante de un estudiante para un viaje concreto (HU-12)."""

    class Medio(models.TextChoices):
        CREDITOS = "creditos", "Créditos"
        EFECTIVO = "efectivo", "Efectivo"

    viaje = models.ForeignKey("viajes.Viaje", related_name="pagos", on_delete=models.PROTECT)
    estudiante = models.ForeignKey(
        settings.AUTH_USER_MODEL, related_name="pagos_de_viaje", on_delete=models.PROTECT
    )
    monto = models.PositiveIntegerField(default=5)
    medio = models.CharField(max_length=10, choices=Medio.choices)
    # Lo genera el celular para el pago con créditos; el efectivo lo marca el chofer.
    id_cliente = models.CharField(max_length=64, unique=True, null=True, blank=True)
    marcado_por = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        related_name="pagos_marcados",
        on_delete=models.PROTECT,
    )
    pagado_en = models.DateTimeField()

    class Meta:
        ordering = ["pagado_en", "id"]
        constraints = [
            models.UniqueConstraint(
                fields=["viaje", "estudiante"], name="un_pago_por_estudiante_y_viaje"
            )
        ]

    def __str__(self):
        return f"{self.estudiante.nombre} · {self.viaje} · {self.get_medio_display()}"


class Movimiento(models.Model):
    """Un cambio del saldo de una cuenta, con signo: positivo suma y negativo resta."""

    class Tipo(models.TextChoices):
        RECARGA = "recarga", "Recarga"
        PAGO = "pago", "Pago"
        DEVOLUCION = "devolucion", "Devolución"
        RETIRO = "retiro", "Retiro"
        AJUSTE = "ajuste", "Ajuste"

    cuenta = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        related_name="movimientos",
        on_delete=models.PROTECT,
    )
    tipo = models.CharField(max_length=10, choices=Tipo.choices)
    monto = models.IntegerField()
    # Solo en los ajustes del administrador (C-29).
    motivo = models.CharField(max_length=200, blank=True)
    # Quién lo hizo: el administrador que aprobó o ajustó, o el chofer que retiró.
    hecho_por = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        related_name="movimientos_hechos",
        on_delete=models.PROTECT,
    )
    recarga = models.OneToOneField(
        Recarga,
        null=True,
        blank=True,
        related_name="movimiento",
        on_delete=models.PROTECT,
    )
    # Los retiros y ajustes llevan id_cliente: un reenvío no los repite.
    id_cliente = models.CharField(max_length=64, unique=True, null=True, blank=True)
    creado_en = models.DateTimeField()
    viaje = models.ForeignKey(
        "viajes.Viaje",
        null=True,
        blank=True,
        related_name="movimientos_de_creditos",
        on_delete=models.PROTECT,
    )
    comprobante = models.CharField(max_length=64, unique=True, null=True, blank=True)

    class Meta:
        ordering = ["-creado_en", "-id"]
        constraints = [
            models.CheckConstraint(condition=~Q(monto=0), name="movimiento_con_monto"),
        ]

    def __str__(self):
        return f"{self.cuenta.nombre} · {self.get_tipo_display()} · {self.monto:+d}"
