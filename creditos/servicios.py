"""Servicios de los créditos: leen, llaman a las reglas y guardan.

Todo lo que cambia el saldo corre en una transacción y bloquea la cuenta
mientras se calcula el saldo, para que dos operaciones a la vez no lo dejen en
negativo (BUS-RC-03). En SQLite la transacción ya es única; en PostgreSQL
(T22) lo asegura `select_for_update`.
"""
from uuid import uuid4

from django.db import transaction
from django.db.models import Q, Sum

from comun.rechazos import NoExiste
from comun.tiempo import ahora as ahora_local
from cuentas.models import Usuario

from . import reglas
from .models import Movimiento, PagoDeViaje, Recarga

MOVIMIENTOS_QUE_SE_MUESTRAN = 50
RECARGAS_QUE_SE_MUESTRAN = 20


def saldo_de(cuenta):
    """El saldo es la suma de los movimientos: nunca se guarda aparte."""
    total = Movimiento.objects.filter(cuenta=cuenta).aggregate(total=Sum("monto"))["total"]
    return total or 0


def resumen(usuario):
    """Saldo, últimos movimientos, últimas recargas y viajes por pagar de quien consulta."""
    movimientos = Movimiento.objects.filter(cuenta=usuario).select_related("hecho_por")
    recargas = Recarga.objects.filter(estudiante=usuario).select_related("estudiante", "revisada_por")
    return {
        "saldo": saldo_de(usuario),
        "movimientos": list(movimientos[:MOVIMIENTOS_QUE_SE_MUESTRAN]),
        "recargas": list(recargas[:RECARGAS_QUE_SE_MUESTRAN]),
        "por_pagar": viajes_por_pagar(usuario),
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
    reglas.verificar_no_es_su_recarga(recarga, usuario)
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
    reglas.verificar_no_es_su_recarga(recarga, usuario)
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
    reglas.verificar_no_es_su_cuenta(usuario, cuenta_id)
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


# ---- HU-12: pago del viaje y comprobantes (BUS-RF-16) ----

def _comprobante():
    return f"PAGO-{uuid4().hex[:12].upper()}"


def _pago_con_datos(pago):
    return (
        PagoDeViaje.objects.select_related(
            "estudiante", "viaje__ruta", "viaje__horario", "viaje__chofer", "marcado_por"
        )
        .get(pk=pago.pk)
    )


@transaction.atomic
def pagar_viaje(usuario, viaje_id, id_cliente, ahora=None):
    """Cobra 5 créditos, abona al chofer y entrega un comprobante idempotente."""
    from viajes.models import Viaje

    reglas.verificar_estudiante(usuario)
    viaje_pk = getattr(viaje_id, "pk", viaje_id)
    viaje = Viaje.objects.select_related("ruta", "horario", "chofer").filter(pk=viaje_pk).first()
    if viaje is None:
        raise NoExiste("el viaje no existe")
    reglas.verificar_viaje_que_se_cobra(viaje)

    repetido = PagoDeViaje.objects.filter(id_cliente=id_cliente).first()
    if repetido is not None:
        reglas.verificar_mismo_reenvio(
            repetido.estudiante_id == usuario.pk and repetido.viaje_id == viaje.pk
        )
        return _pago_con_datos(repetido), False
    reglas.verificar_no_pago_antes(
        PagoDeViaje.objects.filter(viaje=viaje, estudiante=usuario).exists()
    )

    estudiante = _cuenta_bloqueada(usuario.pk)
    chofer = _cuenta_bloqueada(viaje.chofer_id)
    reglas.verificar_saldo_para_pagar(saldo_de(estudiante))
    momento = ahora() if ahora else ahora_local()
    comprobante = _comprobante()
    pago = PagoDeViaje.objects.create(
        viaje=viaje,
        estudiante=estudiante,
        monto=reglas.PRECIO_DEL_VIAJE,
        medio=PagoDeViaje.Medio.CREDITOS,
        id_cliente=id_cliente,
        pagado_en=momento,
    )
    Movimiento.objects.create(
        cuenta=estudiante,
        tipo=Movimiento.Tipo.PAGO,
        monto=-pago.monto,
        hecho_por=estudiante,
        viaje=viaje,
        comprobante=comprobante,
        creado_en=momento,
    )
    Movimiento.objects.create(
        cuenta=chofer,
        tipo=Movimiento.Tipo.PAGO,
        monto=pago.monto,
        hecho_por=estudiante,
        viaje=viaje,
        creado_en=momento,
    )
    return _pago_con_datos(pago), True


def _verificar_viaje_y_chofer(usuario, viaje_id):
    from viajes.models import Viaje

    viaje_pk = getattr(viaje_id, "pk", viaje_id)
    viaje = Viaje.objects.select_related("ruta", "horario", "chofer").filter(pk=viaje_pk).first()
    if viaje is None:
        raise NoExiste("el viaje no existe")
    reglas.verificar_pago_en_efectivo(usuario, viaje)
    return viaje


def mi_pago_del_viaje(usuario, viaje_id):
    """El comprobante de quien consulta en ese viaje, o `None` si todavía no pagó."""
    from viajes.models import Viaje

    if not Viaje.objects.filter(pk=viaje_id).exists():
        raise NoExiste("el viaje no existe")
    pago = PagoDeViaje.objects.filter(viaje_id=viaje_id, estudiante=usuario).first()
    return _pago_con_datos(pago) if pago else None


def viajes_por_pagar(usuario):
    """C-47: los viajes terminados en que el estudiante subió y todavía no pagó."""
    from viajes.models import AvisoDeSubida, Viaje

    if not usuario.puede_actuar_como_estudiante:
        return []
    viajes = (
        Viaje.objects.filter(
            estado=Viaje.Estado.TERMINADO,
            avisos__estudiante=usuario,
            avisos__estado=AvisoDeSubida.Estado.A_BORDO,
        )
        .exclude(pagos__estudiante=usuario)
        .select_related("ruta", "horario")
        .distinct()
        .order_by("-fecha", "-horario__salida", "-pk")
    )
    return list(viajes)


@transaction.atomic
def marcar_pago_en_efectivo(usuario, viaje_id, estudiante_id=None, ahora=None, codigo=None):
    """Registra el pago en efectivo sin tocar el saldo de ninguna cuenta.

    El chofer elige a un pasajero que avisó «Voy a subir» o, si subió sin usar
    la app, escribe su código exacto (C-47).
    """
    viaje = _verificar_viaje_y_chofer(usuario, viaje_id)
    reglas.verificar_viaje_que_se_cobra(viaje)
    if codigo is not None:
        estudiante = Usuario.objects.filter(codigo=codigo.strip()).first()
        reglas.verificar_estudiante_por_codigo(estudiante)
    else:
        estudiante = Usuario.objects.filter(pk=estudiante_id).first()
        if estudiante is None:
            raise NoExiste("el estudiante no existe")
    reglas.verificar_estudiante_sin_pago(
        PagoDeViaje.objects.filter(viaje=viaje, estudiante=estudiante).exists()
    )
    if codigo is None:
        reglas.verificar_pasajero_pendiente(
            _pasajeros_pendientes(viaje).filter(pk=estudiante.pk).exists()
        )
    pago = PagoDeViaje.objects.create(
        viaje=viaje,
        estudiante=estudiante,
        monto=reglas.PRECIO_DEL_VIAJE,
        medio=PagoDeViaje.Medio.EFECTIVO,
        marcado_por=usuario,
        pagado_en=ahora() if ahora else ahora_local(),
    )
    return _pago_con_datos(pago), True


def _pasajeros_pendientes(viaje):
    from viajes.models import AvisoDeSubida, Viaje

    if viaje.estado not in (Viaje.Estado.EN_CURSO, Viaje.Estado.TERMINADO):
        return Usuario.objects.none()
    return Usuario.objects.filter(
        avisos_de_subida__viaje=viaje, avisos_de_subida__estado__in=AvisoDeSubida.ACTIVOS,
    ).exclude(pk__in=viaje.pagos.values("estudiante_id"))


def pagos_del_viaje(usuario, viaje_id, buscar=""):
    """Lista comprobantes del chofer, filtrables por código, nombre o comprobante."""
    viaje = _verificar_viaje_y_chofer(usuario, viaje_id)
    pagos = PagoDeViaje.objects.filter(viaje=viaje).select_related(
        "estudiante", "viaje__ruta", "viaje__horario", "marcado_por"
    )
    termino = (buscar or "").strip()
    if termino:
        # El ID del comprobante (PAGO-…) está en el movimiento del estudiante (RF-16).
        con_ese_comprobante = Movimiento.objects.filter(
            viaje=viaje, tipo=Movimiento.Tipo.PAGO, comprobante__icontains=termino
        ).values("cuenta_id")
        pagos = pagos.filter(
            Q(estudiante__codigo__icontains=termino)
            | Q(estudiante__nombre__icontains=termino)
            | Q(estudiante__correo__icontains=termino)
            | Q(estudiante__in=con_ese_comprobante)
        )
    pendientes = _pasajeros_pendientes(viaje)
    if termino:
        pendientes = pendientes.filter(Q(codigo__icontains=termino) | Q(nombre__icontains=termino))
    return list(pagos.order_by("estudiante__nombre", "pk")), list(pendientes.order_by("nombre"))


@transaction.atomic
def devolver_pagos_de_viaje(viaje, ahora=None):
    """Devuelve los pagos con créditos al cancelar el viaje (BUS-RF-17)."""
    creditos = PagoDeViaje.objects.filter(
        viaje=viaje, medio=PagoDeViaje.Medio.CREDITOS
    ).select_related("estudiante")
    for pago in creditos:
        if Movimiento.objects.filter(
            cuenta=pago.estudiante, viaje=viaje, tipo=Movimiento.Tipo.DEVOLUCION
        ).exists():
            continue
        estudiante = _cuenta_bloqueada(pago.estudiante_id)
        chofer = _cuenta_bloqueada(viaje.chofer_id)
        momento = ahora() if ahora else ahora_local()
        comprobante = Movimiento.objects.filter(
            cuenta=estudiante, viaje=viaje, tipo=Movimiento.Tipo.PAGO
        ).values_list("comprobante", flat=True).first()
        Movimiento.objects.create(
            cuenta=estudiante,
            tipo=Movimiento.Tipo.DEVOLUCION,
            monto=pago.monto,
            hecho_por=viaje.chofer,
            viaje=viaje,
            comprobante=f"{comprobante}-DEV" if comprobante else None,
            creado_en=momento,
        )
        Movimiento.objects.create(
            cuenta=chofer,
            tipo=Movimiento.Tipo.DEVOLUCION,
            monto=-pago.monto,
            hecho_por=viaje.chofer,
            viaje=viaje,
            creado_en=momento,
        )
