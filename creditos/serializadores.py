"""Formato de entrada y salida de los créditos."""
from rest_framework import serializers

from comun.tiempo import a_hora_local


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
