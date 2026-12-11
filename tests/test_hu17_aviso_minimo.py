"""HU-17 · Confirmados del viaje y aviso de mínimo de pasajeros."""
from datetime import date

import pytest

from cuentas.models import Usuario
from rutas.models import Parada
from viajes.models import AvisoDeSubida, Viaje

from .conftest import SEVILLA

pytestmark = pytest.mark.django_db


@pytest.fixture
def sevilla(ruta_norte):
    return Parada.objects.create(
        ruta=ruta_norte, nombre="Sevilla", latitud=SEVILLA[0], longitud=SEVILLA[1], orden=1
    )


def _crear_estudiantes(cantidad):
    return [
        Usuario.objects.create_user(
            correo=f"est{i}@upb.edu",
            nombre=f"Estudiante {i}",
            rol="estudiante",
            password="pass",
        )
        for i in range(cantidad)
    ]


def test_HU17_CA1_avisa_si_faltan_estudiantes_30_minutos_antes(
    cliente_de, hugo, marco, ruta_norte, horario_0640, sevilla, hora
):
    viaje = Viaje.objects.create(
        ruta=ruta_norte,
        horario=horario_0640,
        fecha=date(2026, 11, 16),
        chofer=marco,
        estado="programado",
    )
    for est in _crear_estudiantes(5):
        AvisoDeSubida.objects.create(viaje=viaje, estudiante=est, parada=sevilla, estado="confirmado")

    momento_30_min_antes = hora(16, 6, 10)
    resp = cliente_de(hugo).get(
        f"/api/viajes/{viaje.pk}/confirmados",
        {"ahora": momento_30_min_antes.isoformat()},
    )

    assert resp.status_code == 200
    datos = resp.json()
    assert datos["total_confirmados"] == 5
    assert datos["minimo_requerido"] == 15
    assert datos["aviso_minimo"] is not None
    assert "15" in datos["aviso_minimo"]
    viaje.refresh_from_db()
    assert viaje.estado == "programado"


def test_HU17_CA2_no_avisa_con_15_confirmados(
    cliente_de, hugo, marco, ruta_norte, horario_0640, sevilla, hora
):
    viaje = Viaje.objects.create(
        ruta=ruta_norte,
        horario=horario_0640,
        fecha=date(2026, 11, 16),
        chofer=marco,
        estado="programado",
    )
    for est in _crear_estudiantes(15):
        AvisoDeSubida.objects.create(viaje=viaje, estudiante=est, parada=sevilla, estado="confirmado")

    momento_30_min_antes = hora(16, 6, 10)
    resp = cliente_de(hugo).get(
        f"/api/viajes/{viaje.pk}/confirmados",
        {"ahora": momento_30_min_antes.isoformat()},
    )

    assert resp.status_code == 200
    datos = resp.json()
    assert datos["total_confirmados"] == 15
    assert datos["aviso_minimo"] is None


def test_HU17_CA3_el_chofer_ve_cuantos_confirmaron(
    cliente_de, ismael, marco, ruta_norte, horario_0640, sevilla
):
    viaje = Viaje.objects.create(
        ruta=ruta_norte,
        horario=horario_0640,
        fecha=date(2026, 11, 16),
        chofer=marco,
        estado="programado",
    )
    AvisoDeSubida.objects.create(viaje=viaje, estudiante=ismael, parada=sevilla, estado="confirmado")

    resp = cliente_de(marco).get(f"/api/viajes/{viaje.pk}/confirmados")

    assert resp.status_code == 200
    datos = resp.json()
    assert datos["total_confirmados"] == 1
    assert datos["confirmados"][0]["estudiante"]["id"] == ismael.pk
    assert datos["confirmados"][0]["parada"]["id"] == sevilla.pk


def test_HU17_CA4_rechaza_ver_los_confirmados_de_un_viaje_ajeno(
    cliente_de, hugo, ruta_norte, horario_0640
):
    otro_chofer = Usuario.objects.create_user(
        correo="otro@upb.edu", nombre="Otro Chofer", rol="chofer", password="pass"
    )
    viaje_ajeno = Viaje.objects.create(
        ruta=ruta_norte,
        horario=horario_0640,
        fecha=date(2026, 11, 16),
        chofer=hugo,
        estado="programado",
    )

    resp = cliente_de(otro_chofer).get(f"/api/viajes/{viaje_ajeno.pk}/confirmados")

    assert resp.status_code == 403
    assert resp.json()["causa"] == "este viaje no es tuyo"
