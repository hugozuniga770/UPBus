"""HU-12 · Pagar el viaje y ver el comprobante (BUS-RF-16 y BUS-RF-17)."""
from datetime import date

import pytest

from creditos import servicios as servicios_creditos
from creditos.models import Movimiento, PagoDeViaje
from rutas.models import Parada
from viajes.models import AvisoDeSubida, Viaje

pytestmark = pytest.mark.django_db


def crear_viaje(ruta, horario, chofer, **campos):
    return Viaje.objects.create(
        ruta=ruta,
        horario=horario,
        fecha=date(2026, 11, 16),
        chofer=chofer,
        estado=Viaje.Estado.EN_CURSO,
        **campos,
    )


def dar_creditos(usuario, administrador, monto, id_cliente):
    servicios_creditos.ajustar(administrador, usuario.pk, monto, "saldo de prueba", id_cliente)


def pagar(cliente, viaje, id_cliente="pago-1"):
    return cliente.post(
        f"/api/viajes/{viaje.pk}/pagos",
        {"id_cliente": id_cliente},
        format="json",
    )


# Se paga durante el viaje o al final, con el viaje ya terminado (C-47).
@pytest.mark.parametrize("estado", [Viaje.Estado.EN_CURSO, Viaje.Estado.TERMINADO])
def test_HU12_CA1_paga_el_viaje_con_5_creditos(
    cliente_de, ismael, marco, hugo, ruta_norte, horario_0640, hora, monkeypatch, estado
):
    viaje = crear_viaje(ruta_norte, horario_0640, marco)
    viaje.estado = estado
    viaje.save(update_fields=["estado"])
    dar_creditos(ismael, hugo, 10, "saldo-ismael")
    momento = hora(16, 6, 45)
    monkeypatch.setattr("creditos.servicios.ahora_local", lambda: momento)

    respuesta = pagar(cliente_de(ismael), viaje)

    assert respuesta.status_code == 201
    comprobante = respuesta.json()["pago"]
    assert comprobante["estudiante"] == {
        "id": ismael.pk,
        "nombre": "Ismael",
        "codigo": "70004",
        "correo": "ismael@upb.example",
    }
    assert comprobante["ruta"] == {"id": ruta_norte.pk, "clave": "norte", "nombre": ruta_norte.nombre}
    assert comprobante["viaje"] == viaje.pk
    assert comprobante["monto"] == 5
    assert comprobante["medio"] == "creditos"
    assert comprobante["estado"] == "pagado"
    assert comprobante["pagado_en"].startswith("2026-11-16T06:45")
    assert servicios_creditos.saldo_de(ismael) == 5
    assert servicios_creditos.saldo_de(marco) == 5
    assert Movimiento.objects.filter(cuenta=ismael, tipo="pago", monto=-5).count() == 1
    assert Movimiento.objects.filter(cuenta=marco, tipo="pago", monto=5).count() == 1


def test_HU12_CA2_sin_saldo_paga_en_efectivo(
    cliente_de, ismael, marco, ruta_norte, horario_0640
):
    viaje = crear_viaje(ruta_norte, horario_0640, marco)

    respuesta = pagar(cliente_de(ismael), viaje)

    assert respuesta.status_code == 400
    assert respuesta.json()["causa"] == "saldo insuficiente: paga en efectivo"
    assert servicios_creditos.saldo_de(ismael) == 0
    assert servicios_creditos.saldo_de(marco) == 0
    assert not PagoDeViaje.objects.exists()
    assert not Movimiento.objects.exists()


