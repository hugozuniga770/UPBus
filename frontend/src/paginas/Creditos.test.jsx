import { render, screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { beforeEach, describe, expect, it } from "vitest";

import { servidorFalso } from "../pruebas/servidorFalso.js";
import { SesionContexto } from "../sesion/SesionContexto.jsx";
import Creditos from "./Creditos.jsx";

const ISMAEL = { id: 4, nombre: "Ismael", rol: "estudiante", puede_actuar_como_estudiante: true };
const MARCO = { id: 5, nombre: "Marco", rol: "chofer", puede_actuar_como_estudiante: false };
const HUGO = { id: 1, nombre: "Hugo Zuñiga", rol: "administrador", puede_actuar_como_estudiante: true };
const SIN_NADA = { saldo: 0, movimientos: [], recargas: [] };
const AJUSTE_DE_40 = {
  id: 1,
  tipo: "ajuste",
  monto: 40,
  motivo: "pagos de la semana",
  hecho_por: { id: 1, nombre: "Hugo Zuñiga", codigo: "70001" },
  creado_en: "2026-12-07T09:00:00-04:00",
};
const RECARGA_DE_ISMAEL = {
  id: 9,
  monto: 20,
  estado: "pendiente",
  estudiante: { id: 4, nombre: "Ismael", codigo: "70004" },
  pedida_en: "2026-12-07T10:15:00-04:00",
  revisada_por: null,
  revisada_en: null,
};

function abrirComo(usuario) {
  render(
    <SesionContexto value={{ usuario, cargando: false }}>
      <Creditos />
    </SesionContexto>,
  );
}

async function escribir(etiqueta, texto) {
  const campo = screen.getByLabelText(etiqueta);
  await userEvent.clear(campo);
  await userEvent.type(campo, texto);
}

describe("Créditos (HU-11 y HU-13)", () => {
  beforeEach(() => {
    document.cookie = "csrftoken=abc123; path=/";
  });

  it("HU11-CA1 la recarga pedida se ve Pendiente y el saldo no cambia", async () => {
    const falso = servidorFalso({
      "GET /api/creditos": [200, SIN_NADA],
      "POST /api/recargas": [201, { recarga: RECARGA_DE_ISMAEL }],
    });

    abrirComo(ISMAEL);
    expect(await screen.findByLabelText("Saldo")).toHaveTextContent("0 créditos");
    await escribir("Monto en Bs", "20");
    await userEvent.click(screen.getByRole("button", { name: "Pedir recarga" }));

    expect(await screen.findByText(/Pediste 20 Bs/)).toBeInTheDocument();
    const recargas = screen.getByRole("list", { name: "Mis recargas" });
    expect(recargas).toHaveTextContent("20 Bs");
    expect(recargas).toHaveTextContent("Pendiente");
    expect(screen.getByLabelText("Saldo")).toHaveTextContent("0 créditos");
    const [, envio] = falso.mock.calls.find(([url, opciones]) => url === "/api/recargas" && opciones?.method === "POST");
    const cuerpo = JSON.parse(envio.body);
    expect(cuerpo.monto).toBe(20);
    expect(cuerpo.id_cliente).toBeTruthy();
  });

  it("HU11-CA2 muestra la causa cuando el monto no es múltiplo de 5", async () => {
    servidorFalso({
      "GET /api/creditos": [200, SIN_NADA],
      "POST /api/recargas": [400, { causa: "el monto debe ser múltiplo de 5" }],
    });

    abrirComo(ISMAEL);
    await screen.findByLabelText("Saldo");
    await escribir("Monto en Bs", "12");
    await userEvent.click(screen.getByRole("button", { name: "Pedir recarga" }));

    expect(await screen.findByText("el monto debe ser múltiplo de 5")).toBeInTheDocument();
    expect(screen.queryByRole("list", { name: "Mis recargas" })).not.toBeInTheDocument();
  });

  it("HU13-CA1 el chofer retira todo su saldo y queda en 0", async () => {
    const retiro = { id: 2, tipo: "retiro", monto: -40, motivo: "", hecho_por: { id: 5, nombre: "Marco", codigo: null }, creado_en: "2026-12-07T18:30:00-04:00" };
    servidorFalso({
      "GET /api/creditos": [200, { saldo: 40, movimientos: [AJUSTE_DE_40], recargas: [] }],
      "POST /api/retiros": [201, { movimiento: retiro, saldo: 0 }],
    });

    abrirComo(MARCO);
    expect(await screen.findByLabelText("Saldo")).toHaveTextContent("40 Bs");
    expect(screen.queryByRole("button", { name: "Pedir recarga" })).not.toBeInTheDocument();
    await userEvent.click(screen.getByRole("button", { name: "Todo" }));
    await userEvent.click(screen.getByRole("button", { name: "Retirar" }));

    expect(await screen.findByText("Retiraste 40 Bs. Te quedan 0 Bs.")).toBeInTheDocument();
    expect(screen.getByLabelText("Saldo")).toHaveTextContent("0 Bs");
    expect(within(screen.getByRole("list", { name: "Movimientos" })).getByText("Retiro")).toBeInTheDocument();
  });

  it("HU13-CA2 muestra la causa si el chofer retira más que su saldo", async () => {
    servidorFalso({
      "GET /api/creditos": [200, { saldo: 40, movimientos: [AJUSTE_DE_40], recargas: [] }],
      "POST /api/retiros": [400, { causa: "saldo insuficiente" }],
    });

    abrirComo(MARCO);
    await screen.findByLabelText("Saldo");
    await escribir("Monto a retirar (Bs)", "50");
    await userEvent.click(screen.getByRole("button", { name: "Retirar" }));

    expect(await screen.findByText("saldo insuficiente")).toBeInTheDocument();
    expect(screen.getByLabelText("Saldo")).toHaveTextContent("40 Bs");
  });

  it("el administrador aprueba una recarga pendiente y sale de la lista", async () => {
    servidorFalso({
      "GET /api/creditos": [200, SIN_NADA],
      "GET /api/recargas": [200, { recargas: [RECARGA_DE_ISMAEL] }],
      "GET /api/usuarios": [200, { usuarios: [{ ...ISMAEL, codigo: "70004", correo: "ismael@upb.example", activa: true }] }],
      "POST /api/recargas/9/aprobar": [200, { recarga: { ...RECARGA_DE_ISMAEL, estado: "aprobada" } }],
    });

    abrirComo(HUGO);
    await userEvent.click(await screen.findByRole("button", { name: "Aprobar la recarga de Ismael" }));

    expect(await screen.findByText("Recarga de Ismael aprobada: 20 créditos.")).toBeInTheDocument();
    expect(screen.queryByRole("list", { name: "Recargas pendientes" })).not.toBeInTheDocument();
    expect(screen.getByText("No hay recargas por aprobar.")).toBeInTheDocument();
  });

  it("la recarga del administrador aparece en sus pendientes, pero la revisa otro administrador (C-46)", async () => {
    const recargaDeHugo = { ...RECARGA_DE_ISMAEL, id: 10, estudiante: { id: 1, nombre: "Hugo Zuñiga", codigo: "70001" } };
    const respuestas = {
      "GET /api/creditos": [200, SIN_NADA],
      "GET /api/recargas": [200, { recargas: [] }],
      "GET /api/usuarios": [200, {
        usuarios: [
          { ...HUGO, codigo: "70001", correo: "hugo@upb.example", activa: true },
          { ...ISMAEL, codigo: "70004", correo: "ismael@upb.example", activa: true },
        ],
      }],
      "POST /api/recargas": [201, { recarga: recargaDeHugo }],
    };
    servidorFalso(respuestas);

    abrirComo(HUGO);
    expect(await screen.findByText("No hay recargas por aprobar.")).toBeInTheDocument();
    respuestas["GET /api/recargas"] = [200, { recargas: [recargaDeHugo] }];
    await escribir("Monto en Bs", "20");
    await userEvent.click(screen.getByRole("button", { name: "Pedir recarga" }));

    expect(await screen.findByText(/cuando otro administrador la aprueba/)).toBeInTheDocument();
    const pendientes = await screen.findByRole("list", { name: "Recargas pendientes" });
    expect(pendientes).toHaveTextContent("Es tuya: la revisa otro administrador");
    expect(screen.queryByRole("button", { name: /Aprobar la recarga/ })).not.toBeInTheDocument();
    const cuentas = within(screen.getByRole("combobox")).getAllByRole("option").map((o) => o.textContent);
    expect(cuentas).toEqual(["Elige una cuenta", "Ismael · 70004"]);
  });
});

describe("Viajes por pagar (HU-12, C-47)", () => {
  beforeEach(() => {
    document.cookie = "csrftoken=abc123; path=/";
  });

  it("el estudiante paga al final un viaje terminado en que subió", async () => {
    const viaje = {
      id: 21,
      ruta: { id: 2, clave: "sur", nombre: "Ruta Sur" },
      fecha: "2026-12-15",
      horario: { salida: "06:40", sentido: "ingreso" },
      estado: "terminado",
    };
    const pago = {
      id: 30,
      comprobante: "PAGO-47B0E586E596",
      estudiante: { id: 4, nombre: "Ismael", codigo: "70004" },
      monto: 5,
      estado: "pagado",
      medio: "creditos",
    };
    const respuestas = {
      "GET /api/creditos": [200, { ...SIN_NADA, saldo: 10, por_pagar: [viaje] }],
      "POST /api/viajes/21/pagos": [201, { pago }],
    };
    const falso = servidorFalso(respuestas);

    abrirComo(ISMAEL);
    const porPagar = await screen.findByRole("list", { name: "Viajes por pagar" });
    expect(porPagar).toHaveTextContent("Ruta Sur");
    respuestas["GET /api/creditos"] = [200, { ...SIN_NADA, saldo: 5, por_pagar: [] }];
    await userEvent.click(within(porPagar).getByRole("button", { name: "Pagar 5 créditos" }));

    expect(await screen.findByText(/comprobante PAGO-47B0E586E596/)).toBeInTheDocument();
    expect(await screen.findByLabelText("Saldo")).toHaveTextContent("5 créditos");
    expect(screen.queryByRole("list", { name: "Viajes por pagar" })).not.toBeInTheDocument();
    const [, envio] = falso.mock.calls.find(([url, opciones]) => url === "/api/viajes/21/pagos" && opciones?.method === "POST");
    expect(JSON.parse(envio.body).id_cliente).toBeTruthy();
  });
});

