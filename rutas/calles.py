"""Recorrido por las calles a partir de un registro grabado (C-44).

El GPS del celular toma una posición cada pocos segundos, con 30 a 120 m de error, y a
veces se corta (en REG-01, 6 minutos sin puntos entre Cine Center y Mercado Ramafa).
Unidos en línea recta, esos puntos cruzan manzanas. Aquí se los ajusta a las calles con
OSRM (el ruteador de OpenStreetMap, que es el mapa de la app):

1. `match` pega cada posición a la calle más probable y sigue las calles entre posiciones,
   también donde hubo un corte.
2. `route` une por las calles lo que `match` deja suelto: la primera parada si el registro
   empezó después (REG-01 empieza en Parque Urbano, no en Makro Parque), la última si
   terminó antes y los tramos que `match` no pudo unir.

Necesita internet, por eso no corre en la app: lo corre una persona con el comando
`ajustar_recorrido`, revisa el resultado en el mapa y sube el archivo que deja en
`rutas/datos/recorridos/`. La app lo toma de ahí sin conectarse a nada.
"""
import json
import time
from datetime import datetime
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from django.conf import settings

from comun.geo import distancia_en_metros
from comun.rechazos import Rechazo

MAXIMO_DE_PUNTOS = 10  # el servidor público de OSRM rechaza `match` con más («TooBig»)
JUNTOS_M = 30  # dos puntas a menos de esto ya están unidas
RADIO_MINIMO_M, RADIO_MAXIMO_M = 25, 40  # cuánto puede moverse cada posición; el servidor público no acepta más de 40 m


def _pedir_json(url):
    time.sleep(1)  # el servidor público de OSRM pide no más de un pedido por segundo
    pedido = Request(url, headers={"User-Agent": "UPBus (proyecto universitario)"})
    with urlopen(pedido, timeout=60) as respuesta:
        return json.load(respuesta)


def _segundos(texto):
    return int(datetime.fromisoformat(texto.replace("Z", "+00:00")).timestamp())


def _coordenadas(puntos):
    """OSRM escribe longitud,latitud; la app, [latitud, longitud]."""
    return ";".join(f"{lng:.6f},{lat:.6f}" for lat, lng in puntos)


def _linea(geometria):
    return [[lat, lng] for lng, lat in geometria["coordinates"]]


def _url(servicio, puntos, **parametros):
    base = settings.UPBUS_OSRM_URL.rstrip("/")
    consulta = urlencode({"overview": "full", "geometries": "geojson", **parametros}, safe=";,")
    return f"{base}/{servicio}/v1/driving/{_coordenadas(puntos)}?{consulta}"


def _respuesta(pedir, url):
    try:
        datos = pedir(url)
    except OSError as error:
        raise Rechazo(f"no se pudo consultar OSRM: {error}") from error
    if datos.get("code") != "Ok":
        raise Rechazo(f"OSRM no pudo ajustar el recorrido: {datos.get('message') or datos.get('code')}")
    return datos


def _trozos(posiciones):
    """De a 10 posiciones; cada trozo empieza donde terminó el anterior, para que no queden huecos."""
    inicio = 0
    while inicio < len(posiciones) - 1:
        yield posiciones[inicio:inicio + MAXIMO_DE_PUNTOS]
        inicio += MAXIMO_DE_PUNTOS - 1


def _pegar_a_las_calles(posiciones, pedir):
    tramos = []
    for trozo in _trozos(posiciones):
        datos = _respuesta(pedir, _url(
            "match",
            [(p["latitud"], p["longitud"]) for p in trozo],
            timestamps=";".join(str(_segundos(p["tomado_en"])) for p in trozo),
            radiuses=";".join(
                str(int(min(max(p.get("precision_m") or RADIO_MINIMO_M, RADIO_MINIMO_M), RADIO_MAXIMO_M)))
                for p in trozo
            ),
            gaps="ignore",
            tidy="true",
        ))
        tramos.extend(_linea(m["geometry"]) for m in datos["matchings"])
    return [tramo for tramo in tramos if len(tramo) >= 2]


def _por_las_calles(desde, hasta, pedir):
    datos = _respuesta(pedir, _url("route", [desde, hasta]))
    return _linea(datos["routes"][0]["geometry"])


def _agregar(camino, tramo):
    """Suma el tramo sin repetir el punto donde se juntan."""
    if camino and tramo and distancia_en_metros(camino[-1], tramo[0]) < 1:
        tramo = tramo[1:]
    camino.extend(tramo)


def recorrido_por_las_calles(posiciones, primera_parada=None, ultima_parada=None, pedir=None):
    """Puntos [latitud, longitud] que siguen las calles, de la primera a la última parada.

    `posiciones` son los puntos de un respaldo del modo registro, en el orden en que se tomaron.
    """
    pedir = pedir or _pedir_json
    posiciones = sorted(posiciones, key=lambda p: p["tomado_en"])
    if len(posiciones) < 2:
        raise Rechazo("el registro tiene menos de dos posiciones")
    camino = []
    for tramo in _pegar_a_las_calles(posiciones, pedir):
        if camino and distancia_en_metros(camino[-1], tramo[0]) > JUNTOS_M:
            _agregar(camino, _por_las_calles(camino[-1], tramo[0], pedir))
        _agregar(camino, tramo)
    if not camino:
        raise Rechazo("OSRM no encontró calles para este registro")
    if primera_parada and distancia_en_metros(primera_parada, camino[0]) > JUNTOS_M:
        inicio = _por_las_calles(primera_parada, camino[0], pedir)
        _agregar(inicio, camino)
        camino = inicio
    if ultima_parada and distancia_en_metros(camino[-1], ultima_parada) > JUNTOS_M:
        _agregar(camino, _por_las_calles(camino[-1], ultima_parada, pedir))
    return [[round(lat, 6), round(lng, 6)] for lat, lng in camino]