def test_HU12_CA3_un_mismo_pago_se_cobra_una_vez(
    cliente_de, ismael, marco, hugo, ruta_norte, horario_0640
):
    viaje = crear_viaje(ruta_norte, horario_0640, marco)
    dar_creditos(ismael, hugo, 10, "saldo-ismael")
    de_ismael = cliente_de(ismael)

    primera = pagar(de_ismael, viaje, "pago-sin-senal")
    reenvio = pagar(de_ismael, viaje, "pago-sin-senal")
    segundo_pago = pagar(de_ismael, viaje, "pago-otro")

    assert (primera.status_code, reenvio.status_code) == (201, 200)
    assert reenvio.json()["pago"]["id"] == primera.json()["pago"]["id"]
    assert segundo_pago.status_code == 400
    assert segundo_pago.json()["causa"] == "ya pagaste este viaje"
    assert PagoDeViaje.objects.filter(viaje=viaje).count() == 1
    assert servicios_creditos.saldo_de(ismael) == 5
    assert servicios_creditos.saldo_de(marco) == 5


def test_HU12_CA4_el_chofer_ve_los_pagos_de_su_viaje(
    cliente_de, ismael, hugo, marco, ruta_norte, horario_0640
):
    viaje = crear_viaje(ruta_norte, horario_0640, marco)
    hugo_estudiante = type(ismael).objects.create_user(
        correo="hugo.estudiante@upb.example",
        password="clave-segura-123",
        nombre="Hugo",
        rol="estudiante",
        codigo="70005",
    )
    dar_creditos(ismael, hugo, 5, "saldo-ismael")
    dar_creditos(hugo_estudiante, hugo, 5, "saldo-hugo-estudiante")
    pagar(cliente_de(ismael), viaje, "pago-ismael")
    pagar(cliente_de(hugo_estudiante), viaje, "pago-hugo")

    lista = cliente_de(marco).get(f"/api/viajes/{viaje.pk}/pagos")
    por_codigo = cliente_de(marco).get(f"/api/viajes/{viaje.pk}/pagos?buscar=70004")
    por_nombre = cliente_de(marco).get(f"/api/viajes/{viaje.pk}/pagos?buscar=Ismael")

    assert lista.status_code == 200
    assert lista.json()["total"] == 10
    assert len(lista.json()["pagos"]) == 2
    assert [p["estado"] for p in lista.json()["pagos"]] == ["pagado", "pagado"]
    assert [p["estudiante"]["codigo"] for p in por_codigo.json()["pagos"]] == ["70004"]
    assert [p["estudiante"]["nombre"] for p in por_nombre.json()["pagos"]] == ["Ismael"]


def test_HU12_CA5_el_chofer_marca_que_pago_en_efectivo(
    cliente_de, ismael, marco, ruta_norte, horario_0640
):
    viaje = crear_viaje(ruta_norte, horario_0640, marco)

    cliente = cliente_de(marco)
    url = f"/api/viajes/{viaje.pk}/pagos"
    assert cliente.post(f"{url}/efectivo", {"estudiante": ismael.pk}).status_code == 400
    parada = Parada.objects.create(ruta=ruta_norte, nombre="Sevilla", orden=1, latitud=-17, longitud=-63)
    aviso = AvisoDeSubida.objects.create(viaje=viaje, estudiante=ismael, parada=parada)
    assert [p["id"] for p in cliente.get(url).json()["pendientes"]] == [ismael.pk]
    aviso.estado = AvisoDeSubida.Estado.A_BORDO
    aviso.save(update_fields=["estado"])
    assert [p["id"] for p in cliente.get(url).json()["pendientes"]] == [ismael.pk]
    respuesta = cliente.post(
        f"/api/viajes/{viaje.pk}/pagos/efectivo",
        {"estudiante": ismael.pk},
        format="json",
    )

    assert respuesta.status_code == 201
    assert respuesta.json()["pago"]["estado"] == "pagó en efectivo"
    assert respuesta.json()["pago"]["medio"] == "efectivo"
    assert cliente.get(url).json()["pendientes"] == []
    assert not Movimiento.objects.exists()
    assert servicios_creditos.saldo_de(ismael) == 0
    assert servicios_creditos.saldo_de(marco) == 0


