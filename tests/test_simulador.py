"""Simulador de escenarios (T23). Pruebas de soporte: no son criterios de la sesión 7.

El simulador llama a los mismos servicios que la app, así que estas pruebas también
comprueban que las reglas aguantan un viaje entero. Los viajes simulados no enseñan
horas (C-28).
"""
from datetime import datetime
from io import StringIO
from pathlib import Path
from threading import Event

import pytest
from django.core.management import call_command

from comun.geo import distancia_en_metros
from comun.rechazos import Rechazo
from comun.tiempo import ZONA_HORARIA
from creditos import servicios as servicios_de_creditos
from creditos.models import Movimiento, PagoDeViaje, Recarga
from rutas import servicios as servicios_de_rutas
from rutas.models import Parada, PasoPorParada, RegistroDeRecorrido, Ruta
from viajes import simulador
from viajes.models import AvisoDeSubida, Viaje

from .conftest import CAMPOS, LA_FONTANA, PETROL, SEVILLA

REG_01 = Path(__file__).resolve().parent.parent / "rutas/datos/registros/registro-sur-0640-2026-11-25.json"


def reloj_de_prueba():
    """Avanza el tiempo simulado sin esperar: un viaje entero corre en un instante."""
    return simulador.RelojSinEsperas(datetime(2026, 11, 26, 6, 40, tzinfo=ZONA_HORARIA))


@pytest.fixture(autouse=True)
def sin_simulaciones_anteriores():
    simulador.SIMULACIONES.clear()
    yield
    simulador.SIMULACIONES.clear()


@pytest.fixture
def ruta(ruta_norte):
    """La Ruta Norte de los ejemplos, con recorrido y cuatro paradas aprobadas."""
    ruta_norte.recorrido = [list(LA_FONTANA), list(SEVILLA), list(PETROL), list(CAMPOS)]
    ruta_norte.save(update_fields=["recorrido"])
    paradas = [("La Fontana", LA_FONTANA), ("Sevilla", SEVILLA), ("Petrol", PETROL), ("Campos", CAMPOS)]
    for orden, (nombre, punto) in enumerate(paradas, start=1):
        Parada.objects.create(ruta=ruta_norte, nombre=nombre, latitud=punto[0], longitud=punto[1], orden=orden)
    return ruta_norte


@pytest.fixture
def en_el_momento(monkeypatch):
    """El panel corre la simulación en un hilo aparte; en las pruebas, en el momento y sin esperar."""
    monkeypatch.setattr(simulador, "_en_un_hilo", lambda tarea: tarea())
    monkeypatch.setattr(simulador, "crear_reloj", lambda velocidad: reloj_de_prueba())


def test_el_trayecto_avanza_de_a_poco_y_se_detiene_en_cada_parada(ruta):
    puntos = simulador.trayecto(ruta.recorrido, list(ruta.paradas.all()))

    detenciones = list(dict.fromkeys(p.parada for p in puntos if p.parada))
    assert detenciones == ["La Fontana", "Sevilla", "Petrol", "Campos"]
    pasos = [distancia_en_metros(a.punto, b.punto) for a, b in zip(puntos, puntos[1:])]
    assert max(pasos) <= simulador.PASO_M + 0.5
    assert all(a.segundos <= b.segundos for a, b in zip(puntos, puntos[1:]))
    en_sevilla = [p.segundos for p in puntos if p.parada == "Sevilla"]
    assert en_sevilla[-1] - en_sevilla[0] == simulador.ESPERA_EN_PARADA_S


def test_el_bus_recorre_la_ruta_y_el_viaje_termina(ruta):
    resumen = simulador.correr("recorrido", ruta.clave, reloj=reloj_de_prueba())

    viaje = Viaje.objects.get(pk=resumen["viaje"])
    assert viaje.simulado
    assert viaje.estado == "terminado"
    assert viaje.posiciones.count() == resumen["posiciones"] > 0
    assert sorted(viaje.paradas_registradas.values_list("nombre", flat=True)) == ["Campos", "La Fontana", "Petrol", "Sevilla"]


