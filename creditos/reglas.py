"""Reglas de los créditos: deciden y, si no se permite, lanzan `Rechazo`.

No leen ni escriben la base de datos: reciben lo que necesitan como
parámetros.
"""
from comun.rechazos import Rechazo, SinPermiso
from cuentas.reglas import verificar_es_administrador

RECARGA_MINIMA = 5
MULTIPLO_DE_LA_RECARGA = 5
SALDO_INSUFICIENTE = "saldo insuficiente"
PRECIO_DEL_VIAJE = 5

__all__ = [
    "verificar_es_administrador",
    "verificar_puede_recargar",
    "verificar_monto_de_recarga",
    "verificar_recarga_pendiente",
    "verificar_no_es_su_recarga",
    "verificar_no_es_su_cuenta",
    "verificar_motivo",
    "verificar_monto_del_ajuste",
    "verificar_saldo_suficiente",
    "verificar_saldo_para_pagar",
    "verificar_es_chofer",
    "verificar_monto_del_retiro",
    "verificar_mismo_reenvio",
    "verificar_estudiante",
    "verificar_viaje_en_curso",
    "verificar_no_pago_antes",
    "verificar_pago_en_efectivo",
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


def verificar_no_es_su_recarga(recarga, usuario):
    """C-46: la recarga de un administrador la revisa otro administrador.

    Un administrador no necesita créditos; si alguna vez recarga, no se aprueba a sí
    mismo. En la app real la recarga de cualquiera se paga en la pasarela de pagos.
    """
    if recarga.estudiante_id == usuario.pk:
        raise SinPermiso("tu recarga la revisa otro administrador")


def verificar_no_es_su_cuenta(usuario, cuenta_id):
    """C-46: un administrador no se da ni se quita créditos a sí mismo."""
    if cuenta_id == usuario.pk:
        raise SinPermiso("tus créditos los ajusta otro administrador")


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


def verificar_saldo_para_pagar(saldo):
    if saldo < PRECIO_DEL_VIAJE:
        raise Rechazo("saldo insuficiente: paga en efectivo")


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


# ---- HU-12: pago y comprobante (BUS-RF-16 y BUS-RF-17) ----

def verificar_estudiante(usuario):
    if not usuario.puede_actuar_como_estudiante:
        raise SinPermiso("solo un estudiante puede pagar el viaje")


def verificar_viaje_en_curso(viaje):
    if viaje.estado != "en_curso":
        raise Rechazo("el viaje no está en curso")


def verificar_no_pago_antes(hay_pago):
    if hay_pago:
        raise Rechazo("ya pagaste este viaje")


def verificar_pago_en_efectivo(usuario, viaje):
    if viaje.chofer_id != usuario.pk and not usuario.es_administrador:
        raise SinPermiso("solo el chofer de este viaje puede marcar pagos")


def verificar_pasajero_pendiente(es_pendiente):
    if not es_pendiente:
        raise Rechazo("el estudiante no está confirmado ni a bordo de este viaje")
