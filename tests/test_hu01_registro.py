"""HU-01 · Registrarme con el padrón (BUS-RF-01)."""
import pytest
from django.contrib.auth import authenticate

from cuentas.models import Usuario
from cuentas.padron import leer_padron

pytestmark = pytest.mark.django_db

CONTRASENA = "clave-segura-123"


def registrar(cliente, codigo, correo, contrasena=CONTRASENA, confirmacion=CONTRASENA):
    return cliente.post(
        "/api/registro",
        {"codigo": codigo, "correo": correo, "contrasena": contrasena, "confirmacion": confirmacion},
        format="json",
    )


def test_HU01_CA1_registra_cuenta_con_codigo_y_correo_del_padron(cliente):
    padron_antes = leer_padron()

    respuesta = registrar(cliente, "70004", "ismael@upb.example")

    assert respuesta.status_code == 201
    cuenta = Usuario.objects.get(codigo="70004")
    assert cuenta.rol == "estudiante"
    assert authenticate(username="70004", password=CONTRASENA) == cuenta
    assert leer_padron() == padron_antes


def test_HU01_CA2_rechaza_registro_de_persona_inactiva(cliente):
    respuesta = registrar(cliente, "70005", "lucia.pena@upb.example")

    assert respuesta.status_code == 400
    assert respuesta.json()["causa"] == "persona no activa en el padrón"
    assert Usuario.objects.count() == 0


def test_HU01_CA3_rechaza_si_las_contrasenas_no_coinciden(cliente):
    respuesta = registrar(cliente, "70004", "ismael@upb.example", confirmacion="otra-clave-456")

    assert respuesta.status_code == 400
    assert respuesta.json()["causa"] == "las contraseñas no coinciden"
    assert Usuario.objects.count() == 0


def test_HU01_CA4_la_cuenta_toma_el_rol_de_administrador_del_padron(cliente):
    respuesta = registrar(cliente, "70001", "hugo.zuniga@upb.example")

    assert respuesta.status_code == 201
    cuenta = Usuario.objects.get(codigo="70001")
    assert cuenta.rol == "administrador"
    assert cuenta.puede_actuar_como_estudiante


# ---- Soporte (C-43): el padrón de la clase trae «<código>@upb.example» cuando la lista no tenía un correo de la UPB ----

@pytest.fixture
def padron_con_correo_de_ejemplo(settings, tmp_path):
    archivo = tmp_path / "padron.json"
    archivo.write_text(
        '[{"codigo": "95001", "nombre": "Ana Prueba", "correo": "95001@upb.example", "rol": "estudiante", "activo": true},'
        ' {"codigo": "95002", "nombre": "Beto Prueba", "correo": "beto@upb.edu", "rol": "estudiante", "activo": true},'
        ' {"codigo": "95003", "nombre": "Ceci Prueba", "correo": "95003@upb.example", "rol": "estudiante", "activo": true}]',
        encoding="utf-8",
    )
    settings.UPBUS_PADRON = str(archivo)


def test_con_correo_de_ejemplo_en_el_padron_se_registra_con_su_correo_de_la_upb(cliente, padron_con_correo_de_ejemplo):
    respuesta = registrar(cliente, "95001", "Ana.Prueba@UPB.edu")

    assert respuesta.status_code == 201
    cuenta = Usuario.objects.get(codigo="95001")
    assert cuenta.correo == "ana.prueba@upb.edu"
    assert authenticate(username="ana.prueba@upb.edu", password=CONTRASENA) == cuenta
    otro = registrar(cliente, "95002", "otro@upb.edu")
    assert otro.status_code == 400
    assert otro.json()["causa"] == "el correo no corresponde a ese código"


def test_con_correo_de_ejemplo_no_acepta_correos_de_fuera_de_la_upb_ni_repetidos(cliente, padron_con_correo_de_ejemplo):
    de_fuera = registrar(cliente, "95001", "ana@gmail.com")
    assert registrar(cliente, "95001", "ana@upb.edu.bo").status_code == 201
    repetido = registrar(cliente, "95003", "ana@upb.edu.bo")

    assert de_fuera.status_code == 400
    assert de_fuera.json()["causa"] == "el correo no corresponde a ese código"
    assert repetido.status_code == 400
    assert repetido.json()["causa"] == "ya existe una cuenta con ese correo"
    assert not Usuario.objects.filter(codigo="95003").exists()
