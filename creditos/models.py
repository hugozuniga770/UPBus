"""Créditos: recargas y movimientos (HU-11 y HU-13; HU-12 agrega el pago).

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

    class Meta:
        ordering = ["-creado_en", "-id"]
        constraints = [
            models.CheckConstraint(condition=~Q(monto=0), name="movimiento_con_monto"),
        ]

    def __str__(self):
        return f"{self.cuenta.nombre} · {self.get_tipo_display()} · {self.monto:+d}"
