"""Reglas de los créditos: deciden y, si no se permite, lanzan `Rechazo`.

No leen ni escriben la base de datos: reciben lo que necesitan como
parámetros.
"""
from comun.rechazos import Rechazo, SinPermiso
from cuentas.reglas import verificar_es_administrador

RECARGA_MINIMA = 5
MULTIPLO_DE_LA_RECARGA = 5
SALDO_INSUFICIENTE = "saldo insuficiente"

__all__ = [
    "verificar_es_administrador",
    "verificar_puede_recargar",
    "verificar_monto_de_recarga",
    "verificar_recarga_pendiente",
    "verificar_motivo",
    "verificar_monto_del_ajuste",
    "verificar_saldo_suficiente",
    "verificar_es_chofer",
    "verificar_monto_del_retiro",
    "verificar_mismo_reenvio",
]


# ---- HU-11: recarga y ajustes del administrador (BUS-RF-15, C-29) ----

def verificar_puede_recargar(usuario):
    if not usuario.puede_actuar_como_estudiante:
        raise SinPermiso("solo un estudiante puede recargar créditos")


def verificar_monto_de_recarga(monto):
    if monto < RECARGA_MINIMA:
        raise Rechazo(f"la recarga mínima es de {RECARGA_MINIMA} Bs")
    if monto % MULTIPLO_DE_LA_RECARGA:
        raise Rechazo(f"el monto debe ser múltiplo de {MULTIPLO_DE_LA_RECARGA}")


def verificar_recarga_pendiente(recarga):
    if recarga.estado != recarga.Estado.PENDIENTE:
        raise Rechazo("la recarga ya no está pendiente")


def verificar_motivo(motivo):
    if not (motivo or "").strip():
        raise Rechazo("escribe el motivo del ajuste")


def verificar_monto_del_ajuste(monto):
    if monto == 0:
        raise Rechazo("el ajuste no puede ser de 0 créditos")


def verificar_saldo_suficiente(saldo, monto_a_restar):
    """Ningún movimiento deja el saldo en negativo (C-29, BUS-RF-18)."""
    if monto_a_restar > saldo:
        raise Rechazo(SALDO_INSUFICIENTE)


# ---- HU-13: retiro del saldo del chofer (BUS-RF-18) ----

def verificar_es_chofer(usuario):
    if not usuario.es_chofer:
        raise SinPermiso("solo un chofer puede retirar su saldo")


def verificar_monto_del_retiro(monto):
    if monto <= 0:
        raise Rechazo("el monto del retiro debe ser mayor que 0")


# ---- Reenvíos: el mismo id_cliente solo repite la misma operación ----

def verificar_mismo_reenvio(es_la_misma_operacion):
    if not es_la_misma_operacion:
        raise Rechazo("identificador de operación ya usado")
