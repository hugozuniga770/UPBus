"""Vistas de los créditos: reciben, llaman al servicio y responden."""
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from comun.vistas import leer

from . import servicios
from .serializadores import (
    AjusteEntrada,
    RecargaEntrada,
    RetiroEntrada,
    PagoEntrada,
    PagoEfectivoEntrada,
    movimiento_a_dict,
    pago_a_dict,
    persona_a_dict,
    recarga_a_dict,
    viaje_por_pagar_a_dict,
)


def _codigo(creado):
    return status.HTTP_201_CREATED if creado else status.HTTP_200_OK


class CreditosVista(APIView):
    """GET: el saldo, los movimientos y las recargas de quien consulta."""

    def get(self, request):
        datos = servicios.resumen(request.user)
        return Response({
            "saldo": datos["saldo"],
            "movimientos": [movimiento_a_dict(m) for m in datos["movimientos"]],
            "recargas": [recarga_a_dict(r) for r in datos["recargas"]],
            "por_pagar": [viaje_por_pagar_a_dict(v) for v in datos["por_pagar"]],
        })


class RecargasVista(APIView):
    """HU-11. GET: recargas pendientes (administrador) · POST: pedir una recarga."""

    def get(self, request):
        recargas = servicios.recargas_pendientes(request.user)
        return Response({"recargas": [recarga_a_dict(r) for r in recargas]})

    def post(self, request):
        datos = leer(RecargaEntrada, request.data)
        recarga, creada = servicios.pedir_recarga(request.user, datos["id_cliente"], datos["monto"])
        return Response({"recarga": recarga_a_dict(recarga)}, status=_codigo(creada))


class AprobarRecargaVista(APIView):
    """HU-11. POST: el administrador aprueba la recarga y se suman los créditos."""

    def post(self, request, recarga_id):
        recarga = servicios.aprobar_recarga(request.user, recarga_id)
        return Response({"recarga": recarga_a_dict(recarga)})


class RechazarRecargaVista(APIView):
    """HU-11. POST: el administrador rechaza la recarga; el saldo no cambia."""

    def post(self, request, recarga_id):
        recarga = servicios.rechazar_recarga(request.user, recarga_id)
        return Response({"recarga": recarga_a_dict(recarga)})


class AjustesVista(APIView):
    """HU-11 (C-29). POST: el administrador da (monto positivo) o quita (negativo) créditos."""

    def post(self, request):
        datos = leer(AjusteEntrada, request.data)
        movimiento, creado = servicios.ajustar(
            request.user, datos["cuenta"], datos["monto"], datos["motivo"], datos["id_cliente"]
        )
        return Response(
            {"movimiento": movimiento_a_dict(movimiento), "saldo": servicios.saldo_de(movimiento.cuenta)},
            status=_codigo(creado),
        )


class RetirosVista(APIView):
    """HU-13. POST: el chofer retira todo o parte de su saldo."""

    def post(self, request):
        datos = leer(RetiroEntrada, request.data)
        movimiento, creado = servicios.retirar(request.user, datos["monto"], datos["id_cliente"])
        return Response(
            {"movimiento": movimiento_a_dict(movimiento), "saldo": servicios.saldo_de(request.user)},
            status=_codigo(creado),
        )


class PagosDelViajeVista(APIView):
    """HU-12. Lista los comprobantes del viaje y su total."""

    def get(self, request, viaje_id):
        pagos, pendientes = servicios.pagos_del_viaje(request.user, viaje_id, request.query_params.get("buscar"))
        return Response({
            "pagos": [pago_a_dict(pago) for pago in pagos], "total": sum(p.monto for p in pagos),
            "pendientes": [persona_a_dict(p) for p in pendientes],
        })

    def post(self, request, viaje_id):
        datos = leer(PagoEntrada, request.data)
        pago, creado = servicios.pagar_viaje(
            request.user, viaje_id, datos["id_cliente"]
        )
        return Response({"pago": pago_a_dict(pago)}, status=_codigo(creado))


class MiPagoVista(APIView):
    """HU-12. GET: el comprobante de quien consulta en ese viaje, para volver a verlo."""

    def get(self, request, viaje_id):
        pago = servicios.mi_pago_del_viaje(request.user, viaje_id)
        return Response({"pago": pago_a_dict(pago) if pago else None})


class PagoEnEfectivoVista(APIView):
    """HU-12. El chofer registra el efectivo sin mover créditos."""

    def post(self, request, viaje_id):
        datos = leer(PagoEfectivoEntrada, request.data)
        pago, creado = servicios.marcar_pago_en_efectivo(
            request.user, viaje_id, datos.get("estudiante"), codigo=datos.get("codigo")
        )
        return Response({"pago": pago_a_dict(pago)}, status=_codigo(creado))
