"""Recorrido por las calles (C-44). Pruebas de soporte: no son criterios de la sesión 7.

OSRM no se consulta de verdad: un OSRM falso responde con calles inventadas y guarda
lo que se le pidió.
"""
import json
from io import StringIO
from urllib.parse import parse_qs, urlsplit as urlparse

import pytest
from django.core.management import call_command

from comun.geo import distancia_en_metros
from comun.rechazos import Rechazo
from rutas import calles, servicios
from rutas.models import Ruta

from .test_simulador import REG_01

MAKRO_PARQUE = (-17.763493, -63.147689)
CAMPUS_UPB = (-17.819393, -63.234364)


def posicion(lat, lng, segundo, precision_m=40):
    return {"latitud": lat, "longitud": lng, "precision_m": precision_m,
            "tomado_en": f"2026-11-25T11:{segundo // 60:02d}:{segundo % 60:02d}.000Z"}


class OsrmFalso:
    """`match` devuelve una calle por trozo que pasa por cada posición; `route`, la recta con
    un punto intermedio, para que se note que el tramo vino de OSRM."""

    def __init__(self, matchings_por_trozo=1, codigo="Ok"):
        self.pedidos = []
        self.matchings_por_trozo = matchings_por_trozo
        self.codigo = codigo

    def __call__(self, url):
        self.pedidos.append(url)
        if self.codigo != "Ok":
            return {"code": self.codigo, "message": "sin calles cerca"}
        partes = urlparse(url)
        servicio = partes.path.split("/")[1]
        puntos = [tuple(map(float, par.split(","))) for par in partes.path.split("/")[-1].split(";")]
        if servicio == "route":
            (lng_a, lat_a), (lng_b, lat_b) = puntos
            medio = [(lng_a + lng_b) / 2 + 0.0001, (lat_a + lat_b) / 2]
            return {"code": "Ok", "routes": [{"geometry": {"coordinates": [[lng_a, lat_a], medio, [lng_b, lat_b]]}}]}
        corte = len(puntos) // self.matchings_por_trozo
        trozos = [puntos[i:i + corte] for i in range(0, len(puntos), corte)] if corte else [puntos]
        return {"code": "Ok", "matchings": [{"geometry": {"coordinates": [list(p) for p in t]}} for t in trozos]}

    def servicios(self):
        return [urlparse(url).path.split("/")[1] for url in self.pedidos]


def test_pega_las_posiciones_a_las_calles_y_llega_hasta_las_paradas_de_las_puntas():
    posiciones = [posicion(-17.7988, -63.1700 - i * 0.001, i * 10) for i in range(10)]
    osrm = OsrmFalso()

    puntos = calles.recorrido_por_las_calles(posiciones, MAKRO_PARQUE, CAMPUS_UPB, pedir=osrm)

    assert osrm.servicios() == ["match", "route", "route"]
    assert distancia_en_metros(puntos[0], MAKRO_PARQUE) < 1
    assert distancia_en_metros(puntos[-1], CAMPUS_UPB) < 1
    consulta = parse_qs(urlparse(osrm.pedidos[0]).query)
    assert consulta["gaps"] == ["ignore"] and consulta["geometries"] == ["geojson"]
    assert urlparse(osrm.pedidos[0]).path.endswith("-63.170000,-17.798800;-63.171000,-17.798800;"
                                                   "-63.172000,-17.798800;-63.173000,-17.798800;"
                                                   "-63.174000,-17.798800;-63.175000,-17.798800;"
                                                   "-63.176000,-17.798800;-63.177000,-17.798800;"
                                                   "-63.178000,-17.798800;-63.179000,-17.798800")
    assert all(len({tuple(a), tuple(b)}) == 2 for a, b in zip(puntos, puntos[1:]))  # sin puntos repetidos


