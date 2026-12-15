"""Pruebas de soporte para el despliegue gratuito de T22 (#17)."""
from pathlib import Path

from django.test import Client, override_settings

from config import settings as configuracion
from config.settings import _base_de_datos


def test_T22_database_url_configura_postgresql(monkeypatch):
    monkeypatch.setenv(
        "DATABASE_URL",
        "postgresql://upbus:secreto@db.example:5432/upbus?sslmode=require",
    )

    base = _base_de_datos()

    assert base["default"]["ENGINE"] == "django.db.backends.postgresql"
    assert base["default"]["NAME"] == "upbus"
    assert base["default"]["USER"] == "upbus"
    assert base["default"]["CONN_MAX_AGE"] == 0
    assert not base["default"].get("CONN_HEALTH_CHECKS", False)


def test_T22_django_entrega_la_interfaz_compilada(tmp_path):
    indice = tmp_path / "index.html"
    indice.write_text("<main>UPBus desplegado</main>", encoding="utf-8")

    with override_settings(FRONTEND_INDEX=indice):
        respuesta = Client().get("/rutas", secure=True)

    assert respuesta.status_code == 200
    assert b"UPBus desplegado" in b"".join(respuesta.streaming_content)


def test_T22_render_no_incluye_secretos_y_arranca_con_asgi():
    raiz = Path(__file__).resolve().parent.parent
    blueprint = (raiz / "render.yaml").read_text(encoding="utf-8")
    dockerfile = (raiz / "Dockerfile").read_text(encoding="utf-8")
    dockerignore = (raiz / ".dockerignore").read_text(encoding="utf-8")
    guia = (raiz / "docs" / "guia-despliegue.md").read_text(encoding="utf-8")

    assert "plan: free" in blueprint
    assert "generateValue: true" in blueprint
    assert "DATABASE_URL" in blueprint
    assert "secreto" not in blueprint.lower()
    assert "daphne" in dockerfile
    assert "config.asgi:application" in dockerfile
    assert "padron/padron.local.json" in dockerignore
    assert "External Database URL" in guia
    assert "importar_registro rutas/datos/registros/registro-sur-0640-2026-11-25.json" in guia


def test_T22_produccion_registra_errores_y_desarrollo_usa_finders():
    logger = configuracion.LOGGING["loggers"]["django"]

    assert logger["handlers"] == ["console"]
    assert logger["level"] == "WARNING"
    assert configuracion.LOGGING["handlers"]["console"]["class"] == "logging.StreamHandler"
    assert configuracion.WHITENOISE_AUTOREFRESH is configuracion.DEBUG
    assert configuracion.WHITENOISE_USE_FINDERS is configuracion.DEBUG


def test_T22_despliega_en_render_solo_si_pasan_las_pruebas_en_develop():
    """El Blueprint no despliega solo (guía de despliegue, sección 6): lo hace el Deploy Hook."""
    raiz = Path(__file__).resolve().parent.parent
    flujo = (raiz / ".github" / "workflows" / "pruebas.yml").read_text(encoding="utf-8")
    assert "\n  desplegar:\n" in flujo
    trabajo = flujo.split("\n  desplegar:\n", 1)[1]

    assert "needs: [servidor, interfaz, punta_a_punta]" in trabajo
    assert "if: github.event_name == 'push' && github.ref == 'refs/heads/develop'" in trabajo
    assert "RENDER_DEPLOY_HOOK: ${{ secrets.RENDER_DEPLOY_HOOK }}" in trabajo
    assert "api.render.com" not in flujo  # la URL del hook es secreta: nunca va en el repositorio


def test_T22_openstreetmap_sabe_desde_que_app_se_piden_los_mosaicos(tmp_path):
    """OpenStreetMap bloquea los mosaicos que llegan sin Referer («Access blocked»).

    Con la política `same-origin`, la de Django por omisión, el navegador no
    manda el Referer a otro dominio. Con `strict-origin-when-cross-origin` manda
    solo el origen (https://upbus-santa-cruz.onrender.com), sin la página.
    """
    indice = tmp_path / "index.html"
    indice.write_text("<main>UPBus desplegado</main>", encoding="utf-8")

    with override_settings(FRONTEND_INDEX=indice):
        respuesta = Client().get("/rutas", secure=True)

    assert respuesta["Referrer-Policy"] == "strict-origin-when-cross-origin"