def test_un_viaje_simulado_no_ensena_horas(ruta):
    simulador.correr("recorrido", ruta.clave, reloj=reloj_de_prueba())

    assert not PasoPorParada.objects.exists()


def test_el_estudiante_que_no_sube_queda_no_se_presento(ruta):
    resumen = simulador.correr("no_se_presenta", ruta.clave, reloj=reloj_de_prueba())

    aviso = AvisoDeSubida.objects.get(viaje_id=resumen["viaje"])
    assert aviso.parada.nombre == "Sevilla"
    assert aviso.estado == "no_se_presento"
    assert aviso.ubicacion_en is None
    assert resumen["ubicaciones_compartidas"] > 0
    assert any("no se presentó" in nota for nota in resumen["notas"])


def test_el_estudiante_toca_he_subido_cuando_llega_el_bus(ruta):
    resumen = simulador.correr("he_subido", ruta.clave, reloj=reloj_de_prueba())

    aviso = AvisoDeSubida.objects.get(viaje_id=resumen["viaje"])
    assert aviso.parada.nombre == "Sevilla"
    assert aviso.estado == "a_bordo"
    assert aviso.ubicacion_en is None  # al subir deja de compartir su ubicación
    assert "Estudiante de la simulación tocó «He subido» en Sevilla" in resumen["notas"]
    assert not any("no se presentó" in nota for nota in resumen["notas"])


def test_el_estudiante_sube_sin_tocar_nada_y_la_app_lo_detecta(ruta, monkeypatch):
    """HU10-CA5: su ubicación va con el bus, así que queda A bordo sin que nadie toque nada."""
    def nadie_toca_nada(*args, **kwargs):
        raise AssertionError("en este escenario nadie toca «He subido» ni «Subió»")

    monkeypatch.setattr(simulador.servicios, "marcar_a_bordo", nadie_toca_nada)

    resumen = simulador.correr("abordaje_automatico", ruta.clave, reloj=reloj_de_prueba())

    aviso = AvisoDeSubida.objects.get(viaje_id=resumen["viaje"])
    assert aviso.parada.nombre == "Sevilla"
    assert aviso.estado == "a_bordo"
    assert aviso.ubicacion_en is None
    notas = resumen["notas"]
    subio = notas.index("Estudiante de la simulación sube al bus en Sevilla sin tocar nada")
    detectado = notas.index("La app detectó que Estudiante de la simulación subió: a bordo")
    en_petrol = notas.index("El bus está en Petrol")
    assert subio < detectado < en_petrol  # lo detecta antes de la parada siguiente


def test_el_estudiante_sube_y_paga_desde_la_app(ruta):
    """HU-12 en el simulador: ya a bordo paga 5 créditos y el chofer ve su comprobante."""
    resumen = simulador.correr("pago", ruta.clave, reloj=reloj_de_prueba())

    pago = PagoDeViaje.objects.get(viaje_id=resumen["viaje"])
    assert pago.estudiante.nombre == "Estudiante de la simulación"
    assert (pago.medio, pago.monto) == (PagoDeViaje.Medio.CREDITOS, 5)
    comprobante = Movimiento.objects.get(
        cuenta=pago.estudiante, viaje_id=resumen["viaje"], tipo=Movimiento.Tipo.PAGO
    ).comprobante
    notas = resumen["notas"]
    detectado = notas.index("La app detectó que Estudiante de la simulación subió: a bordo")
    pagado = notas.index(f"Estudiante de la simulación pagó 5 créditos desde la app: comprobante {comprobante}")
    assert detectado < pagado
    assert "Chofer de la simulación ve 1 comprobante del viaje: 5 créditos" in notas
    assert servicios_de_creditos.saldo_de(pago.viaje.chofer) == 5


