"""Formato de entrada y salida de los créditos."""
from rest_framework import serializers

from comun.tiempo import a_hora_local

from .models import Movimiento


class RecargaEntrada(serializers.Serializer):
    id_cliente = serializers.CharField(max_length=64)
    monto = serializers.IntegerField()


class AjusteEntrada(serializers.Serializer):
    id_cliente = serializers.CharField(max_length=64)
    cuenta = serializers.IntegerField()
    monto = serializers.IntegerField()
    motivo = serializers.CharField(max_length=200, allow_blank=True)


class RetiroEntrada(serializers.Serializer):
    id_cliente = serializers.CharField(max_length=64)
    monto = serializers.IntegerField()


class PagoEntrada(serializers.Serializer):
    id_cliente = serializers.CharField(max_length=64)


class PagoEfectivoEntrada(serializers.Serializer):
    """Un pasajero de la lista (`estudiante`) o, si subió sin la app, su `codigo` (C-47)."""

    estudiante = serializers.IntegerField(required=False)
    codigo = serializers.CharField(max_length=20, required=False)

    def validate(self, datos):
        if ("estudiante" in datos) == ("codigo" in datos):
            raise serializers.ValidationError({"estudiante": "indica el estudiante o su código"})
        return datos


def _hora(momento):
    return a_hora_local(momento).isoformat() if momento else None


def persona_a_dict(usuario):
    if usuario is None:
        return None
    return {"id": usuario.pk, "nombre": usuario.nombre, "codigo": usuario.codigo}


def recarga_a_dict(recarga):
    return {
        "id": recarga.pk,
        "monto": recarga.monto,
        "estado": recarga.estado,
        "estudiante": persona_a_dict(recarga.estudiante),
        "pedida_en": _hora(recarga.pedida_en),
        "revisada_por": persona_a_dict(recarga.revisada_por),
        "revisada_en": _hora(recarga.revisada_en),
    }


def movimiento_a_dict(movimiento):
    return {
        "id": movimiento.pk,
        "tipo": movimiento.tipo,
        "monto": movimiento.monto,
        "motivo": movimiento.motivo,
        "hecho_por": persona_a_dict(movimiento.hecho_por),
        "creado_en": _hora(movimiento.creado_en),
    }


def pago_a_dict(pago):
    estado = "pagó en efectivo" if pago.medio == "efectivo" else "pagado"
    viaje = pago.viaje
    return {
        "id": pago.pk,
        "comprobante": (
            Movimiento.objects.filter(cuenta=pago.estudiante, viaje=viaje, tipo="pago")
            .values_list("comprobante", flat=True)
            .first()
        ),
        "estudiante": {
            "id": pago.estudiante_id,
            "nombre": pago.estudiante.nombre,
            "codigo": pago.estudiante.codigo,
            "correo": pago.estudiante.correo,
        },
        "ruta": {
            "id": viaje.ruta_id,
            "clave": viaje.ruta.clave,
            "nombre": viaje.ruta.nombre,
        },
        "viaje": viaje.pk,
        "fecha": viaje.fecha.isoformat(),
        "hora": _hora(pago.pagado_en),
        "monto": pago.monto,
        "medio": pago.medio,
        "estado": estado,
        "id_cliente": pago.id_cliente,
        "pagado_en": _hora(pago.pagado_en),
        "marcado_por": persona_a_dict(pago.marcado_por),
    }


def viaje_por_pagar_a_dict(viaje):
    return {
        "id": viaje.pk,
        "ruta": {"id": viaje.ruta_id, "clave": viaje.ruta.clave, "nombre": viaje.ruta.nombre},
        "fecha": viaje.fecha.isoformat(),
        "horario": {"salida": viaje.horario.salida.strftime("%H:%M"), "sentido": viaje.horario.sentido},
        "estado": viaje.estado,
    }
