"""HU-11 · Recargar créditos y ajustes del administrador (BUS-RF-15, C-29)."""
import pytest

from creditos.models import Movimiento, Recarga

pytestmark = pytest.mark.django_db


def pedir_recarga(cliente, monto, id_cliente="recarga-1"):
    return cliente.post("/api/recargas", {"id_cliente": id_cliente, "monto": monto}, format="json")


def ajustar(cliente, cuenta, monto, motivo, id_cliente):
    return cliente.post(
        "/api/ajustes",
        {"id_cliente": id_cliente, "cuenta": cuenta.pk, "monto": monto, "motivo": motivo},
        format="json",
    )


def saldo(cliente):
    return cliente.get("/api/creditos").json()["saldo"]


def test_HU11_CA1_la_recarga_aprobada_suma_creditos(cliente_de, ismael, hugo):
    de_ismael = cliente_de(ismael)
    assert saldo(de_ismael) == 0

    pedida = pedir_recarga(de_ismael, 20)

    assert pedida.status_code == 201
    recarga = pedida.json()["recarga"]
    assert recarga["estado"] == "pendiente"
    assert saldo(de_ismael) == 0
    assert not Movimiento.objects.filter(cuenta=ismael).exists()

    aprobada = cliente_de(hugo).post(f"/api/recargas/{recarga['id']}/aprobar")

    assert aprobada.status_code == 200
    assert aprobada.json()["recarga"]["estado"] == "aprobada"
    assert saldo(de_ismael) == 20
    movimiento = Movimiento.objects.get(cuenta=ismael)
    assert (movimiento.tipo, movimiento.monto, movimiento.hecho_por) == ("recarga", 20, hugo)


def test_HU11_CA2_rechaza_un_monto_que_no_es_multiplo_de_5(cliente_de, ismael):
    respuesta = pedir_recarga(cliente_de(ismael), 12)

    assert respuesta.status_code == 400
    assert respuesta.json()["causa"] == "el monto debe ser múltiplo de 5"
    assert not Recarga.objects.exists()
    assert not Movimiento.objects.exists()


def test_HU11_CA3_acepta_el_minimo_de_5(cliente_de, ismael):
    respuesta = pedir_recarga(cliente_de(ismael), 5)

    assert respuesta.status_code == 201
    assert respuesta.json()["recarga"]["estado"] == "pendiente"
    assert Recarga.objects.get().monto == 5


def test_HU11_CA4_solo_el_administrador_aprueba(cliente_de, ismael):
    de_ismael = cliente_de(ismael)
    recarga = pedir_recarga(de_ismael, 20).json()["recarga"]

    respuesta = de_ismael.post(f"/api/recargas/{recarga['id']}/aprobar")

    assert respuesta.status_code == 403
    assert respuesta.json()["causa"] == "solo el administrador puede hacer esto"
    assert Recarga.objects.get(pk=recarga["id"]).estado == "pendiente"
    assert saldo(de_ismael) == 0


def test_HU11_CA5_el_administrador_da_y_quita_creditos(cliente_de, hugo, ismael):
    de_hugo = cliente_de(hugo)

    assert ajustar(de_hugo, ismael, 50, "demo", "ajuste-1").status_code == 201
    assert ajustar(de_hugo, ismael, -10, "recarga de más", "ajuste-2").status_code == 201

    assert saldo(cliente_de(ismael)) == 40
    ajustes = list(
        Movimiento.objects.filter(cuenta=ismael)
        .order_by("pk")
        .values_list("tipo", "monto", "motivo", "hecho_por")
    )
    assert ajustes == [("ajuste", 50, "demo", hugo.pk), ("ajuste", -10, "recarga de más", hugo.pk)]

    rechazo = ajustar(de_hugo, ismael, -50, "recarga de más", "ajuste-3")

    assert rechazo.status_code == 400
    assert rechazo.json()["causa"] == "saldo insuficiente"
    assert saldo(cliente_de(ismael)) == 40
    assert Movimiento.objects.filter(cuenta=ismael).count() == 2