def test_si_no_le_alcanza_el_saldo_pide_una_recarga_y_otro_administrador_la_aprueba(ruta):
    resumen = simulador.correr("pago", ruta.clave, reloj=reloj_de_prueba())

    recarga = Recarga.objects.get(estudiante__correo=simulador.ESTUDIANTE_DE_LA_SIMULACION[0])
    assert (recarga.estado, recarga.monto) == (Recarga.Estado.APROBADA, 5)
    assert recarga.revisada_por.nombre == "Administrador de la simulación"
    assert not recarga.revisada_por.has_usable_password()  # nadie entra con esa cuenta
    notas = resumen["notas"]
    recargo = notas.index(
        "Estudiante de la simulación recargó 5 créditos: los aprobó Administrador de la simulación"
    )
    assert recargo < notas.index("La app detectó que Estudiante de la simulación subió: a bordo")
    assert servicios_de_creditos.saldo_de(recarga.estudiante) == 0  # recargó 5 y pagó 5


def test_con_saldo_suficiente_paga_sin_recargar(ruta, hugo):
    estudiante = simulador._cuenta_de_la_simulacion(*simulador.ESTUDIANTE_DE_LA_SIMULACION, "estudiante")
    servicios_de_creditos.ajustar(hugo, estudiante.pk, 10, "créditos de prueba", "ajuste-de-prueba")

    resumen = simulador.correr("pago", ruta.clave, reloj=reloj_de_prueba())

    assert not Recarga.objects.exists()
    assert not any("recargó" in nota for nota in resumen["notas"])
    assert servicios_de_creditos.saldo_de(estudiante) == 5

def test_en_la_ruta_sur_grabada_la_app_detecta_que_subio(sebastian):
    call_command("cargar_rutas", stdout=StringIO())
    call_command("importar_registro", str(REG_01), "--usuario", "70002", stdout=StringIO())

    resumen = simulador.correr("abordaje_automatico", "sur", reloj=reloj_de_prueba())

    aviso = AvisoDeSubida.objects.get(viaje_id=resumen["viaje"])
    assert aviso.estado == "a_bordo"
    assert "La app detectó que Estudiante de la simulación subió: a bordo" in resumen["notas"]


@pytest.mark.parametrize("escenario", ["he_subido", "abordaje_automatico", "pago"])
def test_para_subir_elige_una_parada_antes_de_la_ultima(ruta, escenario):
    with pytest.raises(Rechazo, match="elige una parada antes de la última: el estudiante sube y sigue en el bus"):
        simulador.correr(escenario, ruta.clave, reloj=reloj_de_prueba(), parada="Campos")

    assert not Viaje.objects.exists()


def test_rechaza_una_ruta_sin_recorrido(ruta_norte):
    with pytest.raises(Rechazo, match="la ruta no tiene recorrido: grábala con el modo registro"):
        simulador.correr("recorrido", ruta_norte.clave, reloj=reloj_de_prueba())

    assert not Viaje.objects.exists()


def test_al_detenerla_el_viaje_simulado_termina(ruta):
    detener = Event()
    detener.set()

    resumen = simulador.correr("recorrido", ruta.clave, reloj=reloj_de_prueba(), detener=detener)

    assert resumen["detenida"]
    assert Viaje.objects.get(pk=resumen["viaje"]).estado == "terminado"


def test_el_comando_simula_la_ruta_sur_grabada_sin_cambiar_sus_horas(cliente_de, sebastian):
    call_command("cargar_rutas", stdout=StringIO())
    call_command("importar_registro", str(REG_01), "--usuario", "70002", stdout=StringIO())
    ruta_sur = Ruta.objects.get(clave="sur")

    def horas():
        respuesta = cliente_de(sebastian).get(f"/api/rutas/{ruta_sur.pk}")
        return [p["hora_aproximada"] for p in respuesta.json()["ruta"]["paradas"]]

    antes = horas()
    salida = StringIO()
    call_command("simular", "no_se_presenta", "--ruta", "sur", "--sin-esperar", stdout=salida)

    assert "no se presentó" in salida.getvalue()
    viaje = Viaje.objects.get(simulado=True)
    assert viaje.estado == "terminado"
    assert viaje.paradas_registradas.count() == ruta_sur.paradas.count() == 9
    assert horas() == antes