def test_la_precision_del_gps_limita_cuanto_se_mueve_cada_posicion():
    posiciones = [posicion(-17.7988, -63.17 - i * 0.001, i * 10, precision) for i, precision in
                  enumerate([5, 40, 121, None])]
    osrm = OsrmFalso()

    calles.recorrido_por_las_calles(posiciones, pedir=osrm)

    assert parse_qs(urlparse(osrm.pedidos[0]).query)["radiuses"] == ["25;40;40;25"]


def test_une_por_las_calles_los_tramos_que_match_deja_sueltos():
    posiciones = [posicion(-17.7988, -63.17 - i * 0.002, i * 10) for i in range(6)]
    osrm = OsrmFalso(matchings_por_trozo=2)

    puntos = calles.recorrido_por_las_calles(posiciones, pedir=osrm)

    assert osrm.servicios() == ["match", "route"]
    assert max(distancia_en_metros(a, b) for a, b in zip(puntos, puntos[1:])) < 220


def test_mas_de_10_posiciones_van_en_trozos_que_se_tocan():
    """El servidor público de OSRM responde «TooBig» a un `match` de más de 10 posiciones."""
    posiciones = [posicion(-17.7988, -63.17 - i * 0.0003, i) for i in range(25)]
    osrm = OsrmFalso()

    puntos = calles.recorrido_por_las_calles(posiciones, pedir=osrm)

    assert osrm.servicios() == ["match", "match", "match"]
    assert [len(urlparse(u).path.split("/")[-1].split(";")) for u in osrm.pedidos] == [10, 10, 7]
    assert len(puntos) == 25


def test_quita_la_ida_y_vuelta_que_deja_el_gps_con_el_bus_detenido():
    """Como en REG-01 entre Parque Urbano y Banco Ganadero: el camino se mete 150 m y vuelve."""
    inicio, esquina, fin = (-17.7988, -63.1700), (-17.7988, -63.1710), (-17.7988, -63.1730)
    ida_y_vuelta = [list(inicio), list(esquina), [-17.8002, -63.1710], list(esquina), list(fin)]

    assert calles.quitar_vueltas(ida_y_vuelta, paradas=[inicio, fin]) == [list(inicio), list(esquina), list(fin)]


def test_no_quita_una_vuelta_si_una_parada_esta_en_ella():
    inicio, esquina, fin = (-17.7988, -63.1700), (-17.7988, -63.1710), (-17.7988, -63.1730)
    parada_en_la_vuelta = (-17.8002, -63.1710)
    ida_y_vuelta = [list(inicio), list(esquina), list(parada_en_la_vuelta), list(esquina), list(fin)]

    assert calles.quitar_vueltas(ida_y_vuelta, paradas=[inicio, parada_en_la_vuelta, fin]) == ida_y_vuelta


def test_si_osrm_no_puede_lo_dice():
    posiciones = [posicion(-17.7988, -63.17 - i * 0.001, i * 10) for i in range(3)]

    with pytest.raises(Rechazo, match="OSRM no pudo ajustar el recorrido: sin calles cerca"):
        calles.recorrido_por_las_calles(posiciones, pedir=OsrmFalso(codigo="NoMatch"))


@pytest.fixture
def carpeta_de_recorridos(tmp_path, monkeypatch):
    monkeypatch.setattr(servicios, "RECORRIDOS_POR_LAS_CALLES", tmp_path)
    return tmp_path


def test_el_comando_guarda_el_recorrido_de_la_ruta_sur_y_lo_aplica(db, carpeta_de_recorridos, monkeypatch):
    call_command("cargar_rutas", stdout=StringIO())
    ruta_sur = Ruta.objects.get(clave="sur")
    ruta_sur.recorrido = [[-17.79, -63.17], [-17.80, -63.18]]  # el que dejó el modo registro
    ruta_sur.save(update_fields=["recorrido"])
    monkeypatch.setattr(calles, "_pedir_json", OsrmFalso())
    salida = StringIO()

    call_command("ajustar_recorrido", "sur", stdout=salida)

    guardado = json.loads((carpeta_de_recorridos / "sur.json").read_text(encoding="utf-8"))
    assert guardado["formato"] == "upbus-recorrido" and guardado["registro"] == REG_01.name
    assert distancia_en_metros(guardado["puntos"][0], MAKRO_PARQUE) < 1  # empieza en la primera parada
    assert distancia_en_metros(guardado["puntos"][-1], CAMPUS_UPB) < 1
    ruta_sur.refresh_from_db()
    assert ruta_sur.recorrido == guardado["puntos"]
    assert "Makro Parque: a 0 m del recorrido" in salida.getvalue()