# ---- Soporte: no son criterios de la sesión 7 ----

def test_un_reenvio_de_la_recarga_no_la_duplica(cliente_de, ismael):
    de_ismael = cliente_de(ismael)

    primera = pedir_recarga(de_ismael, 20, id_cliente="recarga-sin-senal")
    reenvio = pedir_recarga(de_ismael, 20, id_cliente="recarga-sin-senal")

    assert (primera.status_code, reenvio.status_code) == (201, 200)
    assert reenvio.json()["recarga"]["id"] == primera.json()["recarga"]["id"]
    assert Recarga.objects.count() == 1


def test_el_administrador_ve_y_rechaza_una_recarga_pendiente(cliente_de, ismael, hugo):
    recarga = pedir_recarga(cliente_de(ismael), 20).json()["recarga"]
    de_hugo = cliente_de(hugo)

    pendientes = de_hugo.get("/api/recargas").json()["recargas"]
    rechazada = de_hugo.post(f"/api/recargas/{recarga['id']}/rechazar")
    otra_vez = de_hugo.post(f"/api/recargas/{recarga['id']}/aprobar")

    assert [(r["id"], r["estudiante"]["nombre"], r["monto"]) for r in pendientes] == [(recarga["id"], "Ismael", 20)]
    assert rechazada.status_code == 200
    assert rechazada.json()["recarga"]["estado"] == "rechazada"
    assert otra_vez.status_code == 400
    assert otra_vez.json()["causa"] == "la recarga ya no está pendiente"
    assert de_hugo.get("/api/recargas").json()["recargas"] == []
    assert saldo(cliente_de(ismael)) == 0


def test_un_chofer_no_pide_recargas_ni_un_ajuste_va_sin_motivo(cliente_de, marco, hugo, ismael):
    recarga = pedir_recarga(cliente_de(marco), 20)
    sin_motivo = ajustar(cliente_de(hugo), ismael, 10, "  ", "ajuste-sin-motivo")

    assert recarga.status_code == 403
    assert recarga.json()["causa"] == "solo un estudiante puede recargar créditos"
    assert sin_motivo.status_code == 400
    assert sin_motivo.json()["causa"] == "escribe el motivo del ajuste"
    assert not Recarga.objects.exists()
    assert not Movimiento.objects.exists()


# ---- C-46: la recarga de un administrador la revisa otro administrador ----

def test_un_administrador_no_aprueba_ni_rechaza_su_propia_recarga(cliente_de, hugo, sebastian):
    de_hugo = cliente_de(hugo)
    recarga = pedir_recarga(de_hugo, 20).json()["recarga"]

    aprobada_por_el = de_hugo.post(f"/api/recargas/{recarga['id']}/aprobar")
    rechazada_por_el = de_hugo.post(f"/api/recargas/{recarga['id']}/rechazar")

    assert (aprobada_por_el.status_code, rechazada_por_el.status_code) == (403, 403)
    assert aprobada_por_el.json()["causa"] == "tu recarga la revisa otro administrador"
    assert Recarga.objects.get().estado == "pendiente"
    assert saldo(de_hugo) == 0

    aprobada = cliente_de(sebastian).post(f"/api/recargas/{recarga['id']}/aprobar")

    assert aprobada.status_code == 200
    assert saldo(de_hugo) == 20
    assert Movimiento.objects.get().hecho_por == sebastian


def test_un_administrador_no_ajusta_sus_propios_creditos(cliente_de, hugo, sebastian):
    propio = ajustar(cliente_de(hugo), hugo, 50, "demo", "ajuste-propio")

    assert propio.status_code == 403
    assert propio.json()["causa"] == "tus créditos los ajusta otro administrador"
    assert not Movimiento.objects.exists()

    assert ajustar(cliente_de(sebastian), hugo, 50, "demo", "ajuste-de-otro").status_code == 201
    assert saldo(cliente_de(hugo)) == 50