def test_el_administrador_corre_un_escenario_desde_el_panel(cliente_de, hugo, ruta, en_el_momento):
    respuesta = cliente_de(hugo).post(
        "/api/simulaciones", {"escenario": "recorrido", "ruta": ruta.pk, "velocidad": 10}, format="json"
    )

    assert respuesta.status_code == 202
    panel = cliente_de(hugo).get("/api/simulaciones").json()
    assert [e["clave"] for e in panel["escenarios"]] == [
        "recorrido", "no_se_presenta", "he_subido", "abordaje_automatico", "pago"
    ]
    simulacion = panel["simulaciones"][0]
    assert simulacion["estado"] == "terminada"
    assert Viaje.objects.get(pk=simulacion["viaje"]).simulado


def test_solo_el_administrador_usa_el_panel(cliente_de, ismael, ruta):
    respuesta = cliente_de(ismael).post(
        "/api/simulaciones", {"escenario": "recorrido", "ruta": ruta.pk}, format="json"
    )

    assert respuesta.status_code == 403
    assert respuesta.json() == {"causa": "solo el administrador puede hacer esto"}
    assert cliente_de(ismael).get("/api/simulaciones").status_code == 403


def test_el_panel_rechaza_una_ruta_sin_recorrido(cliente_de, hugo, ruta_norte, en_el_momento):
    respuesta = cliente_de(hugo).post(
        "/api/simulaciones", {"escenario": "recorrido", "ruta": ruta_norte.pk}, format="json"
    )

    assert respuesta.status_code == 400
    assert respuesta.json() == {"causa": "la ruta no tiene recorrido: grábala con el modo registro"}
    assert not Viaje.objects.exists()


def test_el_panel_carga_el_recorrido_grabado_si_la_ruta_no_lo_tiene(cliente_de, hugo, monkeypatch):
    """C-37: en una base nueva la demo funciona sin correr importar_registro a mano."""
    monkeypatch.setattr(simulador, "_en_un_hilo", lambda tarea: None)  # basta con ver cómo arranca
    call_command("cargar_rutas", stdout=StringIO())
    ruta_sur = Ruta.objects.get(clave="sur")
    datos = {"escenario": "recorrido", "ruta": ruta_sur.pk}

    primera = cliente_de(hugo).post("/api/simulaciones", datos, format="json")
    simulador.SIMULACIONES[primera.json()["simulacion"]["id"]].detener.set()
    segunda = cliente_de(hugo).post("/api/simulaciones", datos, format="json")

    assert primera.status_code == segunda.status_code == 202
    assert primera.json()["simulacion"]["notas"] == [
        "Se cargó el recorrido grabado registro-sur-0640-2026-11-25.json: 9 paradas nuevas"
    ]
    assert segunda.json()["simulacion"]["notas"] == []  # la segunda vez ya lo tiene
    ruta_sur.refresh_from_db()
    assert ruta_sur.recorrido == servicios_de_rutas.recorrido_por_las_calles_guardado("sur")  # C-44
    assert ruta_sur.paradas.filter(estado=Parada.Estado.APROBADA).count() == 9
    assert RegistroDeRecorrido.objects.get(ruta=ruta_sur).usuario == hugo


def test_el_panel_detiene_la_simulacion_y_no_deja_correr_dos(cliente_de, hugo, ruta, monkeypatch):
    monkeypatch.setattr(simulador, "_en_un_hilo", lambda tarea: None)  # queda en curso
    datos = {"escenario": "recorrido", "ruta": ruta.pk}
    simulacion_id = cliente_de(hugo).post("/api/simulaciones", datos, format="json").json()["simulacion"]["id"]

    segunda = cliente_de(hugo).post("/api/simulaciones", datos, format="json")
    respuesta = cliente_de(hugo).post(f"/api/simulaciones/{simulacion_id}/detener")

    assert segunda.status_code == 400
    assert segunda.json() == {"causa": "ya hay una simulación en curso: detenla primero"}
    assert respuesta.status_code == 200
    assert simulador.SIMULACIONES[simulacion_id].detener.is_set()
