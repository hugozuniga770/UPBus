"""Ajusta a las calles el recorrido grabado de una ruta (C-44).

Uso:
    python manage.py ajustar_recorrido sur
    python manage.py ajustar_recorrido sur --registro rutas/datos/registros/registro-sur-0640-2026-11-25.json

Toma el respaldo del modo registro de la ruta (el más reciente de `rutas/datos/registros/`
si no se indica otro), lo pasa por las calles con OSRM y deja el resultado en
`rutas/datos/recorridos/<clave>.json`. Necesita internet. Después: revisar la ruta en el
mapa, subir el archivo en un Pull Request y, en el hosting, `cargar_rutas` lo aplica solo
si la ruta todavía tiene el recorrido grabado (C-45). En esta base lo aplica siempre.
"""
import json
from datetime import datetime
from pathlib import Path

from django.core.management.base import BaseCommand, CommandError

from comun.geo import distancia_a_recorrido, distancia_en_metros
from comun.rechazos import Rechazo
from rutas import calles, servicios
from rutas.models import Ruta


def _registro_de(clave, archivo=None):
    if archivo is not None:
        candidatos = [Path(archivo)]
    else:
        candidatos = sorted(servicios.REGISTROS_GUARDADOS.glob("*.json"), reverse=True)
    for candidato in candidatos:
        with open(candidato, encoding="utf-8") as contenido:
            datos = json.load(contenido)
        if datos.get("formato") == "upbus-registro" and datos.get("ruta", {}).get("clave") == clave:
            return candidato, datos
    raise CommandError(f"No hay un respaldo del modo registro de la ruta «{clave}».")


def _largo_km(puntos):
    return sum(distancia_en_metros(a, b) for a, b in zip(puntos, puntos[1:])) / 1000


class Command(BaseCommand):
    help = "Ajusta a las calles el recorrido grabado de una ruta (necesita internet)"

    def add_arguments(self, parser):
        parser.add_argument("ruta", help="Clave de la ruta, por ejemplo sur")
        parser.add_argument("--registro", type=Path, help="Respaldo del modo registro que se usa")

    def handle(self, *args, **opciones):
        clave = opciones["ruta"]
        archivo, datos = _registro_de(clave, opciones.get("registro"))
        marcas = sorted(datos.get("marcas", []), key=lambda m: m["marcada_en"])
        paradas = [(m["latitud"], m["longitud"]) for m in marcas]
        try:
            puntos = calles.recorrido_por_las_calles(
                datos.get("puntos", []),
                primera_parada=paradas[0] if paradas else None,
                ultima_parada=paradas[-1] if paradas else None,
                paradas=paradas,
            )
        except Rechazo as rechazo:
            raise CommandError(rechazo.causa) from rechazo

        carpeta = servicios.RECORRIDOS_POR_LAS_CALLES
        carpeta.mkdir(parents=True, exist_ok=True)
        destino = carpeta / f"{clave}.json"
        with open(destino, "w", encoding="utf-8") as salida:
            json.dump({
                "formato": "upbus-recorrido",
                "version": 1,
                "ruta": clave,
                "registro": archivo.name,
                "ajustado_con": "OSRM (OpenStreetMap)",
                "ajustado_en": datetime.now().astimezone().isoformat(timespec="seconds"),
                "puntos": puntos,
            }, salida, ensure_ascii=False)
            salida.write("\n")

        self.stdout.write(self.style.SUCCESS(
            f"{destino.name}: {len(puntos)} puntos, {_largo_km(puntos):.1f} km por las calles "
            f"(antes {len(datos.get('puntos', []))} posiciones del GPS)."
        ))
        for marca in marcas:
            metros = distancia_a_recorrido((marca["latitud"], marca["longitud"]), puntos)
            aviso = self.style.WARNING if metros > 50 else str
            self.stdout.write(aviso(f"  {marca.get('nombre') or 'Parada'}: a {metros:.0f} m del recorrido"))

        ruta = Ruta.objects.filter(clave=clave).first()
        if ruta is not None and servicios.usar_el_recorrido_por_las_calles(ruta, siempre=True):
            self.stdout.write("La ruta de esta base ya usa el recorrido nuevo.")
        self.stdout.write("Revisa la ruta en el mapa antes de subir el archivo.")
