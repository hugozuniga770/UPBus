"""Pruebas de soporte de T21 (#16): la base SQLite de desarrollo y de la integración continua.

La simulación del panel Demo escribe una posición tras otra mientras el servidor atiende a
otras personas, por ejemplo alguien que inicia sesión. Con las transacciones de SQLite por
defecto (DEFERRED), una transacción que leía y después quería escribir chocaba con otra que
ya estaba escribiendo, y fallaba en el acto con «database is locked»: así falló una vez la
prueba de punta a punta del panel Demo en `develop` («error inesperado» en Makro Parque).
"""
import json
import os
import subprocess
import sys
import textwrap
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent

# Dos hilos con su propia conexión, con la configuración real de config/settings.py:
# «registrar» lee y después escribe, como registrar_posicion; «sesion» escribe en medio,
# como un inicio de sesión. Los eventos fuerzan el orden en que antes chocaban.
DOS_ESCRITURAS_A_LA_VEZ = textwrap.dedent(
    """
    import json, threading, time
    import django

    django.setup()
    from django.db import connection, connections, transaction

    with connection.cursor() as cursor:
        cursor.execute("CREATE TABLE posiciones (numero INTEGER)")
    connections.close_all()

    leyo, escribio = threading.Event(), threading.Event()
    resultado = {}

    def registrar():
        try:
            with transaction.atomic(), connection.cursor() as cursor:
                cursor.execute("SELECT count(*) FROM posiciones")
                leyo.set()
                if escribio.wait(1):
                    time.sleep(0.3)  # la otra ya está guardando
                cursor.execute("INSERT INTO posiciones VALUES (1)")
            resultado["registrar"] = "ok"
        except Exception as error:
            resultado["registrar"] = str(error)
        finally:
            connections.close_all()

    def sesion():
        leyo.wait(1)
        try:
            with transaction.atomic(), connection.cursor() as cursor:
                cursor.execute("INSERT INTO posiciones VALUES (2)")
                escribio.set()
            resultado["sesion"] = "ok"
        except Exception as error:
            resultado["sesion"] = str(error)
        finally:
            connections.close_all()

    hilos = [threading.Thread(target=registrar), threading.Thread(target=sesion)]
    for hilo in hilos:
        hilo.start()
    for hilo in hilos:
        hilo.join()
    with connection.cursor() as cursor:
        cursor.execute("SELECT count(*) FROM posiciones")
        resultado["guardadas"] = cursor.fetchone()[0]
    print(json.dumps(resultado))
    """
)


def test_T21_dos_escrituras_a_la_vez_esperan_su_turno_en_sqlite(tmp_path):
    entorno = {
        **os.environ,
        "DJANGO_SETTINGS_MODULE": "config.settings",
        "UPBUS_BD": str(tmp_path / "local.sqlite3"),
    }
    entorno.pop("DATABASE_URL", None)

    salida = subprocess.run(
        [sys.executable, "-c", DOS_ESCRITURAS_A_LA_VEZ],
        cwd=RAIZ, env=entorno, capture_output=True, text=True, timeout=60, check=True,
    )

    assert json.loads(salida.stdout.strip().splitlines()[-1]) == {
        "registrar": "ok",
        "sesion": "ok",
        "guardadas": 2,
    }
