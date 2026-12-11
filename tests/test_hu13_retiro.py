"""HU-13 · Retirar el saldo del chofer (BUS-RF-18)."""
import pytest

from creditos import servicios
from creditos.models import Movimiento

pytestmark = pytest.mark.django_db


@pytest.fixture
def marco_con_40(marco, hugo):
    """Los pagos con créditos llegan con HU-12; aquí el saldo lo da un ajuste."""
    servicios.ajustar(hugo, marco.pk, 40, "pagos de la semana", "saldo-de-marco")
    return marco


def retirar(cliente, monto, id_cliente="retiro-1"):
    return cliente.post("/api/retiros", {"id_cliente": id_cliente, "monto": monto}, format="json")


def saldo(cliente):
    return cliente.get("/api/creditos").json()["saldo"]


def test_HU13_CA1_retira_todo_su_saldo(cliente_de, marco_con_40):
    de_marco = cliente_de(marco_con_40)

    respuesta = retirar(de_marco, 40)

    assert respuesta.status_code == 201
    assert respuesta.json()["saldo"] == 0
    assert saldo(de_marco) == 0
    retiro = Movimiento.objects.get(cuenta=marco_con_40, tipo="retiro")
    assert (retiro.monto, retiro.hecho_por) == (-40, marco_con_40)


def test_HU13_CA2_rechaza_un_retiro_mayor_al_saldo(cliente_de, marco_con_40):
    de_marco = cliente_de(marco_con_40)

    respuesta = retirar(de_marco, 50)

    assert respuesta.status_code == 400
    assert respuesta.json()["causa"] == "saldo insuficiente"
    assert saldo(de_marco) == 40
    assert not Movimiento.objects.filter(cuenta=marco_con_40, tipo="retiro").exists()


# ---- Soporte: no son criterios de la sesión 7 ----

def test_un_reenvio_del_retiro_no_retira_dos_veces(cliente_de, marco_con_40):
    de_marco = cliente_de(marco_con_40)

    primera = retirar(de_marco, 15, id_cliente="retiro-sin-senal")
    reenvio = retirar(de_marco, 15, id_cliente="retiro-sin-senal")

    assert (primera.status_code, reenvio.status_code) == (201, 200)
    assert saldo(de_marco) == 25
    assert Movimiento.objects.filter(cuenta=marco_con_40, tipo="retiro").count() == 1


def test_solo_un_chofer_retira_su_saldo(cliente_de, hugo, ismael):
    servicios.ajustar(hugo, ismael.pk, 20, "demo", "saldo-de-ismael")

    respuesta = retirar(cliente_de(ismael), 20)

    assert respuesta.status_code == 403
    assert respuesta.json()["causa"] == "solo un chofer puede retirar su saldo"
    assert saldo(cliente_de(ismael)) == 20
