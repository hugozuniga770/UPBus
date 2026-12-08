"""Servicios de los créditos: leen, llaman a las reglas y guardan.

Todo lo que cambia el saldo corre en una transacción y bloquea la cuenta
mientras se calcula el saldo, para que dos operaciones a la vez no lo dejen en
negativo (BUS-RC-03). En SQLite la transacción ya es única; en PostgreSQL
(T22) lo asegura `select_for_update`.
"""
from django.db import transaction
from django.db.models import Sum

from comun.rechazos import NoExiste
from comun.tiempo import ahora as ahora_local
from cuentas.models import Usuario

from . import reglas
from .models import Movimiento, Recarga

MOVIMIENTOS_QUE_SE_MUESTRAN = 50
RECARGAS_QUE_SE_MUESTRAN = 20


def saldo_de(cuenta):
    """El saldo es la suma de los movimientos: nunca se guarda aparte."""
    total = Movimiento.objects.filter(cuenta=cuenta).aggregate(total=Sum("monto"))["total"]
    return total or 0


def resumen(usuario):
    """Saldo, últimos movimientos y últimas recargas de quien consulta."""
    movimientos = Movimiento.objects.filter(cuenta=usuario).select_related("hecho_por")
    recargas = Recarga.objects.filter(estudiante=usuario).select_related("estudiante", "revisada_por")
    return {
        "saldo": saldo_de(usuario),
        "movimientos": list(movimientos[:MOVIMIENTOS_QUE_SE_MUESTRAN]),
        "recargas": list(recargas[:RECARGAS_QUE_SE_MUESTRAN]),
    }


def _cuenta_bloqueada(cuenta_id):
    cuenta = Usuario.objects.select_for_update().filter(pk=cuenta_id).first()
    if cuenta is None:
        raise NoExiste("la cuenta no existe")
    return cuenta


def _recarga_bloqueada(recarga_id):
    recarga = (
        Recarga.objects.select_for_update()
        .select_related("estudiante")
        .filter(pk=recarga_id)
        .first()
    )
    if recarga is None:
        raise NoExiste("la recarga no existe")
    return recarga


# ---- HU-11: recarga (BUS-RF-15) ----

@transaction.atomic
def pedir_recarga(usuario, id_cliente, monto, ahora=ahora_local):
    repetida = Recarga.objects.filter(id_cliente=id_cliente).first()
    if repetida is not None:
        reglas.verificar_mismo_reenvio(repetida.estudiante_id == usuario.pk and repetida.monto == monto)
        return repetida, False
    reglas.verificar_puede_recargar(usuario)
    reglas.verificar_monto_de_recarga(monto)
    recarga = Recarga.objects.create(
        id_cliente=id_cliente,
        estudiante=usuario,
        monto=monto,
        pedida_en=ahora(),
    )
    return recarga, True


def recargas_pendientes(usuario):
    reglas.verificar_es_administrador(usuario)
    return list(
        Recarga.objects.filter(estado=Recarga.Estado.PENDIENTE)
        .select_related("estudiante")
        .order_by("pedida_en", "id")
    )


@transaction.atomic
def aprobar_recarga(usuario, recarga_id, ahora=ahora_local):
    """Simula la pasarela de pagos: el administrador aprueba y se suman los créditos."""
    reglas.verificar_es_administrador(usuario)
    recarga = _recarga_bloqueada(recarga_id)
    reglas.verificar_recarga_pendiente(recarga)
    momento = ahora()
    recarga.estado = Recarga.Estado.APROBADA
    recarga.revisada_por = usuario
    recarga.revisada_en = momento
    recarga.save(update_fields=["estado", "revisada_por", "revisada_en"])
    Movimiento.objects.create(
        cuenta=recarga.estudiante,
        tipo=Movimiento.Tipo.RECARGA,
        monto=recarga.monto,
        hecho_por=usuario,
        recarga=recarga,
        creado_en=momento,
    )
    return recarga


@transaction.atomic
def rechazar_recarga(usuario, recarga_id, ahora=ahora_local):
    reglas.verificar_es_administrador(usuario)
    recarga = _recarga_bloqueada(recarga_id)
    reglas.verificar_recarga_pendiente(recarga)
    recarga.estado = Recarga.Estado.RECHAZADA
    recarga.revisada_por = usuario
    recarga.revisada_en = ahora()
    recarga.save(update_fields=["estado", "revisada_por", "revisada_en"])
    return recarga


# ---- HU-11: el administrador da y quita créditos (C-29) ----

@transaction.atomic
def ajustar(usuario, cuenta_id, monto, motivo, id_cliente, ahora=ahora_local):
    """`monto` positivo da créditos y negativo los quita, siempre con un motivo."""
    reglas.verificar_es_administrador(usuario)
    repetido = Movimiento.objects.filter(id_cliente=id_cliente).first()
    if repetido is not None:
        reglas.verificar_mismo_reenvio(
            repetido.tipo == Movimiento.Tipo.AJUSTE
            and repetido.hecho_por_id == usuario.pk
            and repetido.cuenta_id == cuenta_id
            and repetido.monto == monto
        )
        return repetido, False
    reglas.verificar_motivo(motivo)
    reglas.verificar_monto_del_ajuste(monto)
    cuenta = _cuenta_bloqueada(cuenta_id)
    if monto < 0:
        reglas.verificar_saldo_suficiente(saldo_de(cuenta), -monto)
    movimiento = Movimiento.objects.create(
        cuenta=cuenta,
        tipo=Movimiento.Tipo.AJUSTE,
        monto=monto,
        motivo=motivo.strip(),
        hecho_por=usuario,
        id_cliente=id_cliente,
        creado_en=ahora(),
    )
    return movimiento, True


# ---- HU-13: retiro del saldo del chofer (BUS-RF-18) ----

@transaction.atomic
def retirar(usuario, monto, id_cliente, ahora=ahora_local):
    """El retiro es simulado: queda el movimiento y el saldo baja (sesión 6, sección 3)."""
    reglas.verificar_es_chofer(usuario)
    repetido = Movimiento.objects.filter(id_cliente=id_cliente).first()
    if repetido is not None:
        reglas.verificar_mismo_reenvio(
            repetido.tipo == Movimiento.Tipo.RETIRO
            and repetido.cuenta_id == usuario.pk
            and repetido.monto == -monto
        )
        return repetido, False
    reglas.verificar_monto_del_retiro(monto)
    cuenta = _cuenta_bloqueada(usuario.pk)
    reglas.verificar_saldo_suficiente(saldo_de(cuenta), monto)
    movimiento = Movimiento.objects.create(
        cuenta=cuenta,
        tipo=Movimiento.Tipo.RETIRO,
        monto=-monto,
        hecho_por=usuario,
        id_cliente=id_cliente,
        creado_en=ahora(),
    )
    return movimiento, True