def test_HU12_CA6_devuelve_los_creditos_si_se_cancela_el_viaje(
    cliente_de, ismael, marco, hugo, ruta_norte, horario_0640
):
    viaje = crear_viaje(ruta_norte, horario_0640, marco)
    dar_creditos(ismael, hugo, 10, "saldo-ismael")
    pagar(cliente_de(ismael), viaje)

    respuesta = cliente_de(marco).post(f"/api/viajes/{viaje.pk}/cancelar")

    assert respuesta.status_code == 200
    viaje.refresh_from_db()
    assert viaje.estado == Viaje.Estado.CANCELADO
    assert servicios_creditos.saldo_de(ismael) == 10
    assert servicios_creditos.saldo_de(marco) == 0
    assert Movimiento.objects.filter(cuenta=ismael, tipo="pago", monto=-5).exists()
    assert Movimiento.objects.filter(cuenta=marco, tipo="pago", monto=5).exists()
    assert Movimiento.objects.filter(cuenta=ismael, tipo="devolucion", monto=5).exists()
    assert Movimiento.objects.filter(cuenta=marco, tipo="devolucion", monto=-5).exists()


# ---- Pruebas de soporte: lo que pidió la revisión del 10/12 (C-47) ----

def subir_a_bordo(viaje, estudiante, nombre="Sevilla"):
    parada = Parada.objects.create(
        ruta=viaje.ruta, nombre=nombre, orden=1, latitud=-17, longitud=-63
    )
    return AvisoDeSubida.objects.create(
        viaje=viaje, estudiante=estudiante, parada=parada, estado=AvisoDeSubida.Estado.A_BORDO
    )


@pytest.mark.parametrize("estado", [Viaje.Estado.PROGRAMADO, Viaje.Estado.CANCELADO])
def test_no_se_paga_un_viaje_programado_ni_cancelado(
    cliente_de, ismael, marco, hugo, ruta_norte, horario_0640, estado
):
    viaje = crear_viaje(ruta_norte, horario_0640, marco)
    viaje.estado = estado
    viaje.save(update_fields=["estado"])
    dar_creditos(ismael, hugo, 10, "saldo-ismael")

    respuesta = pagar(cliente_de(ismael), viaje)

    assert respuesta.status_code == 400
    assert respuesta.json()["causa"] == "el viaje no está en curso ni terminado"
    assert not PagoDeViaje.objects.exists()
    assert servicios_creditos.saldo_de(ismael) == 10


def test_el_estudiante_vuelve_a_ver_su_comprobante(
    cliente_de, ismael, marco, hugo, sebastian, ruta_norte, horario_0640
):
    viaje = crear_viaje(ruta_norte, horario_0640, marco)
    dar_creditos(ismael, hugo, 10, "saldo-ismael")
    pagado = pagar(cliente_de(ismael), viaje).json()["pago"]

    suyo = cliente_de(ismael).get(f"/api/viajes/{viaje.pk}/mi-pago")
    de_otro = cliente_de(sebastian).get(f"/api/viajes/{viaje.pk}/mi-pago")

    assert suyo.status_code == 200
    assert suyo.json()["pago"]["comprobante"] == pagado["comprobante"]
    assert suyo.json()["pago"]["comprobante"].startswith("PAGO-")
    assert suyo.json()["pago"]["estado"] == "pagado"
    assert de_otro.status_code == 200
    assert de_otro.json()["pago"] is None
    assert cliente_de(ismael).get("/api/viajes/999/mi-pago").status_code == 404


def test_el_chofer_busca_un_comprobante_por_su_id(
    cliente_de, ismael, marco, hugo, sebastian, ruta_norte, horario_0640
):
    viaje = crear_viaje(ruta_norte, horario_0640, marco)
    dar_creditos(ismael, hugo, 5, "saldo-ismael")
    dar_creditos(sebastian, hugo, 5, "saldo-sebastian")
    comprobante = pagar(cliente_de(ismael), viaje, "pago-ismael").json()["pago"]["comprobante"]
    pagar(cliente_de(sebastian), viaje, "pago-sebastian")
    url = f"/api/viajes/{viaje.pk}/pagos?buscar="

    exacto = cliente_de(marco).get(url + comprobante).json()["pagos"]
    parte = cliente_de(marco).get(url + comprobante[-6:].lower()).json()["pagos"]

    assert [p["estudiante"]["nombre"] for p in exacto] == ["Ismael"]
    assert [p["estudiante"]["nombre"] for p in parte] == ["Ismael"]
    assert exacto[0]["comprobante"] == comprobante