def guardar_recorrido_por_las_calles(carpeta, puntos):
    (carpeta / "sur.json").write_text(
        json.dumps({"formato": "upbus-recorrido", "ruta": "sur", "puntos": puntos}), encoding="utf-8"
    )


def ruta_sur_con_el_recorrido_grabado(usuario):
    """La Ruta Sur con el recorrido de REG-01 tal como lo tomó el GPS: el registro se terminó
    antes de que existiera su archivo por las calles, como en Render antes de C-44."""
    call_command("cargar_rutas", stdout=StringIO())
    ruta_sur = Ruta.objects.get(clave="sur")
    servicios.cargar_registros_guardados(usuario, ruta_sur)
    ruta_sur.refresh_from_db()
    return ruta_sur


def test_cargar_rutas_cambia_el_recorrido_grabado_por_el_de_las_calles(db, hugo, carpeta_de_recorridos):
    puntos = [[-17.79, -63.17], [-17.795, -63.175], [-17.80, -63.18]]
    guardar_recorrido_por_las_calles(carpeta_de_recorridos, puntos)
    call_command("cargar_rutas", stdout=StringIO())
    assert Ruta.objects.get(clave="sur").recorrido == []  # sin registro todavía: no se toca
    (carpeta_de_recorridos / "sur.json").unlink()
    ruta_sur_con_el_recorrido_grabado(hugo)
    guardar_recorrido_por_las_calles(carpeta_de_recorridos, puntos)
    salida = StringIO()

    call_command("cargar_rutas", stdout=salida)

    assert Ruta.objects.get(clave="sur").recorrido == puntos
    assert "Ruta Sur: 5 horarios y recorrido por las calles" in salida.getvalue()


def test_cargar_rutas_no_pisa_un_recorrido_cambiado_en_la_app(db, hugo, carpeta_de_recorridos):
    """C-45: lo aprobado en la app (HU-16) le gana al archivo, que se aplica en cada despliegue."""
    ruta_sur = ruta_sur_con_el_recorrido_grabado(hugo)
    aprobado = ruta_sur.recorrido[:-1] + [[-17.8190, -63.2350]]  # el último punto, movido 80 m
    ruta_sur.recorrido = aprobado
    ruta_sur.save(update_fields=["recorrido"])
    guardar_recorrido_por_las_calles(carpeta_de_recorridos, [[-17.79, -63.17], [-17.80, -63.18]])
    salida = StringIO()

    call_command("cargar_rutas", stdout=salida)

    assert Ruta.objects.get(clave="sur").recorrido == aprobado
    assert ("Ruta Sur: 5 horarios; se queda con su recorrido, que ya no es el grabado, "
            "y no usa recorridos/sur.json (C-45)") in salida.getvalue()


def test_el_primer_registro_de_una_ruta_usa_el_recorrido_por_las_calles(db, hugo, carpeta_de_recorridos):
    puntos = [list(MAKRO_PARQUE), [-17.80, -63.18], list(CAMPUS_UPB)]
    (carpeta_de_recorridos / "sur.json").write_text(
        json.dumps({"formato": "upbus-recorrido", "ruta": "sur", "puntos": puntos}), encoding="utf-8"
    )
    call_command("cargar_rutas", stdout=StringIO())
    ruta_sur = Ruta.objects.get(clave="sur")

    servicios.cargar_registros_guardados(hugo, ruta_sur)

    ruta_sur.refresh_from_db()
    assert ruta_sur.recorrido == puntos
