"""HU-16 · Modificación de rutas y aprobación de cambios (C-32, P-25)."""
from datetime import time

import pytest

from rutas.models import CambioDeRuta

from .conftest import PETROL, SEVILLA, punto_a

pytestmark = pytest.mark.django_db


def test_HU16_CA1_todo_cambio_queda_pendiente(cliente_de, marco, ruta_norte):
    recorrido_original = list(ruta_norte.recorrido)
    nuevo_recorrido = [list(SEVILLA), list(PETROL), list(punto_a(PETROL, metros_al_este=300))]

    resp = cliente_de(marco).post(
        f"/api/rutas/{ruta_norte.pk}/cambios",
        {"nombre": "Ruta Norte Express", "recorrido": nuevo_recorrido},
        format="json",
    )

    assert resp.status_code in (200, 201)
    cambio = CambioDeRuta.objects.get(ruta=ruta_norte)
    assert cambio.estado == CambioDeRuta.Estado.PENDIENTE
    ruta_norte.refresh_from_db()
    assert ruta_norte.nombre == "Ruta Norte"
    assert ruta_norte.recorrido == recorrido_original


def test_HU16_CA2_el_administrador_aprueba_el_cambio(cliente_de, marco, hugo, ruta_norte):
    nuevo_recorrido = [list(SEVILLA), list(PETROL), list(punto_a(PETROL, metros_al_este=300))]
    creado = cliente_de(marco).post(
        f"/api/rutas/{ruta_norte.pk}/cambios",
        {"nombre": "Ruta Norte Aprobada", "recorrido": nuevo_recorrido},
        format="json",
    ).json()
    cambio_id = creado["cambio"]["id"]

    resp = cliente_de(hugo).post(f"/api/cambios-ruta/{cambio_id}/aprobar")

    assert resp.status_code == 200
    assert CambioDeRuta.objects.get(pk=cambio_id).estado == CambioDeRuta.Estado.APROBADO
    ruta_norte.refresh_from_db()
    assert ruta_norte.nombre == "Ruta Norte Aprobada"
    assert ruta_norte.recorrido == nuevo_recorrido
    assert cliente_de(marco).get(f"/api/rutas/{ruta_norte.pk}").json()["ruta"]["nombre"] == "Ruta Norte Aprobada"


def test_HU16_CA3_el_chofer_no_cambia_la_hora_de_llegada(cliente_de, marco, ruta_norte, horario_0640):
    resp = cliente_de(marco).post(
        f"/api/rutas/{ruta_norte.pk}/cambios",
        {"horario": horario_0640.pk, "llegada_limite": "07:15"},
        format="json",
    )

    assert resp.status_code == 400
    assert resp.json()["causa"] == "no puedes cambiar la hora de llegada a la U"
    assert CambioDeRuta.objects.filter(ruta=ruta_norte).count() == 0
    horario_0640.refresh_from_db()
    assert horario_0640.llegada_limite != time(7, 15)


def test_HU16_CA4_un_estudiante_no_modifica_rutas(cliente_de, ismael, ruta_norte):
    nombre_original = ruta_norte.nombre
    resp = cliente_de(ismael).post(
        f"/api/rutas/{ruta_norte.pk}/cambios",
        {"nombre": "Cambio Prohibido"},
        format="json",
    )

    assert resp.status_code == 403
    assert resp.json()["causa"] == "solo un chofer o un administrador puede modificar una ruta"
    ruta_norte.refresh_from_db()
    assert ruta_norte.nombre == nombre_original
    assert CambioDeRuta.objects.filter(ruta=ruta_norte).count() == 0

# ---- Pruebas de soporte (no son criterios) ----


def test_el_administrador_cambia_la_hora_de_llegada_a_la_u(cliente_de, hugo, ruta_norte, horario_0640):
    resp = cliente_de(hugo).post(
        f"/api/rutas/{ruta_norte.pk}/cambios",
        {"horario": horario_0640.pk, "llegada_limite": "07:15"},
        format="json",
    )

    assert resp.status_code == 201
    assert resp.json()["cambio"]["llegada_limite"] == "07:15"
    assert resp.json()["cambio"]["estado"] == "aprobado"
    horario_0640.refresh_from_db()
    assert horario_0640.llegada_limite == time(7, 15)


def test_solo_un_administrador_revisa_un_cambio_de_ruta(cliente_de, marco, ruta_norte):
    de_marco = cliente_de(marco)
    cambio = de_marco.post(
        f"/api/rutas/{ruta_norte.pk}/cambios", {"nombre": "Ruta Norte B"}, format="json"
    ).json()["cambio"]

    aprobado = de_marco.post(f"/api/cambios-ruta/{cambio['id']}/aprobar")

    assert aprobado.status_code == 403
    assert aprobado.json()["causa"] == "solo un administrador puede aprobar o rechazar un cambio de ruta"
    assert CambioDeRuta.objects.get().estado == CambioDeRuta.Estado.PENDIENTE