def test_el_chofer_marca_efectivo_por_codigo_a_quien_subio_sin_la_app(
    cliente_de, ismael, marco, ruta_norte, horario_0640
):
    viaje = crear_viaje(ruta_norte, horario_0640, marco)
    url = f"/api/viajes/{viaje.pk}/pagos/efectivo"
    cliente = cliente_de(marco)

    respuesta = cliente.post(url, {"codigo": " 70004 "}, format="json")
    otra_vez = cliente.post(url, {"codigo": "70004"}, format="json")
    sin_cuenta = cliente.post(url, {"codigo": "99999"}, format="json")
    sin_nada = cliente.post(url, {}, format="json")

    assert respuesta.status_code == 201
    assert respuesta.json()["pago"]["estudiante"]["codigo"] == "70004"
    assert respuesta.json()["pago"]["estado"] == "pagó en efectivo"
    assert otra_vez.status_code == 400
    assert otra_vez.json()["causa"] == "ese estudiante ya pagó este viaje"
    assert sin_cuenta.status_code == 404
    assert sin_cuenta.json()["causa"] == "no hay un estudiante con ese código"
    assert sin_nada.status_code == 400
    assert PagoDeViaje.objects.filter(viaje=viaje).count() == 1
    assert not Movimiento.objects.exists()


def test_el_efectivo_solo_se_marca_con_el_viaje_en_curso_o_terminado(
    cliente_de, ismael, marco, ruta_norte, horario_0640
):
    viaje = crear_viaje(ruta_norte, horario_0640, marco)
    viaje.estado = Viaje.Estado.PROGRAMADO
    viaje.save(update_fields=["estado"])

    respuesta = cliente_de(marco).post(
        f"/api/viajes/{viaje.pk}/pagos/efectivo", {"codigo": "70004"}, format="json"
    )

    assert respuesta.status_code == 400
    assert respuesta.json()["causa"] == "el viaje no está en curso ni terminado"
    assert not PagoDeViaje.objects.exists()


def test_el_estudiante_ve_los_viajes_que_le_faltan_pagar(
    cliente_de, ismael, marco, hugo, ruta_norte, horario_0640
):
    terminado = crear_viaje(ruta_norte, horario_0640, marco)
    terminado.estado = Viaje.Estado.TERMINADO
    terminado.save(update_fields=["estado"])
    subir_a_bordo(terminado, ismael)
    sin_subir = crear_viaje(ruta_norte, horario_0640, marco)
    sin_subir.estado = Viaje.Estado.TERMINADO
    sin_subir.save(update_fields=["estado"])
    cancelado = crear_viaje(ruta_norte, horario_0640, marco)
    cancelado.estado = Viaje.Estado.CANCELADO
    cancelado.save(update_fields=["estado"])
    subir_a_bordo(cancelado, ismael, "Petrol")
    dar_creditos(ismael, hugo, 10, "saldo-ismael")
    de_ismael = cliente_de(ismael)

    antes = de_ismael.get("/api/creditos").json()["por_pagar"]
    pagar(de_ismael, terminado)
    despues = de_ismael.get("/api/creditos").json()["por_pagar"]

    assert [v["id"] for v in antes] == [terminado.pk]
    assert antes[0]["ruta"]["nombre"] == ruta_norte.nombre
    assert antes[0]["horario"] == {"salida": "06:40", "sentido": "ingreso"}
    assert despues == []
    assert cliente_de(marco).get("/api/creditos").json()["por_pagar"] == []
