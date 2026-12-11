"""Los créditos de punta a punta (HU-11, HU-13): recarga, aprobación, ajuste y retiro, con tres cuentas."""
from playwright.sync_api import expect

from e2e import datos
from e2e.conftest import CAPTURAS


def test_la_recarga_aprobada_suma_y_el_chofer_retira_su_saldo(abrir_como):
    ana = abrir_como(datos.ANA)
    ana.goto("/creditos")
    expect(ana.get_by_label("Saldo")).to_contain_text("0 créditos")
    ana.get_by_label("Monto en Bs").fill("20")
    ana.get_by_role("button", name="Pedir recarga").click()
    expect(ana.get_by_role("list", name="Mis recargas")).to_contain_text("Pendiente")
    expect(ana.get_by_label("Saldo")).to_contain_text("0 créditos")

    hugo = abrir_como(datos.HUGO, celular=False)
    hugo.goto("/creditos")
    hugo.get_by_label("Cuenta").select_option(label="Marco")
    hugo.get_by_label("Créditos").fill("40")
    hugo.get_by_label("Motivo").fill("pagos de la semana")
    hugo.get_by_role("button", name="Dar").click()
    expect(hugo.get_by_text("Marco queda con 40 créditos.")).to_be_visible()
    CAPTURAS.mkdir(exist_ok=True)
    hugo.screenshot(path=CAPTURAS / "creditos-administrador-con-una-recarga.png", full_page=True)
    hugo.get_by_role("button", name="Aprobar la recarga de Ana").click()
    expect(hugo.get_by_text("Recarga de Ana aprobada: 20 créditos.")).to_be_visible()

    ana.reload()
    expect(ana.get_by_label("Saldo")).to_contain_text("20 créditos")
    expect(ana.get_by_role("list", name="Mis recargas")).to_contain_text("Aprobada")

    marco = abrir_como(datos.MARCO)
    marco.goto("/creditos")
    expect(marco.get_by_label("Saldo")).to_contain_text("40 Bs")
    marco.get_by_role("button", name="Todo").click()
    marco.get_by_role("button", name="Retirar").click()
    expect(marco.get_by_text("Retiraste 40 Bs. Te quedan 0 Bs.")).to_be_visible()
    expect(marco.get_by_label("Saldo")).to_contain_text("0 Bs")
    marco.screenshot(path=CAPTURAS / "creditos-chofer-despues-del-retiro.png", full_page=True)
